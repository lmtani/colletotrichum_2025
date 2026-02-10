version 1.0

task CollectEvidences {
  input {
    File orthogroups_tsv
    File orthogroups_gene_count
    File unassigned_genes
    String target_species
    Array[String] pathogenic_species
    File candidate_secretome
    File effectorp_predictions
    File small_cysteine_rich
    File interproscan_tsv
  }

  command <<<
    set -euo pipefail

    # Handle empty candidate_secretome
    if [ ! -s "~{candidate_secretome}" ]; then
      printf 'protein_id\torthogroup\tlineage_category\tn_species_in_og\teffectorp_prediction\teffectorp_cytoplasmic\teffectorp_apoplastic\tis_scrp\tinterproscan_domains\tprotein_length\tcysteine_count\tpriority_score\n' > evidence_table.tsv
      echo "CollectEvidences: candidate_secretome is empty, writing header only." >&2
      exit 0
    fi

    python3 <<'PYEOF'
import sys

# --- Inputs ---
orthogroups_tsv = "~{orthogroups_tsv}"
gene_count_tsv = "~{orthogroups_gene_count}"
unassigned_tsv = "~{unassigned_genes}"
target_species = "~{target_species}"
pathogenic_species = "~{sep=',' pathogenic_species}".split(",")
candidate_secretome = "~{candidate_secretome}"
effectorp_file = "~{effectorp_predictions}"
scrp_fasta = "~{small_cysteine_rich}"
interproscan_file = "~{interproscan_tsv}"

# --- 1. Parse candidate_secretome IDs and sequences ---
secretome_ids = []
secretome_seqs = {}
_current_id = None
_current_seq = []
with open(candidate_secretome) as fh:
    for line in fh:
        if line.startswith(">"):
            if _current_id is not None:
                secretome_seqs[_current_id] = "".join(_current_seq)
            _current_id = line[1:].split()[0]
            _current_seq = []
            secretome_ids.append(_current_id)
        else:
            _current_seq.append(line.strip())
    if _current_id is not None:
        secretome_seqs[_current_id] = "".join(_current_seq)

# --- 2. Build protein -> OG mapping from Orthogroups.tsv ---
protein_to_og = {}

with open(orthogroups_tsv) as fh:
    header = fh.readline().rstrip("\n").split("\t")
    try:
        target_col = header.index(target_species)
    except ValueError:
        print(f"ERROR: target_species '{target_species}' not found in Orthogroups.tsv header: {header}", file=sys.stderr)
        sys.exit(1)

    for line in fh:
        fields = line.rstrip("\n").split("\t")
        og_id = fields[0]
        if target_col < len(fields) and fields[target_col].strip():
            accessions = [a.strip() for a in fields[target_col].split(",")]
            for acc in accessions:
                protein_to_og[acc] = og_id

# --- 3. Parse UnassignedGenes.tsv ---
with open(unassigned_tsv) as fh:
    header = fh.readline().rstrip("\n").split("\t")
    try:
        target_col = header.index(target_species)
    except ValueError:
        # target_species may not be in unassigned file; that's OK
        target_col = None

    if target_col is not None:
        for line in fh:
            fields = line.rstrip("\n").split("\t")
            if target_col < len(fields) and fields[target_col].strip():
                accessions = [a.strip() for a in fields[target_col].split(",")]
                for acc in accessions:
                    protein_to_og[acc] = "unassigned"

# --- 4. Classify lineage using GeneCount.tsv ---
og_lineage = {}
og_n_species = {}

with open(gene_count_tsv) as fh:
    header = fh.readline().rstrip("\n").split("\t")
    # Last column is 'Total'
    species_names = header[1:-1]

    target_idx = species_names.index(target_species) + 1  # +1 for OG column
    pathogenic_idxs = [species_names.index(sp) + 1 for sp in pathogenic_species]
    non_pathogenic_idxs = [
        i + 1 for i, sp in enumerate(species_names)
        if sp != target_species and sp not in pathogenic_species
    ]

    for line in fh:
        fields = line.rstrip("\n").split("\t")
        og_id = fields[0]

        counts = {i: int(fields[i]) for i in range(1, len(fields) - 1)}
        n_species = sum(1 for i in range(1, len(fields) - 1) if int(fields[i]) > 0)
        og_n_species[og_id] = n_species

        any_non_pathogenic = any(counts.get(i, 0) > 0 for i in non_pathogenic_idxs)
        any_pathogenic = any(counts.get(i, 0) > 0 for i in pathogenic_idxs)
        target_has = counts.get(target_idx, 0) > 0

        if not target_has:
            og_lineage[og_id] = "broadly_shared"
            continue

        if any_non_pathogenic:
            og_lineage[og_id] = "broadly_shared"
        elif any_pathogenic:
            og_lineage[og_id] = "pathogen_specific"
        else:
            og_lineage[og_id] = "species_specific"

# --- 5. Parse EffectorP predictions ---
# EffectorP 3.0 output columns:
# Identifier | Cytoplasmic effector | Apoplastic effector | Non-effector | Prediction
effectorp_data = {}

def _parse_prob(cell):
    """Extract probability from EffectorP cell like 'Y (0.894)' or '-'."""
    cell = cell.strip()
    if cell == "-":
        return 0.0
    try:
        return float(cell.split("(")[1].rstrip(")"))
    except (IndexError, ValueError):
        return 0.0

with open(effectorp_file) as fh:
    for line in fh:
        if line.startswith("#") or line.strip() == "":
            continue
        fields = line.rstrip("\n").split("\t")
        if len(fields) < 5:
            continue
        protein_id = fields[0].split()[0]
        cyto_prob = _parse_prob(fields[1])
        apo_prob = _parse_prob(fields[2])
        prediction = fields[4].strip()
        effectorp_data[protein_id] = (prediction, cyto_prob, apo_prob)

# --- 6. Parse SCRP FASTA ---
scrp_ids = set()
with open(scrp_fasta) as fh:
    for line in fh:
        if line.startswith(">"):
            scrp_ids.add(line[1:].split()[0])

# --- 7. Parse InterProScan TSV ---
interproscan_annots = {}
with open(interproscan_file) as fh:
    for line in fh:
        if line.startswith("#") or line.strip() == "":
            continue
        fields = line.rstrip("\n").split("\t")
        if len(fields) < 6:
            continue
        protein_id = fields[0].split()[0]
        analysis = fields[3] if len(fields) > 3 else ""
        signature = fields[4] if len(fields) > 4 else ""
        description = fields[5] if len(fields) > 5 else ""
        annot = f"{analysis}:{signature}"
        if description and description != "-":
            annot += f" ({description})"
        interproscan_annots.setdefault(protein_id, []).append(annot)

# --- 8. Generate evidence table ---
lineage_scores = {"species_specific": 3, "pathogen_specific": 2, "unassigned": 1, "broadly_shared": 0}

with open("evidence_table.tsv", "w") as out:
    out.write("protein_id\torthogroup\tlineage_category\tn_species_in_og\t"
              "effectorp_prediction\teffectorp_cytoplasmic\teffectorp_apoplastic\t"
              "is_scrp\tinterproscan_domains\t"
              "protein_length\tcysteine_count\tpriority_score\n")

    for pid in secretome_ids:
        og = protein_to_og.get(pid, "unassigned")
        if og == "unassigned":
            lineage = "unassigned"
            n_species = 0
        else:
            lineage = og_lineage.get(og, "broadly_shared")
            n_species = og_n_species.get(og, 0)

        ep_pred, ep_cyto, ep_apo = effectorp_data.get(pid, ("", 0.0, 0.0))
        is_scrp = "true" if pid in scrp_ids else "false"
        domains = ";".join(interproscan_annots.get(pid, []))

        seq = secretome_seqs.get(pid, "")
        protein_length = len(seq)
        cysteine_count = seq.upper().count("C")

        score = lineage_scores.get(lineage, 0)
        score += max(ep_cyto, ep_apo)
        if is_scrp == "true":
            score += 1
        if not domains:
            score += 1
        if protein_length <= 300:
            score += 1

        out.write(f"{pid}\t{og}\t{lineage}\t{n_species}\t{ep_pred}\t{ep_cyto}\t{ep_apo}\t{is_scrp}\t{domains}\t{protein_length}\t{cysteine_count}\t{score:.3f}\n")

print(f"CollectEvidences: wrote {len(secretome_ids)} rows to evidence_table.tsv", file=sys.stderr)
PYEOF
  >>>

  output {
    File evidence_table = "evidence_table.tsv"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "2 GB"
    cpu: 1
  }
}
