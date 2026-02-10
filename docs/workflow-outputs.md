# Outputs do Workflow EffectorPrediction

Documentação de todos os arquivos gerados pelo workflow `wdl/workflow/effector_prediction.wdl`. O workflow produz **27 arquivos + 1 array de plots** distribuídos em 12 etapas.

## Visão geral do fluxo de dados

```
proteome.fasta + proteomes.tar.gz
       │                  │
       │           [ValidateProteomes]
       │                  │
       │           [OrthoFinder]──────────────────────────┐
       │                  │                                │
[PreprocessFasta]         │                                │
       │            orthogroups.tsv                        │
   [SignalP]        genecount.tsv                          │
       │            unassigned.tsv                         │
  [FilterSignalP]                                          │
       │                                                   │
    [TMHMM]                                                │
       │                                                   │
  [FilterTMHMM]                                            │
       │                                                   │
   [PredGPI]                                               │
       │                                                   │
 [FilterPredGPI] → candidate_secretome.fasta               │
       │              │              │                     │
  [Pepstats]    [EffectorP]   [InterProScan]               │
       │              │              │                     │
  scrp.fasta   predictions.tsv  domains.tsv                │
       │              │              │                     │
       └──────────────┴──────────────┴─────────────────────┘
                              │
                    [CollectEvidences]
                              │
                    evidence_table.tsv
```

OrthoFinder roda em paralelo com o pipeline de secretoma. Os dois fluxos convergem na etapa final (CollectEvidences).

---

## Etapa 0a: ValidateProteomes

Validação rápida de que as espécies alvo e patogênicas existem no tarball de proteomas.

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `validated_tar_gz` | `validated_proteomes.tar.gz` | tar.gz | Pass-through do input (falha antes se espécies ausentes) |

---

## Etapa 0b: OrthoFinder

Genômica comparativa entre as 13 espécies de *Colletotrichum*.

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `results_tar_gz` | `orthofinder_results.tar.gz` | tar.gz | Resultados completos do OrthoFinder (árvores, ortólogos, estatísticas) |
| `orthogroups_genecount` | `Orthogroups.GeneCount.tsv` | TSV | Contagem de genes por espécie em cada ortogrupo. Colunas: `Orthogroup \| Sp1 \| Sp2 \| ... \| Total` |
| `orthogroups_tsv` | `Orthogroups.tsv` | TSV | Mapeamento proteína→ortogrupo. Colunas: `Orthogroup \| Sp1 \| Sp2 \| ...` (accessions separados por vírgula) |
| `orthogroups_txt` | `Orthogroups.txt` | TXT | Lista legível de ortogrupos com todos os membros |
| `orthogroups_singlecopy_orthologues` | `Orthogroups_SingleCopyOrthologues.txt` | TXT | Ortogrupos com exatamente 1 gene por espécie (útil para filogenômica) |
| `ortogroups_unassigned_genes` | `Orthogroups_UnassignedGenes.tsv` | TSV | Genes não atribuídos a nenhum ortogrupo |

---

## Etapa 1: PreprocessFasta

Filtragem de sequências inadequadas para análise downstream.

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `filtered_fasta` | `filtered_proteome.fasta` | FASTA | Sequências que passaram nos filtros: comprimento >= 50 aa, inicia com metionina, sem stop codons internos |
| `filter_stats` | `preprocess_stats.txt` | TXT | Estatísticas de filtragem (total, aprovadas, rejeitadas por critério) |

---

## Etapa 2: SignalP

Predição de peptídeo sinal com SignalP 6.0.

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `prediction_results` | `prediction_results.txt` | TSV | Predições para cada proteína: SP (signal peptide), LIPO, TM ou Other |
| `output_gff3` | `output.gff3` | GFF3 | Features de peptídeo sinal em coordenadas genômicas |
| `region_gff3` | `region_output.gff3` | GFF3 | Anotação de regiões e sítios de clivagem |
| `processed_fasta` | `processed_entries.fasta` | FASTA | Sequências processadas pelo SignalP |
| `output_json` | `output.json` | JSON | Resultados completos em formato JSON |
| `plot_files` | `output_*_plot.*` | PNG/PDF | Gráficos de predição (array de tamanho variável) |

---

