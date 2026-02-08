version 1.0

task FilterTMHMM {
  input {
    File tmhmm_short
    File fasta
    Int sp_max_end = 70
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import re
import sys

# --- Parse TMHMM short output ---
keep_ids = set()
sp_max_end = ~{sp_max_end}

with open("~{tmhmm_short}") as fh:
    for line in fh:
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        fields = line.split("\t")
        if len(fields) < 5:
            continue

        seq_id = fields[0].split()[0]

        # Extract PredHel count (field with "PredHel=N")
        pred_hel = None
        topology = None
        for field in fields:
            if field.startswith("PredHel="):
                pred_hel = int(field.split("=")[1])
            elif field.startswith("Topology="):
                topology = field.split("=", 1)[1]

        if pred_hel is None:
            continue

        # No TMH domains -> keep
        if pred_hel == 0:
            keep_ids.add(seq_id)
            continue

        # Has TMH domains -> check if all are within SP region
        if topology:
            # Extract TMH positions from topology string
            # Format: "o23-45i67-89o" where numbers are TMH start-end positions
            tmh_positions = []
            for match in re.finditer(r'(\d+)-(\d+)', topology):
                start = int(match.group(1))
                end = int(match.group(2))
                tmh_positions.append((start, end))

            # Keep if all TMH domains end at or before sp_max_end
            if tmh_positions and all(end <= sp_max_end for start, end in tmh_positions):
                keep_ids.add(seq_id)

if not keep_ids:
    # Write empty FASTA so output file exists
    open("no_tm.fasta", "w").close()
    print("No sequences passed transmembrane domain filter.", file=sys.stderr)
    sys.exit(0)

# --- Extract matching sequences from original FASTA ---
with open("~{fasta}") as fin, open("no_tm.fasta", "w") as fout:
    writing = False
    for line in fin:
        if line.startswith(">"):
            seq_id = line[1:].split()[0]
            writing = seq_id in keep_ids
        if writing:
            fout.write(line)

print(f"FilterTMHMM: {len(keep_ids)} sequences without problematic TM domains", file=sys.stderr)
PYEOF
  >>>

  output {
    File filtered_fasta = "no_tm.fasta"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "1 GB"
    cpu: 1
  }
}
