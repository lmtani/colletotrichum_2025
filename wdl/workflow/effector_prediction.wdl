version 1.0

import "../tasks/preprocess_fasta.wdl" as preprocess
import "../tasks/signalp.wdl" as signalp
import "../tasks/filter_signalp.wdl" as filter_sp
import "../tasks/tmhmm.wdl" as tmhmm
import "../tasks/filter_tmhmm.wdl" as filter_tm
import "../tasks/predgpi.wdl" as predgpi
import "../tasks/filter_predgpi.wdl" as filter_gpi
import "../tasks/pepstats.wdl" as pepstats
import "../tasks/effectorp.wdl" as effectorp
import "../tasks/interproscan.wdl" as interproscan
import "../tasks/orthofinder.wdl" as orthofinder
import "../tasks/validate_proteomes.wdl" as validate
import "../tasks/collect_evidences.wdl" as collect

workflow EffectorPrediction {
  input {
    # Required input
    File proteome_fasta

    # Optional parameters with defaults
    Int min_length = 50
    String organism = "euk"
    Int sp_max_end = 70
    Int max_length = 300
    Int min_cysteines = 4
    Float min_cysteine_pct = 2.0
    Boolean fungal_mode = true

    # CPU/thread settings (only for tools that support it)
    Int signalp_cpu = 8
    Int interproscan_cpu = 8

    # OrthoFinder inputs
    File proteomes_tar_gz
    String target_species = "Colletotrichum_truncatum_2024"
    Array[String] pathogenic_species = ["Colletotrichum_musicola", "Colletotrichum_plurivorum", "Colletotrichum_sojae"]
    Int orthofinder_threads = 8
  }

  # Step 0a: Validate proteomes - fail fast if target/pathogenic species missing from tar.gz
  call validate.ValidateProteomes {
    input:
      proteomes_tar_gz = proteomes_tar_gz,
      target_species = target_species,
      pathogenic_species = pathogenic_species
  }

  # Step 0b: OrthoFinder - comparative genomics (runs in parallel with secretome pipeline)
  call orthofinder.OrthofinderFromTarGz {
    input:
      proteomes_tar_gz = ValidateProteomes.validated_tar_gz,
      threads = orthofinder_threads
  }

  # Step 1: Preprocess FASTA (remove short sequences, non-M starts, internal stops)
  call preprocess.PreprocessFasta {
    input:
      fasta = proteome_fasta,
      min_length = min_length
  }

  # Step 2: SignalP - predict signal peptides
  call signalp.SignalP {
    input:
      fasta = PreprocessFasta.filtered_fasta,
      organism = organism,
      cpu = signalp_cpu
  }

  # Step 3: Filter SignalP - extract only sequences with SP
  call filter_sp.FilterSignalP {
    input:
      prediction_results = SignalP.prediction_results,
      fasta = PreprocessFasta.filtered_fasta
  }

  # Step 4: TMHMM - predict transmembrane helices
  call tmhmm.TMHMM {
    input:
      fasta = FilterSignalP.secretome_fasta
  }

  # Step 5: Filter TMHMM - remove sequences with TM domains outside SP region
  call filter_tm.FilterTMHMM {
    input:
      tmhmm_short = TMHMM.short_output,
      fasta = FilterSignalP.secretome_fasta,
      sp_max_end = sp_max_end
  }

  # Step 6: PredGPI - predict GPI-anchored proteins
  call predgpi.PredGPI {
    input:
      fasta = FilterTMHMM.filtered_fasta
  }

  # Step 7: Filter PredGPI - remove GPI-anchored proteins
  call filter_gpi.FilterPredGPI {
    input:
      gpi_gff3 = PredGPI.gpi_results,
      fasta = FilterTMHMM.filtered_fasta
  }

  # Step 8: Pepstats - characterize secretome composition and flag SCRPs
  call pepstats.Pepstats {
    input:
      fasta = FilterPredGPI.filtered_fasta,
      max_length = max_length,
      min_cysteines = min_cysteines,
      min_cysteine_pct = min_cysteine_pct
  }

  # Step 9: EffectorP - predict effectors from full candidate secretome
  call effectorp.EffectorP {
    input:
      fasta = FilterPredGPI.filtered_fasta,
      fungal_mode = fungal_mode
  }

  # Step 10: InterProScan - annotate full candidate secretome
  call interproscan.InterProScan {
    input:
      fasta = FilterPredGPI.filtered_fasta,
      cpu = interproscan_cpu
  }

  # Step 11: Collect evidences - consolidate all predictions with orthology data
  call collect.CollectEvidences {
    input:
      orthogroups_tsv = OrthofinderFromTarGz.orthogroups_tsv,
      orthogroups_gene_count = OrthofinderFromTarGz.orthogroups_genecount,
      unassigned_genes = OrthofinderFromTarGz.ortogroups_unassigned_genes,
      target_species = target_species,
      pathogenic_species = pathogenic_species,
      candidate_secretome = FilterPredGPI.filtered_fasta,
      effectorp_predictions = EffectorP.predictions,
      small_cysteine_rich = Pepstats.small_cysteine_rich,
      interproscan_tsv = InterProScan.output_tsv
  }

  output {
    # Intermediate filtered FASTAs
    File preprocessed_fasta        = PreprocessFasta.filtered_fasta
    File preprocess_stats           = PreprocessFasta.filter_stats
    File secretome_fasta            = FilterSignalP.secretome_fasta
    File no_tm_fasta                = FilterTMHMM.filtered_fasta
    File candidate_secretome         = FilterPredGPI.filtered_fasta
    File small_cysteine_rich_fasta  = Pepstats.small_cysteine_rich
    File effectors_fasta            = EffectorP.effectors_fasta

    # Raw tool outputs
    File signalp_predictions        = SignalP.prediction_results
    File signalp_gff3               = SignalP.output_gff3
    File signalp_region_gff3        = SignalP.region_gff3
    File signalp_processed_fasta    = SignalP.processed_fasta
    File signalp_json               = SignalP.output_json
    Array[File] signalp_plots       = SignalP.plot_files

    File tmhmm_short                = TMHMM.short_output
    File tmhmm_long                 = TMHMM.long_output

    File predgpi_gff3               = PredGPI.gpi_results

    File pepstats_composition       = Pepstats.composition_stats

    File effectorp_predictions      = EffectorP.predictions
    File effectorp_non_effectors    = EffectorP.non_effectors_fasta

    File interproscan_tsv           = InterProScan.output_tsv
    File interproscan_gff3          = InterProScan.output_gff3
    File interproscan_json          = InterProScan.output_json

    # OrthoFinder outputs
    File orthofinder_results        = OrthofinderFromTarGz.results_tar_gz
    File orthogroups_genecount      = OrthofinderFromTarGz.orthogroups_genecount
    File orthogroups_tsv            = OrthofinderFromTarGz.orthogroups_tsv

    # Evidence table
    File evidence_table             = CollectEvidences.evidence_table
  }
}
