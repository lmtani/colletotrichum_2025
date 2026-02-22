# Workflow: Anotação de Intervalos Genômicos (*IntervalAnnotation*)

Pipeline computacional para identificar e anotar funcionalmente proteínas codificadas em regiões genômicas de interesse (intervalos BED), como janelas com valores elevados de Tajima's D. Implementado em WDL (`wdl/workflow/interval_annotation.wdl`) e executável via miniwdl.

## Visão geral

O workflow recebe três inputs principais:

1. **Intervalos BED** (`bed_intervals`) — arquivo BED com regiões genômicas de interesse (ex: janelas com Tajima's D acima de um cutoff).
2. **Anotação GFF3** (`genome_gff3`) — arquivo GFF3 do genoma de referência (NCBI RefSeq).
3. **Proteoma** (`protein_fasta`) — FASTA de proteínas preditas da espécie alvo.

O pipeline opera em 5 etapas sequenciais, com as duas primeiras executando em paralelo:

```mermaid
flowchart TD
    subgraph inputs["Inputs"]
        BED["bed_intervals<br/>(BED)"]
        GFF3["genome_gff3<br/>(GFF3)"]
        FASTA["protein_fasta<br/>(FASTA)"]
    end

    subgraph parallel["Etapas 1-2 (paralelas)"]
        INT["IntersectBedGff3"]
        MAP["ParseGff3ProteinMap"]
    end

    BED --> INT
    GFF3 --> INT
    GFF3 --> MAP

    EXT["ExtractProteins"]
    INT -->|overlapping_genes| EXT
    MAP -->|gene_protein_map| EXT
    FASTA --> EXT

    IPS["InterProScan"]
    EXT -->|extracted_fasta| IPS

    BUILD["BuildIntervalAnnotationTable"]
    EXT -->|interval_protein_map| BUILD
    EXT -->|extracted_fasta| BUILD
    IPS -->|interproscan_tsv| BUILD

    BUILD --> OUT["interval_annotations.tsv"]
```

## Etapas do workflow

### Etapa 1: IntersectBedGff3

Interseção espacial entre os intervalos BED e as features do tipo `gene` no GFF3. Identifica quais genes se sobrepõem (total ou parcialmente) com as regiões genômicas de interesse.

- **Inputs:** `bed_intervals`, `genome_gff3`
- **Parâmetro:** `feature_type` (default: `"gene"`)
- **Lógica:** converte coordenadas BED (0-based, half-open) e GFF3 (1-based, inclusive) para comparação correta de sobreposição
- **Output:**

| Arquivo | Formato | Descrição |
|---------|---------|-----------|
| `overlapping_genes.tsv` | TSV | Pares intervalo-gene com sobreposição. Colunas: `interval_chrom`, `interval_start`, `interval_end`, `gff3_seqid`, `gene_start`, `gene_end`, `gene_strand`, `gene_id` |

### Etapa 2: ParseGff3ProteinMap

Extração do mapeamento hierárquico gene → mRNA → CDS → proteína a partir do GFF3. Navega a hierarquia `gene` → `mRNA` (via `Parent`) → `CDS` (via `Parent`) e extrai o `protein_id` de cada CDS.

- **Input:** `genome_gff3`
- **Estratégia de extração do protein_id:** tenta (em ordem): atributo `protein_id`, `Dbxref=Genbank:XP_...`, prefixo `cds-` no ID
- **Output:**

| Arquivo | Formato | Descrição |
|---------|---------|-----------|
| `gene_protein_map.tsv` | TSV | Mapeamento gene→proteína. Colunas: `gene_id`, `protein_id` |

### Etapa 3: ExtractProteins

Cruzamento dos genes sobrepostos (etapa 1) com o mapeamento gene→proteína (etapa 2) para extrair as sequências proteicas correspondentes do FASTA.

- **Inputs:** `overlapping_genes.tsv`, `gene_protein_map.tsv`, `protein_fasta`
- **Observação:** genes sem mapeamento para proteína (ncRNA, pseudogenes) são reportados via stderr mas não interrompem a execução
- **Outputs:**

| Arquivo | Formato | Descrição |
|---------|---------|-----------|
| `extracted_proteins.fasta` | FASTA | Sequências proteicas dos genes nos intervalos |
| `interval_protein_map.tsv` | TSV | Mapeamento intervalo→gene→proteína. Colunas: `interval_chrom`, `interval_start`, `interval_end`, `gene_id`, `protein_id` |

### Etapa 4: InterProScan

Anotação funcional das proteínas extraídas com múltiplos bancos de dados (Pfam, SMART, SUPERFAMILY, Gene3D, CDD, entre outros). Inclui termos GO e pathways.

- **Input:** `extracted_proteins.fasta`
- **Parâmetros:** `goterms = true`, `pathways = true`, `cpu = 4`
- **Tratamento de FASTA vazio:** se nenhuma proteína foi extraída, gera arquivos vazios sem erro
- **Outputs:**

| Arquivo | Formato | Descrição |
|---------|---------|-----------|
| `interproscan_output.tsv` | TSV | Uma linha por domínio encontrado (accession, análise, descrição, GO, pathways) |
| `interproscan_output.gff3` | GFF3 | Domínios em coordenadas de sequência |
| `interproscan_output.json` | JSON | Resultados completos em JSON |

### Etapa 5: BuildIntervalAnnotationTable

Consolidação de todas as informações numa tabela final: associa cada proteína ao seu intervalo genômico de origem, comprimento, descrição, domínios InterProScan e termos GO.

- **Inputs:** `interval_protein_map.tsv`, `extracted_proteins.fasta`, `interproscan_output.tsv`
- **Output:**

| Arquivo | Formato | Descrição |
|---------|---------|-----------|
| `interval_annotations.tsv` | TSV | **Output principal** — uma linha por par intervalo-proteína |

#### Colunas da tabela de anotação

| # | Coluna | Tipo | Descrição |
|---|--------|------|-----------|
| 1 | `interval_chrom` | String | Cromossomo/scaffold do intervalo |
| 2 | `interval_start` | Int | Posição inicial do intervalo (0-based) |
| 3 | `interval_end` | Int | Posição final do intervalo (0-based, exclusive) |
| 4 | `gene_id` | String | ID do gene no GFF3 |
| 5 | `protein_id` | String | Accession da proteína |
| 6 | `protein_length` | Int | Comprimento da proteína em aminoácidos |
| 7 | `interproscan_domains` | String | Domínios separados por `;` no formato `Database:ID (descrição)` |
| 8 | `go_terms` | String | Termos GO separados por `;` |
| 9 | `description` | String | Descrição do header FASTA da proteína |

---

## Parâmetros do workflow

| Parâmetro | Default | Descrição |
|-----------|---------|-----------|
| `bed_intervals` | *(obrigatório)* | Arquivo BED com intervalos genômicos de interesse |
| `genome_gff3` | *(obrigatório)* | GFF3 do genoma de referência (NCBI RefSeq) |
| `protein_fasta` | *(obrigatório)* | FASTA de proteínas da espécie alvo |
| `interproscan_cpu` | 4 | Threads para InterProScan |

---

## Outputs expostos pelo workflow

```
output {
  overlapping_genes      # Genes sobrepostos aos intervalos (TSV)
  gene_protein_map       # Mapeamento gene→proteína (TSV)
  extracted_fasta        # Proteínas extraídas dos intervalos (FASTA)
  interval_protein_map   # Mapeamento intervalo→gene→proteína (TSV)
  interproscan_tsv       # Domínios InterProScan (TSV)
  interproscan_gff3      # Domínios em GFF3
  interproscan_json      # InterProScan em JSON
  interval_annotations   # Tabela de anotação consolidada (TSV)
}
```

---

## Preparação dos inputs

### Arquivo BED de intervalos

O arquivo BED pode ser gerado a partir de análises de genética de populações. No caso deste projeto, usa-se a estatística D de Tajima calculada pelo VCFtools:

```bash
# Converter saída do VCFtools para BED com renomeação de cromossomos
uv run python scripts/tajimad_to_bed.py \
    --input data/genome/out.Tajima.D.csv \
    --fasta data/genome/GCF_014235925.2_CTRU02v2_genomic.fna.gz \
    --cutoff 2.0 \
    --output data/genome/tajimad_intervals.bed
```

O script `tajimad_to_bed.py` realiza o mapeamento de nomes de cromossomos (ex: `Contig_0001` → `NW_027222398.1`) a partir dos headers do FASTA de referência, e filtra janelas pelo valor mínimo de Tajima's D.

### Execução do workflow

```bash
miniwdl run \
    -i wdl/workflow/interval_annotation_inputs.json \
    wdl/workflow/interval_annotation.wdl \
    --verbose
```

---

## Ferramentas utilizadas

| Ferramenta | Versão | Função no pipeline |
|------------|--------|-------------------|
| Python | 3.12 | Interseção BED/GFF3, parsing, extração de proteínas, construção da tabela |
| InterProScan | 5.77-108.0 | Anotação funcional (domínios, GO terms, pathways) |
