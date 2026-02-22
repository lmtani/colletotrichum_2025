# Workflow: Predição de Candidatos a Efetores (*EffectorPrediction*)

Pipeline computacional para identificação e priorização de **Lineage-Specific Effector Candidates (LSECs)** a partir do proteoma predito de espécies de *Colletotrichum* patogênicas à soja. Implementado em WDL (`wdl/workflow/effector_prediction.wdl`) e executável via miniwdl.

## Visão geral

O workflow recebe dois inputs principais:

1. **Proteoma alvo** (`proteome_fasta`) — FASTA de proteínas da espécie de interesse (ex: *C. truncatum*).
2. **Proteomas comparativos** (`proteomes_tar_gz`) — tarball com FASTAs de 12 espécies de *Colletotrichum* (3 patogênicas à soja + 8 não-patogênicas + 1 linhagem de *C. truncatum*).

O pipeline opera em dois fluxos paralelos que convergem na etapa final:

- **Fluxo A — Secretoma:** filtragem progressiva do proteoma alvo até obter o secretoma candidato, seguida de caracterização funcional.
- **Fluxo B — Genômica comparativa:** inferência de ortólogos entre as 12 espécies com OrthoFinder.

```mermaid
flowchart TD
    subgraph inputs["Inputs"]
        FASTA["proteome_fasta<br/>(FASTA)"]
        TAR["proteomes_tar_gz<br/>(tar.gz, 12 espécies)"]
    end

    subgraph flowB["Fluxo B — Genômica Comparativa"]
        VAL["ValidateProteomes"]
        OF["OrthoFinder"]
        TAR --> VAL --> OF
    end

    subgraph flowA["Fluxo A — Pipeline de Secretoma"]
        PP["PreprocessFasta"]
        SP["SignalP 6.0"]
        FSP["FilterSignalP"]
        TM["TMHMM 2.0"]
        FTM["FilterTMHMM"]
        GPI["PredGPI"]
        FGPI["FilterPredGPI"]
        FASTA --> PP --> SP --> FSP --> TM --> FTM --> GPI --> FGPI
    end

    subgraph charact["Caracterização (paralela)"]
        PEP["Pepstats"]
        EFF["EffectorP 3.0"]
        IPS["InterProScan"]
    end

    FGPI -->|candidate_secretome| PEP
    FGPI -->|candidate_secretome| EFF
    FGPI -->|candidate_secretome| IPS

    CE["CollectEvidences"]
    OF --> CE
    PEP --> CE
    EFF --> CE
    IPS --> CE

    CE --> OUT["evidence_table.tsv"]
```

## Etapas do workflow

### Fluxo B — Genômica comparativa

#### Etapa 0a: ValidateProteomes

Validação rápida de que as espécies alvo e patogênicas definidas nos parâmetros existem no tarball de proteomas. Falha imediatamente se alguma estiver ausente, evitando execuções longas e desnecessárias do OrthoFinder.

- **Input:** `proteomes_tar_gz`, `target_species`, `pathogenic_species`
- **Output:** `validated_proteomes.tar.gz` (pass-through do input)

#### Etapa 0b: OrthoFinder

Inferência de ortólogos entre as 12 espécies usando OrthoFinder v2.5.5. Identifica ortogrupos, genes espécie-específicos e genes não atribuídos. Executa em paralelo com o pipeline de secretoma.

- **Input:** `validated_proteomes.tar.gz`
- **Outputs:**

| Arquivo | Formato | Descrição |
|---------|---------|-----------|
| `orthofinder_results.tar.gz` | tar.gz | Resultados completos (árvores, ortólogos, estatísticas) |
| `Orthogroups.GeneCount.tsv` | TSV | Contagem de genes por espécie em cada ortogrupo |
| `Orthogroups.tsv` | TSV | Mapeamento proteína → ortogrupo |
| `Orthogroups_UnassignedGenes.tsv` | TSV | Genes não atribuídos a nenhum ortogrupo |
| `Orthogroups_SingleCopyOrthologues.txt` | TXT | Ortogrupos com exatamente 1 gene por espécie |

---

### Fluxo A — Pipeline de secretoma

#### Etapa 1: PreprocessFasta

Filtragem de sequências inadequadas para análise downstream.

- **Critérios:** comprimento >= 50 aa, inicia com metionina (M), sem stop codons internos
- **Outputs:** `filtered_proteome.fasta`, `preprocess_stats.txt`

#### Etapa 2: SignalP 6.0

Predição de peptídeos sinal. Proteínas com peptídeo sinal são candidatas a secretadas pela via clássica (via retículo endoplasmático / complexo de Golgi).

