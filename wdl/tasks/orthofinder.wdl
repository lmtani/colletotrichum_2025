version 1.0

task OrthofinderFromTarGz {
  input {
    File proteomes_tar_gz
    Int threads = 8
    String extra_args = ""
    String results_dirname = "results"   # diretório local (relativo) onde vamos colocar outputs
    String run_name = "run"              # sufixo do Results_ via -n (opcional, mas deixa determinístico)
  }

  command <<<
    set -euo pipefail

    mkdir -p work

    # Extrai o tarball para work/
    tar -xzf "~{proteomes_tar_gz}" -C work

    # Descobre o diretório com os FASTAs (1 diretório no topo -> usa ele; senão usa work)
    if [ "$(find work -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')" = "1" ]; then
      proteomes_dir="$(find work -mindepth 1 -maxdepth 1 -type d -print -quit)"
    else
      proteomes_dir="work"
    fi

    # Roda OrthoFinder com output explícito
    orthofinder \
      -f "$proteomes_dir" \
      -t ~{threads} \
      -o "~{results_dirname}" \
      -n "~{run_name}" \
      ~{extra_args}

    # Empacota o diretório de resultados controlado
    tar -czf orthofinder_results.tar.gz "~{results_dirname}"
  >>>

  output {
    # Tarball contendo o diretório results/ inteiro (inclui OrthoFinder/Results_* etc.)
    File results_tar_gz = "orthofinder_results.tar.gz"

    # Arquivos úteis já “expostos” (sem precisar extrair o tar.gz)
    File orthogroups_genecount = "~{results_dirname}/Results_~{run_name}/Orthogroups/Orthogroups.GeneCount.tsv"
    File orthogroups_tsv = "~{results_dirname}/Results_~{run_name}/Orthogroups/Orthogroups.tsv"
    File orthogroups_txt = "~{results_dirname}/Results_~{run_name}/Orthogroups/Orthogroups.txt"
    File orthogroups_singlecopy_orthologues = "~{results_dirname}/Results_~{run_name}/Orthogroups/Orthogroups_SingleCopyOrthologues.txt"
    File ortogroups_unassigned_genes = "~{results_dirname}/Results_~{run_name}/Orthogroups/Orthogroups_UnassignedGenes.tsv"
  }

  runtime {
    docker: "quay.io/biocontainers/orthofinder:2.5.5--hdfd78af_2"
    cpu: threads
    memory: "32 GB"
  }
}
