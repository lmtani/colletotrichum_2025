# Parte 1: Identificação de Candidatos a Efetores Baseada em Sequência Proteica

## Objetivo
Identificar candidatos a efetores em fungos fitopatogênicos de *Glycine max* através de análise computacional do proteoma predito.

## Input Requerido
- **Arquivo:** proteoma_predito.fasta
- **Formato:** FASTA com sequências proteicas completas
- **ID format:** Consistente com anotação genômica (ex: gene_001, protein_001)

## Pipeline Sequencial

### Etapa 1: Pré-processamento
**Objetivo:** Filtrar sequências inadequadas

```bash
# Critérios obrigatórios
- Comprimento ≥ 50 aminoácidos
- Iniciando com metionina (M)
- Sem códons de parada internos (*)
- Sequências completas (não fragmentadas)
```

**Ferramenta:** Script customizado ou SeqKit
**Output:** proteoma_filtered.fasta

### Etapa 2: Predição de Peptídeo Sinal
**Ferramenta:** SignalP 6.0
**Comando:**
```bash
signalp6 --fastafile proteoma_filtered.fasta --organism fungi --output_dir signalp_results --format short
```

**Critérios de seleção:**
- Prediction = "SP"
- CS Score ≥ 0.5
- Posição de clivagem bem definida

**Output:** secretome_candidates.fasta

### Etapa 3: Análise de Domínios Transmembrana
**Ferramenta:** TMHMM 2.0
**Comando:**
```bash
tmhmm --short secretome_candidates.fasta > tmhmm_results.txt
```

**Critérios de exclusão:**
- Number of TMHs > 0 (após região do peptídeo sinal)
- Excluir se TMhelix não coincide com peptídeo sinal

**Output:** secretome_no_tm.fasta

### Etapa 4: Predição de GPI-anchor
**Ferramenta:** PredGPI
**Comando:**
```bash
predgpi secretome_no_tm.fasta > gpi_results.txt
```

**Critério de exclusão:**
- FPrate ≤ 0.001 AND Prediction = "GPI-anchored"

**Output:** secretome_no_gpi.fasta

### Etapa 5: Análise de Composição
**Ferramenta:** EMBOSS pepstats
**Comando:**
```bash
pepstats -sequence secretome_no_gpi.fasta -outfile composition_stats.txt
```

**Filtros aplicados:**
- Comprimento ≤ 300 aminoácidos
- Número de cisteínas ≥ 4
- Percentual de cisteínas ≥ 2.0%

**Output:** small_cysteine_rich.fasta

### Etapa 6: Predição Específica de Efetores
**Ferramenta:** EffectorP 3.0
**Comando:**
```bash
EffectorP.py -i small_cysteine_rich.fasta -o effectorP_results.txt
```

**Critério:**
- Effector probability ≥ 0.5

**Output:** effector_candidates.fasta

### Etapa 7: Anotação Funcional
**Ferramenta:** InterProScan 5.0
**Comando:**
```bash
interproscan.sh -i effector_candidates.fasta -f TSV -o functional_annotation.tsv -appl Pfam,SMART,SUPERFAMILY
```

**Critérios de exclusão:**
- Domínios relacionados a metabolismo primário
- Domínios de estrutura celular
- Domínios de transporte

### Etapa 8: Análise de Similaridade
**Ferramenta:** BLASTP
**Comando:**
```bash
blastp -query effector_candidates.fasta -db swissprot -outfmt "6 qseqid sseqid pident length qcovs evalue stitle" -evalue 1e-5 -out blast_swissprot.txt
```

**Critérios de exclusão:**
- Query coverage ≥ 70% AND Percentage identity ≥ 40%
- Hits relacionados a proteínas housekeeping

### Etapa 9: Análise de Conservação
**Ferramenta:** OrthoFinder
**Input:** Proteomas de fungos relacionados (patogênicos e não-patogênicos)
**Comando:**
```bash
orthofinder -f proteomes_directory -t 8
```

**Critérios de priorização:**
- Proteínas órfãs (sem ortólogos)
- Famílias pequenas (≤ 3 membros)
- Ausentes em fungos saprofíticos

## Sistema de Scoring Final

**Arquivo de output:** effector_candidates_scored.tsv

### Colunas obrigatórias:
1. **gene_id**: Identificador único
2. **protein_length**: Comprimento em aminoácidos
3. **signal_peptide_score**: Score SignalP 6.0
4. **effectorP_probability**: Probabilidade EffectorP 3.0
5. **cysteine_count**: Número de cisteínas
6. **cysteine_percentage**: Percentual de cisteínas
7. **functional_domains**: Domínios InterPro encontrados
8. **conservation_status**: órfã/específica/conservada
9. **final_score**: Score total (0-100)

### Cálculo do Score Final:
```
final_score = (
    signal_peptide_score * 20 +
    effectorP_probability * 40 +
    size_bonus +  # 15 pontos se ≤200aa
    cysteine_bonus +  # 15 pontos se ≥6 cisteínas
    domain_bonus +  # 10 pontos se sem domínios conhecidos
    specificity_bonus  # 10 pontos se específico de patógenos
)
```

## Critérios de Seleção para Etapa 2
**Threshold recomendado:** final_score ≥ 70
**Número máximo:** Top 100 candidatos por espécie
