version 1.0

task ValidateProteomes {
  input {
    File proteomes_tar_gz
    String target_species
    Array[String] pathogenic_species
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import tarfile
import os
import sys

tar_path = "~{proteomes_tar_gz}"
target = "~{target_species}"
pathogenic = [s.strip() for s in "~{sep=',' pathogenic_species}".split(",") if s.strip()]

# Extract species names from filenames in tar.gz
species_found = set()
with tarfile.open(tar_path, "r:gz") as tf:
    for member in tf.getmembers():
        if member.isfile():
            basename = os.path.basename(member.name)
            name, _ = os.path.splitext(basename)
            if name:
                species_found.add(name)

print(f"Species in tar.gz ({len(species_found)}): {sorted(species_found)}", file=sys.stderr)

errors = []
if target not in species_found:
    errors.append(f"target_species '{target}' not found")

for sp in pathogenic:
    if sp not in species_found:
        errors.append(f"pathogenic_species '{sp}' not found")

if errors:
    print("FAIL-FAST: required species missing from proteomes tar.gz:", file=sys.stderr)
    for e in errors:
        print(f"  - {e}", file=sys.stderr)
    print(f"Available species: {sorted(species_found)}", file=sys.stderr)
    sys.exit(1)

print("ValidateProteomes: all required species found.", file=sys.stderr)
PYEOF

    # Pass-through: make input available as output to create data-flow dependency
    cp "~{proteomes_tar_gz}" validated_proteomes.tar.gz
  >>>

  output {
    File validated_tar_gz = "validated_proteomes.tar.gz"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "512 MB"
    cpu: 1
  }
}
