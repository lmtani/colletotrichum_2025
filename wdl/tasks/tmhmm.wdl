version 1.0

task TMHMM {
  input {
    File fasta
    String extra_args = ""
  }

  command <<<
    set -euo pipefail

    /opt/tmhmm/bin/tmhmm \
      ~{extra_args} \
      "~{fasta}" \
      > tmhmm_long.txt

    /opt/tmhmm/bin/tmhmm \
      -short \
      ~{extra_args} \
      "~{fasta}" \
      > tmhmm_short.txt
  >>>

  output {
    File long_output  = "tmhmm_long.txt"
    File short_output = "tmhmm_short.txt"
  }

  runtime {
    docker: "tmhmm:2.0d"
    memory: "2 GB"
    cpu: 1
  }
}
