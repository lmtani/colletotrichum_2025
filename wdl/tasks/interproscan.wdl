version 1.0

task InterProScan {
  input {
    File fasta
    Boolean goterms = true
    Boolean pathways = true
    Int cpu = 4
    String extra_args = ""
  }

  command <<<
    set -euo pipefail

    # Handle empty input FASTA
    if [ ! -s "~{fasta}" ]; then
      touch interproscan_output.tsv interproscan_output.gff3 interproscan_output.json
      echo "InterProScan: input FASTA is empty, skipping." >&2
      exit 0
    fi

    /opt/interproscan/interproscan.sh \
      -i "~{fasta}" \
      -f TSV,GFF3,JSON \
      -dp \
      ~{if goterms then "--goterms" else ""} \
      ~{if pathways then "--pathways" else ""} \
      --cpu ~{cpu} \
      -b interproscan_output \
      ~{extra_args}
  >>>

  output {
    File output_tsv  = "interproscan_output.tsv"
    File output_gff3 = "interproscan_output.gff3"
    File output_json = "interproscan_output.json"
  }

  runtime {
    docker: "interproscan:5.77-108.0"
    memory: "8 GB"
    cpu: cpu
  }
}
