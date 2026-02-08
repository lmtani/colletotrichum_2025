version 1.0

task Pepstats {
  input {
    File fasta
    Int max_length = 300
    Int min_cysteines = 4
    Float min_cysteine_pct = 2.0
    String extra_args = ""
  }

  command <<<
    set -euo pipefail

    # Handle empty input FASTA
    if [ ! -s "~{fasta}" ]; then
      touch composition_stats.txt small_cysteine_rich.fasta
      echo "Pepstats: input FASTA is empty, skipping." >&2
      exit 0
    fi

    pepstats -sequence "~{fasta}" -outfile composition_stats.txt ~{extra_args}

    python3 <<'PYEOF'
import re
import sys

# --- Parse pepstats output ---
stats = {}
current_id = None

with open("composition_stats.txt") as fh:
    for line in fh:
        m = re.match(r"^PEPSTATS of (\S+)", line)
        if m:
            current_id = m.group(1)
            stats[current_id] = {"residues": 0, "cys_count": 0, "cys_pct": 0.0}
            continue
        if current_id is None:
            continue
        m = re.search(r"Residues =\s+(\d+)", line)
        if m:
            stats[current_id]["residues"] = int(m.group(1))
            continue
        if line.startswith("C = Cys"):
            parts = line.split()
            # Format: C = Cys <count> <pct> ...
            stats[current_id]["cys_count"] = int(parts[3])
            stats[current_id]["cys_pct"] = float(parts[4])

# --- Filter sequences ---
max_length = ~{max_length}
min_cysteines = ~{min_cysteines}
min_cysteine_pct = ~{min_cysteine_pct}

passed = set()
for seq_id, s in stats.items():
    if (s["residues"] <= max_length
            and s["cys_count"] >= min_cysteines
            and s["cys_pct"] >= min_cysteine_pct):
        passed.add(seq_id)

if not passed:
    # Write empty FASTA so output file exists
    open("small_cysteine_rich.fasta", "w").close()
    print("No sequences passed the SCRP filter.", file=sys.stderr)
    sys.exit(0)

# --- Extract matching sequences from original FASTA ---
with open("~{fasta}") as fin, open("small_cysteine_rich.fasta", "w") as fout:
    writing = False
    for line in fin:
        if line.startswith(">"):
            seq_id = line[1:].split()[0]
            writing = seq_id in passed
        if writing:
            fout.write(line)

print(f"Filtered {len(passed)} small cysteine-rich proteins from {len(stats)} total.", file=sys.stderr)
PYEOF
  >>>

  output {
    File composition_stats    = "composition_stats.txt"
    File small_cysteine_rich  = "small_cysteine_rich.fasta"
  }

  runtime {
    docker: "pepstats:6.6.0"
    memory: "2 GB"
    cpu: 1
  }
}
