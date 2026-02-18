version 1.0

task Localizer {
  input {
    File fasta
    Int sp_length = 20
    String extra_args = ""
  }

  command <<<
    set -euo pipefail

    if [ ! -s "~{fasta}" ]; then
      touch results.txt
      echo "Localizer: input FASTA is empty, skipping." >&2
      exit 0
    fi

    python /opt/localizer/Scripts/LOCALIZER.py \
      -e \
      -i "~{fasta}" \
      -o localizer_out \
      -S ~{sp_length} \
      ~{extra_args}

    cp localizer_out/Results.txt results.txt
  >>>

  output {
    File predictions = "results.txt"
  }

  runtime {
    docker: "localizer:1.0.5"
    memory: "4 GB"
    cpu: 1
  }
}
