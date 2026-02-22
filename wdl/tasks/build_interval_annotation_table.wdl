version 1.0

task BuildIntervalAnnotationTable {
  input {
    File interval_protein_map
    File protein_fasta
    File interproscan_tsv
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import sys

interval_protein_map_file = "~{interval_protein_map}"
protein_fasta_file = "~{protein_fasta}"
interproscan_file = "~{interproscan_tsv}"

# --- Parse protein FASTA for lengths and descriptions ---
protein_info = {}  # pid -> (length, description)
current_id = None
current_desc = ""
current_seq = []

with open(protein_fasta_file) as fh:
    for line in fh:
        if line.startswith(">"):
            if current_id:
                protein_info[current_id] = (len("".join(current_seq)), current_desc)
            parts = line[1:].rstrip("\n").split(None, 1)
            current_id = parts[0]
            current_desc = parts[1] if len(parts) > 1 else ""
            current_seq = []
        else:
            current_seq.append(line.strip())
    if current_id:
        protein_info[current_id] = (len("".join(current_seq)), current_desc)

# --- Parse InterProScan TSV ---
# Columns (0-indexed): 0=protein, 3=analysis, 4=sig_acc, 5=sig_desc, 13=GO terms
interproscan_domains = {}  # pid -> list of domain strings
interproscan_go = {}       # pid -> set of GO terms

with open(interproscan_file) as fh:
    for line in fh:
        if line.startswith("#") or not line.strip():
            continue
        fields = line.rstrip("\n").split("\t")
        if len(fields) < 6:
            continue
        pid = fields[0].split()[0]
        analysis = fields[3]
        sig_acc = fields[4]
        sig_desc = fields[5] if fields[5] != "-" else ""

        domain = f"{analysis}:{sig_acc}"
        if sig_desc:
            domain += f" ({sig_desc})"
        interproscan_domains.setdefault(pid, []).append(domain)

        # GO terms at column 13 (0-indexed)
        if len(fields) > 13 and fields[13] and fields[13] != "-":
            for go in fields[13].split("|"):
                go = go.strip()
                if go:
                    interproscan_go.setdefault(pid, set()).add(go)

# --- Parse interval-protein map ---
rows = []
with open(interval_protein_map_file) as fh:
    fh.readline()  # skip header
    for line in fh:
        fields = line.strip().split("\t")
        if len(fields) < 5:
            continue
        rows.append(fields)

# --- Write output ---
with open("interval_annotations.tsv", "w") as out:
    out.write("interval_chrom\tinterval_start\tinterval_end\tgene_id\tprotein_id\t"
              "protein_length\tinterproscan_domains\tgo_terms\tdescription\n")

    for fields in rows:
        chrom, start, end, gene_id, pid = fields
        length, desc = protein_info.get(pid, (0, ""))
        domains = ";".join(interproscan_domains.get(pid, []))
        go = ";".join(sorted(interproscan_go.get(pid, set())))

        out.write(f"{chrom}\t{start}\t{end}\t{gene_id}\t{pid}\t"
                  f"{length}\t{domains}\t{go}\t{desc}\n")

print(f"BuildIntervalAnnotationTable: {len(rows)} rows written", file=sys.stderr)
PYEOF
  >>>

  output {
    File interval_annotations = "interval_annotations.tsv"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "1 GB"
    cpu: 1
  }
}
