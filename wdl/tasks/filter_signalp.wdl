version 1.0

task FilterSignalP {
  input {
    File prediction_results
    File fasta
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import sys

# --- Parse SignalP prediction_results.txt ---
sp_ids = set()

with open("~{prediction_results}") as fh:
    for line in fh:
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        fields = line.split("\t")
        if len(fields) < 2:
            continue

        seq_id = fields[0].split()[0]
        prediction = fields[1]

        if prediction == "SP":
            sp_ids.add(seq_id)

if not sp_ids:
    # Write empty FASTA so output file exists
    open("secretome.fasta", "w").close()
    print("No sequences with signal peptide (SP) predicted.", file=sys.stderr)
    sys.exit(0)

# --- Extract matching sequences from original FASTA ---
with open("~{fasta}") as fin, open("secretome.fasta", "w") as fout:
    writing = False
    for line in fin:
        if line.startswith(">"):
            seq_id = line[1:].split()[0]
            writing = seq_id in sp_ids
        if writing:
            fout.write(line)

print(f"FilterSignalP: {len(sp_ids)} sequences with signal peptide extracted", file=sys.stderr)
PYEOF
  >>>

  output {
    File secretome_fasta = "secretome.fasta"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "1 GB"
    cpu: 1
  }
}
