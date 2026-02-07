# CLAUDE.md - colletotrichum_2025

## O que e este projeto

Pipeline de genomica comparativa para identificacao de **Lineage-Specific Effector Candidates (LSECs)** em *Colletotrichum truncatum*, um fungo patogenico da soja. Compara proteomas de 13 especies de *Colletotrichum* (3 patogenicas a soja + 8 nao-patogenicas + 2 versoes de C. truncatum) usando OrthoFinder para inferir ortologos e encontrar proteinas exclusivas do patogeno-alvo.

## Estrutura do projeto

```
colletotrichum_2025/
├── inputs/                        # Listas de accessions NCBI
│   ├── pathogenic-proteomes.txt   # 3 especies patogenicas a soja (C. musicola, plurivorum, sojae)
│   └── non-pathogenic-proteomes.txt # 8 especies nao-patogenicas
├── scripts/
│   ├── download_ncbi_faa.py       # Download de proteomas do NCBI (280 linhas)
│   └── orthofinder-create-dashboard.py  # Gera dashboard HTML de resultados OrthoFinder (520 linhas)
├── wdl/
│   ├── tasks/
│   │   ├── orthofinder.wdl        # Task WDL: roda OrthoFinder via Docker
│   │   └── signalp.wdl            # Task WDL: SignalP (placeholder, vazio)
│   └── workflow/
│       ├── test.wdl               # Workflow principal (chama orthofinder task)
│       └── test.json              # Parametros de input do workflow
├── data/                          # GITIGNORED - arquivos grandes
│   ├── proteomes/                 # 13 FASTAs de proteinas (.faa) + assemblies_used.yaml
│   ├── proteomes-target/          # Subconjunto teste (2 proteomas C. truncatum)
│   ├── proteomes.tar.gz           # Arquivo comprimido de todos proteomas (51 MB)
│   ├── proteomes-target.tar.gz    # Arquivo comprimido do subconjunto (9.2 MB)
│   ├── outputs/orthofinder/       # Resultados completos do OrthoFinder (~1.2 GB)
│   └── dashboard/                 # Dashboard HTML + plots + CSVs gerados
├── methodology.md                 # Metodologia para triagem in silico de LSECs (PT-BR)
├── orthofinder.md                 # Guia de interpretacao de resultados OrthoFinder (PT-BR)
├── software.md                    # Lista de ferramentas bioinformaticas usadas (PT-BR)
├── pyproject.toml                 # Config Python (uv package manager)
└── uv.lock                       # Dependencias travadas
```

## Stack tecnologico

- **Linguagem:** Python 3.13+
- **Gerenciador de pacotes:** uv
- **Dependencias Python:** biopython, matplotlib, pandas, pyyaml, requests
- **Orquestracao:** WDL (Workflow Description Language) - compativel com Cromwell/miniwdl
- **Container:** OrthoFinder v2.5.5 via Docker (`quay.io/biocontainers/orthofinder:2.5.5--hdfd78af_2`)
- **Documentacao:** Markdown em portugues (PT-BR)

## Fluxo do pipeline

1. **Aquisicao de dados** - `scripts/download_ncbi_faa.py` baixa proteomas do NCBI usando accessions de `inputs/*.txt`, salva FASTAs em `data/proteomes/` e metadados em `assemblies_used.yaml`
2. **Analise OrthoFinder** - `wdl/workflow/test.wdl` executa OrthoFinder em container Docker, recebendo `proteomes.tar.gz` como input e gerando tabelas de ortologos
3. **Dashboard** - `scripts/orthofinder-create-dashboard.py` processa resultados OrthoFinder e gera `report.html` com metricas, graficos e matriz de comparacao pareada
4. **Passos futuros (planejados):** SignalP (predicao de peptideo sinal), TMHMM (dominios transmembrana), EffectorP (predicao de efetores), InterProScan (anotacao funcional)

## Comandos uteis

```bash
# Instalar dependencias Python
uv sync

# Baixar proteomas do NCBI (exemplo)
uv run python scripts/download_ncbi_faa.py

# Gerar dashboard dos resultados OrthoFinder
uv run python scripts/orthofinder-create-dashboard.py data/outputs/orthofinder/

# Executar workflow WDL (requer miniwdl ou cromwell)
miniwdl run wdl/workflow/test.wdl -i wdl/workflow/test.json
```

## Especies analisadas

| Especie | Tipo | Accession NCBI |
|---------|------|----------------|
| C. truncatum (2020) | Alvo | - |
| C. truncatum (2024) | Alvo | - |
| C. musicola | Patogenica a soja | WIGM00000000 |
| C. plurivorum | Patogenica a soja | WIGO00000000 |
| C. sojae | Patogenica a soja | WIGN00000000 |
| C. orbiculare | Nao-patogenica | AMCV00000000.1 |
| C. gloeosporioides | Nao-patogenica | AMYD00000000.1 |
| C. higginsianum | Nao-patogenica | LTAN00000000.1 |
| C. tofieldiae | Nao-patogen
