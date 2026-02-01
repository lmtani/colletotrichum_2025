version 1.0

import "../tasks/orthofinder.wdl"

workflow TestOrthofinder {
  input {
    File proteomes_tar_gz
    Int threads = 8
    String extra_args = ""
  }

  call orthofinder.OrthofinderFromTarGz {
    input:
      proteomes_tar_gz = proteomes_tar_gz,
      threads = threads,
      extra_args = extra_args
  }

  output {
    File results_tar_gz = OrthofinderFromTarGz.results_tar_gz
    Array[File] orthogroups_tables = OrthofinderFromTarGz.orthogroups_tables
    Array[File] overall_stats = OrthofinderFromTarGz.overall_stats
    Array[File] species_tree_files = OrthofinderFromTarGz.species_tree_files
  }
}