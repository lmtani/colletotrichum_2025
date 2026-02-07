# Parte 2: Análise de Expressão dos Candidatos a Efetores

## Objetivo
Validar e priorizar candidatos a efetores através de análise de expressão gênica durante infecção.

## Input Requerido
- **effector_candidates_scored.tsv** (output da Parte 1)
- **Dados RNA-seq:** Reads paired-end de experimentos de infecção
- **Genoma de referência:** arquivo .fasta + anotação .gtf
- **Metadados:** design experimental com réplicas biológicas

## Design Experimental Mínimo
```
Condições obrigatórias:
- Controle: fungo in vitro (meio axênico)
- Tratamento: fungo durante infecção de soja
- Réplicas biológicas: ≥ 3 por condição
- Tempo de coleta: múltiplos pontos temporais recomendados
```

## Pipeline de Análise

### Etapa 1: Controle de Qualidade
**Ferramenta:** FastQC + MultiQC
**Comando:**
```bash
fastqc *.fastq.gz -o fastqc_results/
multiqc fastqc_results/ -o multiqc_report/
```

**Critérios de aceitação:**
- Per base sequence quality ≥ Q28
- Adapter content < 5%
- Duplication levels < 50%

### Etapa 2: Trimming e Filtragem
**Ferramenta:** Trimmomatic
**Comando:**
```bash
trimmomatic PE \
  sample_R1.fastq.gz sample_R2.fastq.gz \
  sample_R1_trimmed.fastq.gz sample_R1_unpaired.fastq.gz \
  sample_R2_trimmed.fastq.gz sample_R2_unpaired.fastq.gz \
  ILLUMINACLIP:adapters.fa:2:30:10 LEADING:3 TRAILING:3 SLIDINGWINDOW:4:15 MINLEN:50
```

### Etapa 3: Alinhamento ao Genoma
**Ferramenta:** STAR
**Comando:**
```bash
# Gerar índice
STAR --runMode genomeGenerate \
     --genomeDir star_index/ \
     --genomeFastaFiles fungal_genome.fasta \
     --sjdbGTFfile fungal_annotation.gtf \
     --sjdbOverhang 149

# Alinhamento
STAR --genomeDir star_index/ \
     --readFilesIn sample_R1_trimmed.fastq.gz sample_R2_trimmed.fastq.gz \
     --readFilesCommand zcat \
     --outSAMtype BAM SortedByCoordinate \
     --quantMode GeneCounts \
     --outFileNamePrefix sample_
```

### Etapa 4: Quantificação Gênica
**Ferramenta:** featureCounts
**Comando:**
```bash
featureCounts -a fungal_annotation.gtf \
              -o gene_counts.txt \
              -p -B -C \
              *.bam
```

**Output:** Matriz de contagens (genes × amostras)

### Etapa 5: Análise de Expressão Diferencial
**Ferramenta:** DESeq2 (via R script)
**Script:**
```r
# Input: gene_counts.txt + metadata.txt
dds <- DESeqDataSetFromMatrix(countData, colData, design = ~ condition)
dds <- DESeq(dds)
results <- results(dds, contrast = c("condition", "infection", "control"))

# Critérios de significância
significant <- subset(results, padj <= 0.05 & abs(log2FoldChange) >= 1)
```

**Critérios obrigatórios:**
- FDR (padj) ≤ 0.05
- |log2FC| ≥ 1.0
- Base mean ≥ 10 (expressão mínima detectável)

### Etapa 6: Filtragem por Candidatos a Efetores
**Processo:**
```r
# Intersecção entre DEGs e candidatos
effector_candidates <- read.table("effector_candidates_scored.tsv")
effector_expression <- merge(significant, effector_candidates, by = "gene_id")
```

### Etapa 7: Classificação por Prioridade

#### Prioridade Alta:
- log2FC ≥ 2.0 durante infecção
- padj ≤ 0.01
- final_score ≥ 80 (da Parte 1)
- TPM ≥ 50 durante infecção

#### Prioridade Média:
- log2FC entre 1.0 e 2.0
- padj ≤ 0.05
- final_score ≥ 70
- TPM ≥ 20 durante infecção

#### Prioridade Baixa:
- Expressos mas sem indução significativa
- final_score ≥ 60

### Etapa 8: Análise Temporal (Se Aplicável)
**Para múltiplos pontos temporais:**
```r
# Clustering por perfil temporal
library(Mfuzz)
temporal_profiles <- cluster_temporal_expression(effector_candidates)
```

**Classificação temporal:**
- **Early response (≤ 24h):** Supressão de defesas, penetração
- **Late response (≥ 48h):** Colonização, manipulação metabólica

## Output Final

### Arquivo: effectors_final_prioritized.tsv

**Colunas obrigatórias:**
1. **gene_id**: Identificador único
2. **baseMean**: Expressão média normalizada
3. **log2FoldChange**: FC infecção vs controle
4. **padj**: FDR ajustado
5. **TPM_control**: TPM em condição controle
6. **TPM_infection**: TPM durante infecção
7. **structural_score**: Score da Parte 1 (0-100)
8. **expression_priority**: Alta/Média/Baixa
9. **temporal_class**: Early/Late/Constitutive
10. **validation_priority**: Top/Medium/Low

### Critérios de Seleção Final:
**Para validação experimental:**
- Top 20 candidatos: validation_priority = "Top"
- Diversidade temporal: incluir early e late response
- Diversidade estrutural: diferentes tamanhos e composições
