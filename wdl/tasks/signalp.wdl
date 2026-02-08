version 1.0

task SignalP {
  input {
    File fasta
    String organism = "euk"
    String output_format = "none"
    Int cpu = 1
    String extra_args = ""
  }

  command <<<
    set -euo pipefail

    signalp6 \
      --fastafile "~{fasta}" \
      --mode fast \
      --organism "~{organism}" \
      --output_dir signalp_output \
      --format "~{output_format}" \
      --write_procs ~{cpu} \
      ~{extra_args}
  >>>

  output {
    File prediction_results = "signalp_output/prediction_results.txt"
    File output_gff3        = "signalp_output/output.gff3"
    File region_gff3        = "signalp_output/region_output.gff3"
    File processed_fasta    = "signalp_output/processed_entries.fasta"
    File output_json        = "signalp_output/output.json"
    Array[File] plot_files  = glob("signalp_output/output_*_plot.*")
  }

  runtime {
    docker: "signalp:6.0i"
    memory: "4 GB"
    cpu: cpu
  }
}