- **Input:** `filtered_proteome.fasta`
- **Outputs:** `prediction_results.txt` (TSV com classificação SP/LIPO/TM/Other), `output.gff3`, `output.json`, plots

#### Etapa 3: FilterSignalP

Extração de sequências classificadas como "SP" (signal peptide) pelo SignalP.

- **Output:** `secretome.fasta` — o secretoma inicial

#### Etapa 4: TMHMM 2.0

Predição de domínios transmembrana (TM). Proteínas com hélices TM fora da região do peptídeo sinal são proteínas de membrana, não efetores secretados.

- **Input:** `secretome.fasta`
- **Outputs:** `tmhmm_short.txt` (resumido), `tmhmm_long.txt` (topologia completa)

#### Etapa 5: FilterTMHMM

Remoção de proteínas com domínios TM fora da região do peptídeo sinal. Hélices TM até a posição 70 são toleradas (compatíveis com o peptídeo sinal).

- **Parâmetro:** `sp_max_end` (default: 70)
- **Output:** `no_tm.fasta`

#### Etapa 6: PredGPI

Predição de proteínas ancoradas por GPI (glicosilfosfatidilinositol). Proteínas GPI-ancoradas ficam presas à membrana celular e não são secretadas livremente no espaço extracelular.

- **Input:** `no_tm.fasta`
- **Output:** `gpi_results.gff3`

#### Etapa 7: FilterPredGPI

Remoção de proteínas GPI-ancoradas.

- **Output:** `no_gpi.fasta` — **secretoma candidato final** (proteínas com peptídeo sinal, sem domínios TM, sem âncora GPI)

Este FASTA alimenta as três etapas de caracterização paralelas.

---

### Caracterização do secretoma candidato (paralela)

As etapas 8, 9 e 10 executam em paralelo sobre o secretoma candidato (`no_gpi.fasta`).

#### Etapa 8: Pepstats

Análise de composição aminoacídica com EMBOSS pepstats. Identifica Small Cysteine-Rich Proteins (SCRPs) — proteínas curtas e ricas em cisteínas, um padrão frequente em efetores fúngicos.

- **Critérios SCRP:** comprimento <= 300 aa **E** cisteínas >= 4 **E** cisteínas >= 2.0%
- **Outputs:** `composition_stats.txt`, `small_cysteine_rich.fasta`

#### Etapa 9: EffectorP 3.0

Predição de efetores citoplasmáticos e apoplásticos baseada em machine learning (modo fúngico). EffectorP atribui probabilidades independentes para localização citoplasmática e apoplástica.

- **Outputs:** `predictions.tsv` (probabilidades por proteína), `effectors.fasta`, `non_effectors.fasta`

#### Etapa 10: InterProScan

Anotação funcional com múltiplos bancos de dados (Pfam, SMART, SUPERFAMILY, Gene3D, CDD, entre outros). Proteínas sem domínios conhecidos são potencialmente novos efetores.

- **Outputs:** `interproscan_output.tsv`, `interproscan_output.gff3`, `interproscan_output.json`

---

### Convergência

#### Etapa 11: CollectEvidences

Consolidação de todas as evidências (ortologia, EffectorP, SCRPs, domínios InterProScan) numa tabela única com score de priorização. Este é o **output principal** do pipeline.

- **Output:** `evidence_table.tsv` — uma linha por proteína do secretoma candidato

##### Colunas da evidence table

| # | Coluna | Tipo | Descrição |
|---|--------|------|-----------|
| 1 | `protein_id` | String | Accession da proteína na espécie alvo |
| 2 | `orthogroup` | String | ID do ortogrupo OrthoFinder ou `unassigned` |
| 3 | `lineage_category` | Categórico | Classificação filogenética (ver abaixo) |
| 4 | `n_species_in_og` | Int | Quantidade de espécies representadas no ortogrupo (0–12) |
| 5 | `effectorp_prediction` | String | Classificação EffectorP (ex: `Cytoplasmic/apoplastic effector`) |
| 6 | `effectorp_cytoplasmic` | Float | Probabilidade de efetor citoplasmático (0.0–1.0) |
| 7 | `effectorp_apoplastic` | Float | Probabilidade de efetor apoplástico (0.0–1.0) |
| 8 | `is_scrp` | Boolean | `true` se a proteína é SCRP |
| 9 | `interproscan_domains` | String | Domínios separados por `;` no formato `Database:ID (descrição)` |
| 10 | `protein_length` | Int | Comprimento em aminoácidos |
| 11 | `cysteine_count` | Int | Número absoluto de cisteínas |
| 12 | `priority_score` | Float | Score composto de priorização (0.0–7.0) |

