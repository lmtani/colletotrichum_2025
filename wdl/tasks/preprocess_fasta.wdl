version 1.0

task PreprocessFasta {
  input {
    File fasta
    Int min_length = 50
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import sys

# --- Filter sequences ---
min_length = ~{min_length}

passed_count = 0
rejected_count = 0
reasons = {"too_short": 0, "no_start_M": 0, "internal_stop": 0}

with open("~{fasta}") as fin, open("filtered_proteome.fasta", "w") as fout:
    current_header = None
    current_seq = []

    def process_sequence(header, seq):
        global passed_count, rejected_count
        if not seq:
            return

        seq_str = "".join(seq)
        seq_id = header[1:].split()[0] if header else "unknown"

        # Check length
        if len(seq_str) < min_length:
            rejected_count += 1
            reasons["too_short"] += 1
            return

        # Check starts with M
        if not seq_str.startswith("M"):
            rejected_count += 1
            reasons["no_start_M"] += 1
            return

        # Check for internal stop codons (allow * only at last position)
        if "*" in seq_str[:-1]:
            rejected_count += 1
            reasons["internal_stop"] += 1
            return

        # Passed all filters
        fout.write(header + "\n")
        fout.write(seq_str + "\n")
        passed_count += 1

    for line in fin:
        line = line.rstrip("\n")
        if line.startswith(">"):
            # Process previous sequence
            if current_header:
                process_sequence(current_header, current_seq)
            # Start new sequence
            current_header = line
            current_seq = []
        else:
            current_seq.append(line)

    # Process last sequence
    if current_header:
        process_sequence(current_header, current_seq)

# Write statistics
with open("preprocess_stats.txt", "w") as fstats:
    fstats.write(f"PreprocessFasta Statistics\n")
    fstats.write(f"==========================\n")
    fstats.write(f"Minimum length threshold: {min_length} aa\n")
    fstats.write(f"Passed: {passed_count}\n")
    fstats.write(f"Rejected: {rejected_count}\n")
    fstats.write(f"  - Too short: {reasons['too_short']}\n")
    fstats.write(f"  - No start methionine: {reasons['no_start_M']}\n")
    fstats.write(f"  - Internal stop codon: {reasons['internal_stop']}\n")

print(f"PreprocessFasta: {passed_count} passed, {rejected_count} rejected", file=sys.stderr)
PYEOF
  >>>

  output {
    File filtered_fasta = "filtered_proteome.fasta"
    File filter_stats   = "preprocess_stats.txt"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "1 GB"
    cpu: 1
  }
}
