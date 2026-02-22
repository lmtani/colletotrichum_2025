version 1.0

import "../tasks/intersect_bed_gff3.wdl" as intersect
import "../tasks/parse_gff3_protein_map.wdl" as parse_map
import "../tasks/extract_proteins.wdl" as extract
import "../tasks/interproscan.wdl" as interproscan
import "../tasks/build_interval_annotation_table.wdl" as build_table

workflow IntervalAnnotation {
  input {
    File bed_intervals
    File genome_gff3
    File protein_fasta
    Int interproscan_cpu = 4
  }

  # Steps 1+2: run in parallel (no dependencies between them)
  call intersect.IntersectBedGff3 {
    input:
      bed = bed_intervals,
      gff3 = genome_gff3
  }

  call parse_map.ParseGff3ProteinMap {
    input:
      gff3 = genome_gff3
  }

  # Step 3: depends on steps 1+2
  call extract.ExtractProteins {
    input:
      overlapping_genes = IntersectBedGff3.overlapping_genes,
      gene_protein_map = ParseGff3ProteinMap.gene_protein_map,
      protein_fasta = protein_fasta
  }

  # Step 4: InterProScan on extracted proteins
  call interproscan.InterProScan {
    input:
      fasta = ExtractProteins.extracted_fasta,
      cpu = interproscan_cpu
  }

  # Step 5: Build annotation table
  call build_table.BuildIntervalAnnotationTable {
    input:
      interval_protein_map = ExtractProteins.interval_protein_map,
      protein_fasta = ExtractProteins.extracted_fasta,
      interproscan_tsv = InterProScan.output_tsv
  }

  output {
    File overlapping_genes      = IntersectBedGff3.overlapping_genes
    File gene_protein_map       = ParseGff3ProteinMap.gene_protein_map
    File extracted_fasta        = ExtractProteins.extracted_fasta
    File interval_protein_map   = ExtractProteins.interval_protein_map
    File interproscan_tsv       = InterProScan.output_tsv
    File interproscan_gff3      = InterProScan.output_gff3
    File interproscan_json      = InterProScan.output_json
    File interval_annotations   = BuildIntervalAnnotationTable.interval_annotations
  }
}
