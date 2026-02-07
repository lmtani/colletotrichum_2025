version 1.0

task PredGPI {
  input {
    File fasta
    String extra_args = ""
  }

  command <<<
    set -euo pipefail
    /usr/src/predgpi/predgpi.py -f "~{fasta}" -o gpi_results.gff3 ~{extra_args}
  >>>

  output {
    File gpi_results = "gpi_results.gff3"
  }

  runtime {
    docker: "bolognabiocomp/predgpi"
    memory: "2 GB"
    cpu: 1
  }
}
