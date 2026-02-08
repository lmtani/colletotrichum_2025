version 1.0

task FilterPredGPI {
  input {
    File gpi_gff3
    File fasta
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import sys

# --- Parse PredGPI GFF3 output ---
gpi_ids = set()

with open("~{gpi_gff3}") as fh:
    for line in fh:
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        fields = line.split("\t")
        if len(fields) < 3:
            continue

        seq_id = fields[0].split()[0]  # seqname (column 1)
        feature = fields[2]  # feature type (column 3)

        if feature == "GPI-anchor":
            gpi_ids.add(seq_id)

# --- Extract sequences WITHOUT GPI-anchor from original FASTA ---
kept_count = 0
with open("~{fasta}") as fin, open("no_gpi.fasta", "w") as fout:
    writing = False
    for line in fin:
        if line.startswith(">"):
            seq_id = line[1:].split()[0]
            writing = seq_id not in gpi_ids
            if writing:
                kept_count += 1
        if writing:
            fout.write(line)

if kept_count == 0:
    print("Warning: All sequences had GPI-anchors predicted. Output is empty.", file=sys.stderr)

print(f"FilterPredGPI: {kept_count} sequences without GPI-anchor (removed {len(gpi_ids)})", file=sys.stderr)
PYEOF
  >>>

  output {
    File filtered_fasta = "no_gpi.fasta"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "1 GB"
    cpu: 1
  }
}