##### Categorias de linhagem (`lineage_category`)

| Valor | Significado | Score |
|-------|-------------|-------|
| `species_specific` | Gene presente apenas na espécie alvo | 3 |
| `pathogen_specific` | Gene na espécie alvo + patogênicas, ausente nas não-patogênicas | 2 |
| `unassigned` | Gene não atribuído a nenhum ortogrupo pelo OrthoFinder | 1 |
| `broadly_shared` | Gene compartilhado com espécies não-patogênicas | 0 |

##### Cálculo do priority score

```
priority_score = lineage_score                                    # 0–3 pontos
               + max(effectorp_cytoplasmic, effectorp_apoplastic) # 0.0–1.0
               + (1 se is_scrp == true)                           # 0–1
               + (1 se interproscan_domains vazio)                # 0–1
               + (1 se protein_length <= 300)                     # 0–1
```

| Componente | Condição | Pontos | Racional |
|------------|----------|--------|----------|
| Linhagem | species_specific / pathogen_specific / unassigned / broadly_shared | 3 / 2 / 1 / 0 | Genes restritos a patógenos são candidatos mais fortes |
| EffectorP | max(prob citoplasmática, prob apoplástica) | 0.0–1.0 | Confiança do classificador de efetores |
| SCRP | Proteína pequena e rica em cisteínas | 0 ou 1 | SCRPs são enriquecidas em efetores fúngicos |
| Sem domínios | Nenhum domínio InterProScan encontrado | 0 ou 1 | Proteínas sem função conhecida = potencialmente novos efetores |
| Proteína curta | Comprimento <= 300 aa | 0 ou 1 | Efetores fúngicos tipicamente são proteínas pequenas |

**Faixa total:** 0.0 (broadly_shared, não-efetor, SCRP negativo, com domínios, grande) a 7.0 (species_specific, EffectorP = 1.0, SCRP positivo, sem domínios, curta).

---

## Parâmetros do workflow

| Parâmetro | Default | Descrição |
|-----------|---------|-----------|
| `proteome_fasta` | *(obrigatório)* | FASTA do proteoma alvo |
| `proteomes_tar_gz` | *(obrigatório)* | Tarball com proteomas de todas as espécies |
| `target_species` | `Colletotrichum_truncatum_2024` | Nome da espécie alvo (deve corresponder ao nome do .faa no tarball) |
| `pathogenic_species` | `[C. musicola, C. plurivorum, C. sojae]` | Lista de espécies patogênicas à soja |
| `min_length` | 50 | Comprimento mínimo de sequência (aa) no pré-processamento |
| `organism` | `euk` | Organismo para SignalP (`euk`, `gram+`, `gram-`) |
| `sp_max_end` | 70 | Posição máxima tolerada para hélice TM (compatível com peptídeo sinal) |
| `max_length` | 300 | Comprimento máximo para classificação como SCRP |
| `min_cysteines` | 4 | Mínimo de cisteínas para SCRP |
| `min_cysteine_pct` | 2.0 | Percentual mínimo de cisteínas para SCRP |
| `fungal_mode` | true | Usar modo fúngico do EffectorP |
| `signalp_cpu` | 8 | Threads para SignalP |
| `interproscan_cpu` | 8 | Threads para InterProScan |
| `orthofinder_threads` | 8 | Threads para OrthoFinder |

---

## Outputs expostos pelo workflow

```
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
evidence_table               # Tabela de evidências consolidada (TSV)
```

---

## Ferramentas utilizadas

| Ferramenta | Versão | Função no pipeline | Referência |
|------------|--------|--------------------|------------|
| OrthoFinder | 2.5.5 | Inferência de ortólogos | Emms & Kelly, 2019. *Genome Biology* |
| SignalP | 6.0 | Predição de peptídeo sinal | Teufel et al., 2022. *Nature Biotechnology* |
| TMHMM | 2.0 | Predição de domínios transmembrana | Krogh et al., 2001. *J. Mol. Biol.* |
| PredGPI | — | Predição de âncora GPI | Pierleoni et al., 2008. *BMC Bioinformatics* |
| EMBOSS pepstats | — | Composição aminoacídica | Rice et al., 2000. *Trends in Genetics* |
| EffectorP | 3.0 | Predição de efetores fúngicos | Sperschneider & Dodds, 2022. *Mol. Plant Pathol.* |
| InterProScan | 5.77-108.0 | Anotação funcional (domínios/famílias) | Jones et al., 2014. *Bioinformatics* |
