version 1.0

task IntersectBedGff3 {
  input {
    File bed
    File gff3
    String feature_type = "gene"
  }

  command <<<
    set -euo pipefail

    python3 <<'PYEOF'
import sys

bed_file = "~{bed}"
gff3_file = "~{gff3}"
feature_type = "~{feature_type}"

# --- Parse GFF3: extract gene features ---
genes = []
with open(gff3_file) as fh:
    for line in fh:
        if line.startswith("#") or not line.strip():
            continue
        fields = line.strip().split("\t")
        if len(fields) < 9:
            continue
        if fields[2] != feature_type:
            continue
        seqid = fields[0]
        start = int(fields[3])   # 1-based inclusive
        end = int(fields[4])     # 1-based inclusive
        strand = fields[6]
        # Extract ID from attributes
        attrs = {}
        for attr in fields[8].split(";"):
            if "=" in attr:
                key, val = attr.split("=", 1)
                attrs[key] = val
        gene_id = attrs.get("ID", "")
        genes.append((seqid, start, end, strand, gene_id))

# --- Parse BED: extract intervals ---
intervals = []
with open(bed_file) as fh:
    for line in fh:
        if line.startswith("#") or not line.strip():
            continue
        fields = line.strip().split("\t")
        if len(fields) < 3:
            continue
        chrom = fields[0]
        start = int(fields[1])   # 0-based
        end = int(fields[2])     # 0-based exclusive
        intervals.append((chrom, start, end))

# --- Intersect: BED (0-based half-open) vs GFF3 (1-based inclusive) ---
# Overlap when same chrom AND (gff_start - 1) < bed_end AND gff_end > bed_start
results = set()
for chrom, istart, iend in intervals:
    for seqid, gstart, gend, strand, gene_id in genes:
        if seqid != chrom:
            continue
        if (gstart - 1) < iend and gend > istart:
            results.add((chrom, istart, iend, seqid, gstart, gend, strand, gene_id))

# --- Write output ---
with open("overlapping_genes.tsv", "w") as out:
    out.write("interval_chrom\tinterval_start\tinterval_end\tgff3_seqid\t"
              "gene_start\tgene_end\tgene_strand\tgene_id\n")
    for row in sorted(results):
        out.write("\t".join(str(x) for x in row) + "\n")

print(f"IntersectBedGff3: {len(results)} gene-interval overlaps found", file=sys.stderr)
PYEOF
  >>>

  output {
    File overlapping_genes = "overlapping_genes.tsv"
  }

  runtime {
    docker: "python:3.12-slim"
    memory: "1 GB"
    cpu: 1
  }
}
