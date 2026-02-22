version 1.0

task ParseGff3ProteinMap {
  input {
    File gff3
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import sys

gff3_file = "~{gff3}"

# Parse GFF3 hierarchy: gene -> mRNA -> CDS
# Build mapping: gene_id -> protein_id(s)
genes = {}          # gene_id -> True (ordered dict behavior in Python 3.7+)
mrna_to_gene = {}   # mrna_id -> gene_id
gene_proteins = {}  # gene_id -> set of protein_ids

with open(gff3_file) as fh:
    for line in fh:
        if line.startswith("#") or not line.strip():
            continue
        fields = line.strip().split("\t")
        if len(fields) < 9:
            continue

        feat_type = fields[2]
        attrs = {}
        for attr in fields[8].split(";"):
            if "=" in attr:
                key, val = attr.split("=", 1)
                attrs[key] = val

        if feat_type == "gene":
            gene_id = attrs.get("ID", "")
            if gene_id:
                genes[gene_id] = True

        elif feat_type == "mRNA":
            mrna_id = attrs.get("ID", "")
            parent = attrs.get("Parent", "")
            if mrna_id and parent in genes:
                mrna_to_gene[mrna_id] = parent

        elif feat_type == "CDS":
            parent = attrs.get("Parent", "")
            gene_id = mrna_to_gene.get(parent)
            if gene_id is None:
                continue

            # Extract protein_id with fallbacks
            protein_id = attrs.get("protein_id")

            if not protein_id:
                # Fallback: Dbxref=Genbank:XP_001.1
                dbxref = attrs.get("Dbxref", "")
                for ref in dbxref.split(","):
                    if ref.startswith("Genbank:"):
                        protein_id = ref.split(":", 1)[1]
                        break

            if not protein_id:
                # Fallback: strip cds- prefix from ID
                cds_id = attrs.get("ID", "")
                if cds_id.startswith("cds-"):
                    protein_id = cds_id[4:]

            if protein_id:
                gene_proteins.setdefault(gene_id, set()).add(protein_id)

# Write output
with open("gene_protein_map.tsv", "w") as out:
    out.write("gene_id\tprotein_id\n")
    for gene_id in genes:
        if gene_id in gene_proteins:
            for protein_id in sorted(gene_proteins[gene_id]):
                out.write(f"{gene_id}\t{protein_id}\n")

total = sum(len(v) for v in gene_proteins.values())
print(f"ParseGff3ProteinMap: {total} gene-protein mappings found", file=sys.stderr)
PYEOF
  >>>

  output {
    File gene_protein_map = "gene_protein_map.tsv"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "1 GB"
    cpu: 1
  }
}