## Etapa 3: FilterSignalP

Extração apenas das sequências com peptídeo sinal predito (SP).

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `secretome_fasta` | `secretome.fasta` | FASTA | Proteínas com predição "SP" — o secretoma inicial |

---

## Etapa 4: TMHMM

Predição de domínios transmembrana com TMHMM 2.0.

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `long_output` | `tmhmm_long.txt` | TXT | Saída detalhada com topologia completa (inside/outside/TMhelix por posição) |
| `short_output` | `tmhmm_short.txt` | TXT | Saída resumida: `ID len ExpAA First60 PredHel Topology` |

---

## Etapa 5: FilterTMHMM

Remoção de proteínas com domínios TM fora da região do peptídeo sinal.

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `filtered_fasta` | `no_tm.fasta` | FASTA | Secretoma sem proteínas transmembrana (permite TM até posição 70, compatível com SP) |

---

## Etapa 6: PredGPI

Predição de proteínas ancoradas por GPI (glicosilfosfatidilinositol).

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `gpi_results` | `gpi_results.gff3` | GFF3 | Sítios de ancoragem GPI preditos |

---

## Etapa 7: FilterPredGPI

Remoção de proteínas GPI-ancoradas (presas à membrana, não secretadas livremente).

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `filtered_fasta` | `no_gpi.fasta` | FASTA | **Secretoma candidato final** — proteínas secretadas sem TM nem GPI |

Este FASTA é o input para as 3 etapas de caracterização paralelas (Pepstats, EffectorP, InterProScan).

---

## Etapa 8: Pepstats

Análise de composição aminoacídica e identificação de SCRPs (Small Cysteine-Rich Proteins).

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `composition_stats` | `composition_stats.txt` | TXT | Saída EMBOSS pepstats com composição detalhada de cada proteína |
| `small_cysteine_rich` | `small_cysteine_rich.fasta` | FASTA | Proteínas que satisfazem: comprimento <= 300 aa E cisteínas >= 4 E cisteínas >= 2.0% |

---

## Etapa 9: EffectorP

Predição de efetores citoplasmáticos e apoplásticos com EffectorP 3.0 (modo fúngico).

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `predictions` | `predictions.tsv` | TSV | Predições com probabilidades. Colunas: `Identifier \| Cytoplasmic effector \| Apoplastic effector \| Non-effector \| Prediction` |
| `effectors_fasta` | `effectors.fasta` | FASTA | Sequências classificadas como efetores |
| `non_effectors_fasta` | `non_effectors.fasta` | FASTA | Sequências classificadas como não-efetores |

---

## Etapa 10: InterProScan

Anotação funcional com múltiplos bancos de dados (Pfam, SMART, SUPERFAMILY, Gene3D, CDD, etc.).

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `output_tsv` | `interproscan_output.tsv` | TSV | Uma linha por domínio encontrado. Colunas: accession, MD5, length, analysis, signature, description, start, end, score, status, date, IPR accession, IPR description, GO terms, pathways |
| `output_gff3` | `interproscan_output.gff3` | GFF3 | Domínios em coordenadas de sequência |
| `output_json` | `interproscan_output.json` | JSON | Resultados completos em JSON |

---

## Etapa 11: CollectEvidences

Consolidação de todas as evidências numa tabela única com score de priorização.

| Output WDL | Arquivo | Formato | Descrição |
|---|---|---|---|
| `evidence_table` | `evidence_table.tsv` | TSV | **Output principal do pipeline** — uma linha por proteína do secretoma candidato, 12 colunas |

### Colunas da evidence table

| # | Coluna | Tipo | Descrição |
|---|--------|------|-----------|
| 1 | `protein_id` | String | Accession da proteína na espécie alvo |
| 2 | `orthogroup` | String | ID do ortogrupo OrthoFinder ou `unassigned` |
| 3 | `lineage_category` | Categórico | Classificação filogenética (ver abaixo) |
| 4 | `n_species_in_og` | Int | Número de espécies com gene no ortogrupo (0-13) |
| 5 | `effectorp_prediction` | String | Classificação EffectorP (ex: `Cytoplasmic/apoplastic effector`, `Non-effector`) |
| 6 | `effectorp_cytoplasmic` | Float | Probabilidade de efetor citoplasmático (0.0-1.0) |
| 7 | `effectorp_apoplastic` | Float | Probabilidade de efetor apoplástico (0.0-1.0) |
| 8 | `is_scrp` | Boolean | `true` se a proteína é Small Cysteine-Rich Protein |
| 9 | `interproscan_domains` | String | Domínios separados por `;` no formato `Database:ID (descrição)` |
| 10 | `protein_length` | Int | Comprimento da sequência em aminoácidos |
| 11 | `cysteine_count` | Int | Número absoluto de cisteínas |
| 12 | `priority_score` | Float | Score composto de priorização (0.0-7.0) |

