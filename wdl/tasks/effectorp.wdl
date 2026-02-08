version 1.0

task EffectorP {
  input {
    File fasta
    Boolean fungal_mode = true
    String extra_args = ""
  }

  command <<<
    set -euo pipefail

    # Handle empty input FASTA
    if [ ! -s "~{fasta}" ]; then
      touch predictions.tsv effectors.fasta non_effectors.fasta
      echo "EffectorP: input FASTA is empty, skipping." >&2
      exit 0
    fi

    python /opt/effectorp/EffectorP.py \
      -i "~{fasta}" \
      ~{if fungal_mode then "-f" else ""} \
      -o predictions.tsv \
      -E effectors.fasta \
      -N non_effectors.fasta \
      ~{extra_args}
  >>>

  output {
    File predictions     = "predictions.tsv"
    File effectors_fasta = "effectors.fasta"
    File non_effectors_fasta = "non_effectors.fasta"
  }

  runtime {
    docker: "effectorp:3.0"
    memory: "4 GB"
    cpu: 1
  }
}
