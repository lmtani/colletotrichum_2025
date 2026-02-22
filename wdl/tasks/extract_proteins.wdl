version 1.0

task ExtractProteins {
  input {
    File overlapping_genes
    File gene_protein_map
    File protein_fasta
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import sys

overlapping_genes_file = "~{overlapping_genes}"
gene_protein_map_file = "~{gene_protein_map}"
protein_fasta_file = "~{protein_fasta}"

# --- Parse overlapping genes TSV ---
overlapping = []
with open(overlapping_genes_file) as fh:
    fh.readline()  # skip header
    for line in fh:
        fields = line.strip().split("\t")
        if len(fields) < 8:
            continue
        chrom = fields[0]
        start = fields[1]
        end = fields[2]
        gene_id = fields[7]
        overlapping.append((chrom, start, end, gene_id))

# --- Parse gene -> protein map ---
gene_to_proteins = {}
with open(gene_protein_map_file) as fh:
    fh.readline()  # skip header
    for line in fh:
        fields = line.strip().split("\t")
        if len(fields) < 2:
            continue
        gene_to_proteins.setdefault(fields[0], []).append(fields[1])

# --- Build interval-protein mapping ---
interval_proteins = []
needed_proteins = set()
genes_without_protein = []

for chrom, start, end, gene_id in overlapping:
    proteins = gene_to_proteins.get(gene_id, [])
    if not proteins:
        genes_without_protein.append(gene_id)
        continue
    for pid in proteins:
        interval_proteins.append((chrom, start, end, gene_id, pid))
        needed_proteins.add(pid)

if genes_without_protein:
    print(f"ExtractProteins: {len(genes_without_protein)} genes without protein "
          f"mapping (ncRNA/pseudogene): {', '.join(genes_without_protein)}",
          file=sys.stderr)

# --- Parse FASTA and extract needed sequences ---
sequences = {}
current_id = None
current_header = None
current_seq = []

with open(protein_fasta_file) as fh:
    for line in fh:
        if line.startswith(">"):
            if current_id and current_id in needed_proteins:
                sequences[current_id] = (current_header, "".join(current_seq))
            current_id = line[1:].split()[0]
            current_header = line.rstrip("\n")
            current_seq = []
        else:
            current_seq.append(line.rstrip("\n"))
    if current_id and current_id in needed_proteins:
        sequences[current_id] = (current_header, "".join(current_seq))

# --- Write extracted FASTA ---
with open("extracted_proteins.fasta", "w") as out:
    for pid in sorted(needed_proteins):
        if pid in sequences:
            header, seq = sequences[pid]
            out.write(f"{header}\n{seq}\n")

# --- Write interval-protein map ---
with open("interval_protein_map.tsv", "w") as out:
    out.write("interval_chrom\tinterval_start\tinterval_end\tgene_id\tprotein_id\n")
    for row in interval_proteins:
        out.write("\t".join(str(x) for x in row) + "\n")

print(f"ExtractProteins: {len(sequences)} proteins extracted, "
      f"{len(interval_proteins)} interval-protein mappings", file=sys.stderr)
PYEOF
  >>>

  output {
    File extracted_fasta = "extracted_proteins.fasta"
    File interval_protein_map = "interval_protein_map.tsv"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "1 GB"
    cpu: 1
  }
}