### Categorias de linhagem (`lineage_category`)

| Valor | Significado | Score |
|-------|-------------|-------|
| `species_specific` | Gene presente apenas na espécie alvo | 3 |
| `pathogen_specific` | Gene na espécie alvo + patogênicas, ausente nas não-patogênicas | 2 |
| `unassigned` | Gene não atribuído a nenhum ortogrupo | 1 |
| `broadly_shared` | Gene compartilhado com espécies não-patogênicas | 0 |

### Cálculo do priority score

```
score = lineage_score                              # 0-3 pontos
      + max(effectorp_cytoplasmic, effectorp_apoplastic)  # 0.0-1.0 pontos
      + (1 se is_scrp == true)                     # 0-1 pontos
      + (1 se interproscan_domains vazio)          # 0-1 pontos
      + (1 se protein_length <= 300)               # 0-1 pontos
```

| Componente | Condição | Pontos | Racional |
|------------|----------|--------|----------|
| Linhagem | species_specific / pathogen_specific / unassigned / broadly_shared | 3 / 2 / 1 / 0 | Genes restritos a patógenos são candidatos mais fortes |
| EffectorP | max(prob citoplasmática, prob apoplástica) | 0.0-1.0 | Confiança do classificador de efetores |
| SCRP | Proteína pequena rica em cisteínas | 0 ou 1 | SCRPs são enriquecidas em efetores fúngicos |
| Sem domínios | Nenhum domínio InterProScan encontrado | 0 ou 1 | Proteínas sem função conhecida = potencialmente novos efetores |
| Proteína curta | Comprimento <= 300 aa | 0 ou 1 | Efetores fúngicos tipicamente são proteínas pequenas |

**Faixa total:** 0.0 (broadly_shared, não-efetor, SCRP negativo, com domínios, grande) a 7.0 (species_specific, EffectorP = 1.0, SCRP positivo, sem domínios, curta).

---

## Resumo dos outputs expostos pelo workflow

```
output {
  # FASTAs intermediários
  preprocessed_fasta           # Proteoma pré-processado
  preprocess_stats             # Estatísticas de filtragem
  secretome_fasta              # Secretoma (SP+)
  no_tm_fasta                  # Secretoma sem TM
  candidate_secretome          # Secretoma candidato final (sem TM, sem GPI)
  small_cysteine_rich_fasta    # SCRPs
  effectors_fasta              # Efetores preditos (EffectorP)

  # Outputs brutos das ferramentas
  signalp_predictions          # Predições SignalP
  signalp_gff3                 # Features GFF3 SignalP
  signalp_region_gff3          # Regiões de clivagem
  signalp_processed_fasta      # Sequências processadas SignalP
  signalp_json                 # SignalP em JSON
  signalp_plots                # Gráficos SignalP (Array[File])

  tmhmm_short                  # TMHMM resumido
  tmhmm_long                   # TMHMM detalhado

  predgpi_gff3                 # Predições PredGPI

  pepstats_composition         # Composição aminoacídica

  effectorp_predictions        # Predições EffectorP (TSV)
  effectorp_non_effectors      # Não-efetores (FASTA)

  interproscan_tsv             # Domínios InterProScan (TSV)
  interproscan_gff3            # Domínios em GFF3
  interproscan_json            # InterProScan em JSON

  # OrthoFinder
  orthofinder_results          # Resultados completos (tar.gz)
  orthogroups_genecount        # Contagem de genes por espécie
  orthogroups_tsv              # Mapeamento proteína→ortogrupo

  # Output principal
  evidence_table               # Tabela de evidências (12 colunas, TSV)
}
```
