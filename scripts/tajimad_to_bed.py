#!/usr/bin/env python3
"""Convert VCFtools Tajima's D output to BED format.

Reads a Tajima's D CSV (from VCFtools --TajimaD), renames chromosomes
from contig descriptions to FASTA record IDs (e.g. Contig_0001 -> NW_027222398.1),
adds a BIN_END column, and filters by a TajimaD cutoff.

Usage:
    python scripts/tajimad_to_bed.py \
        --input data/genome/out.Tajima.D.csv \
        --fasta data/genome/GCF_014235925.2_CTRU02v2_genomic.fna.gz \
        --cutoff 2.0 \
        --output data/genome/tajimad_intervals.bed
"""

import argparse
import gzip
import sys


def parse_fasta_contig_map(fasta_path: str) -> dict[str, str]:
    """Build mapping from contig description to FASTA record ID.

    Parses headers like:
        >NW_027222398.1 ... Contig_0001, whole genome ...
    Returns: {"Contig_0001": "NW_027222398.1", ...}
    """
    contig_map = {}
    opener = gzip.open if fasta_path.endswith(".gz") else open

    with opener(fasta_path, "rt") as fh:
        for line in fh:
            if not line.startswith(">"):
                continue
            record_id = line[1:].split()[0]
            # Find Contig_XXXX in the description
            for part in line.split():
                if part.startswith("Contig_"):
                    contig_name = part.rstrip(",")
                    contig_map[contig_name] = record_id
                    break

    return contig_map


def main():
    parser = argparse.ArgumentParser(
        description="Convert Tajima's D output to BED with chromosome renaming"
    )
    parser.add_argument("--input", required=True, help="Tajima's D CSV from VCFtools")
    parser.add_argument("--fasta", required=True, help="Reference FASTA (.fna or .fna.gz)")
    parser.add_argument("--cutoff", type=float, required=True, help="Minimum TajimaD to keep")
    parser.add_argument("--output", default="-", help="Output BED file (default: stdout)")
    parser.add_argument(
        "--window-size", type=int, default=10000, help="Window size used in TajimaD (default: 10000)"
    )
    args = parser.parse_args()

    contig_map = parse_fasta_contig_map(args.fasta)
    if not contig_map:
        print("ERROR: no Contig_XXXX entries found in FASTA headers", file=sys.stderr)
        sys.exit(1)

    print(f"Loaded {len(contig_map)} contig mappings from FASTA", file=sys.stderr)

    out_fh = open(args.output, "w") if args.output != "-" else sys.stdout
    kept = 0
    skipped_chrom = 0
    skipped_cutoff = 0

    with open(args.input) as fh:
        header = fh.readline()  # skip header
        for line in fh:
            fields = line.strip().split("\t")
            if len(fields) < 4:
                continue

            contig = fields[0]
            bin_start = int(fields[1])
            tajimad = fields[3]

            # Skip NaN values
            if tajimad == "nan" or tajimad == "NaN":
                skipped_cutoff += 1
                continue

            tajimad_val = float(tajimad)

            if tajimad_val < args.cutoff:
                skipped_cutoff += 1
                continue

            chrom = contig_map.get(contig)
            if chrom is None:
                skipped_chrom += 1
                continue

            bin_end = bin_start + args.window_size
            out_fh.write(f"{chrom}\t{bin_start}\t{bin_end}\t{tajimad}\n")
            kept += 1

    if args.output != "-":
        out_fh.close()

    print(
        f"Done: {kept} intervals kept, {skipped_cutoff} below cutoff, "
        f"{skipped_chrom} unmapped chromosomes",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
