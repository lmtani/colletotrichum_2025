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
├── .dockerfiles/
│   ├── signalp/                   # Dockerfile + tarball SignalP 6.0i
│   ├── tmhmm/                     # Dockerfile + tarball TMHMM 2.0d
│   ├── effectorp/                 # Dockerfile EffectorP 3.0 (clona do GitHub)
│   └── interproscan/              # Dockerfile + tarball InterProScan 5.77-108.0
├── wdl/
│   ├── tasks/
│   │   ├── orthofinder.wdl        # Task WDL: OrthoFinder
│   │   ├── signalp.wdl            # Task WDL: SignalP 6.0i
│   │   ├── tmhmm.wdl              # Task WDL: TMHMM 2.0d
│   │   ├── effectorp.wdl          # Task WDL: EffectorP 3.0
│   │   └── interproscan.wdl       # Task WDL: InterProScan 5.77-108.0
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
- **Containers Docker:** OrthoFinder v2.5.5 (`quay.io/biocontainers/orthofinder`), SignalP 6.0i, TMHMM 2.0d, EffectorP 3.0, InterProScan 5.77-108.0
- **Testes:** pytest-workflow + miniwdl (testes de integracao das tasks WDL)
- **Documentacao:** Markdown em portugues (PT-BR)

## Fluxo do pipeline

1. **Aquisicao de dados** - `scripts/download_ncbi_faa.py` baixa proteomas do NCBI usando accessions de `inputs/*.txt`, salva FASTAs em `data/proteomes/` e metadados em `assemblies_used.yaml`
2. **Analise OrthoFinder** - `wdl/workflow/test.wdl` executa OrthoFinder em container Docker, recebendo `proteomes.tar.gz` como input e gerando tabelas de ortologos
3. **Dashboard** - `scripts/orthofinder-create-dashboard.py` processa resultados OrthoFinder e gera `report.html` com metricas, graficos e matriz de comparacao pareada
4. **SignalP** - predicao de peptideo sinal (task WDL + testes prontos)
5. **TMHMM** - predicao de dominios transmembrana (task WDL + testes prontos)
6. **EffectorP** - predicao de efetores citoplasmaticos/apoplasticos (task WDL + testes prontos)
7. **InterProScan** - anotacao funcional com multiplos bancos (task WDL + testes prontos)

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

## Como adicionar uma nova ferramenta bioinformatica ao pipeline

Padrao repetido para SignalP, TMHMM, EffectorP e InterProScan. Tres etapas:

### 1. Docker image (`.dockerfiles/<tool>/`)

- Criar `Dockerfile` no diretorio `.dockerfiles/<tool>/`
- Se a ferramenta requer tarball proprietario (SignalP, TMHMM): usar `COPY` + `RUN tar` + `rm`
- Se clona de repositorio publico (EffectorP): usar `RUN git clone`
- Se tarball muito grande (InterProScan ~6GB): usar `ADD` (auto-extrai sem camada extra)
- Definir `WORKDIR /tmp` se a ferramenta gera arquivos temporarios no diretorio corrente
- Usar path completo no `ENTRYPOINT` (ex: `/opt/tool/bin/tool`) para evitar quebra de auto-deteccao de basedir via `$0` quando ha symlinks
- Build: `docker build -t <tool>:<version> .dockerfiles/<tool>/`
- Testar manualmente antes de criar WDL: `docker run --rm -v $(pwd)/tests/data:/data <tool>:<version> /data/Colletotrichum_truncatum_2020.subset_100.faa`

### 2. Task WDL (`wdl/tasks/<tool>.wdl`)

```wdl
version 1.0

task ToolName {
  input {
    File fasta
    String extra_args = ""
  }

  command <<<
    set -euo pipefail
    /opt/tool/bin/tool ~{extra_args} "~{fasta}" > output.txt
  >>>

  output {
    File result = "output.txt"
  }

  runtime {
    docker: "tool:version"
    memory: "4 GB"
    cpu: 1
  }
}
```

- Ferramentas que escrevem em stdout (TMHMM): redirecionar com `>`
- Ferramentas com flags de output (SignalP, EffectorP, InterProScan): usar `-o`/`-b` e referenciar arquivos pelo nome
- Sempre incluir `set -euo pipefail` no command
- `extra_args` permite flexibilidade sem alterar o WDL

### 3. Testes pytest-workflow (`tests/tasks/<tool>/`)

Tres arquivos necessarios:

**`inputs.json`** - parametros WDL com notacao `TaskName.param`:
```json
{
  "ToolName.fasta": "tests/data/Colletotrichum_truncatum_2020.subset_100.faa"
}
```

**`test_<tool>.yaml`** - definicao pytest-workflow:
```yaml
- name: "Test ToolName with C. truncatum subset"
  tags:
    - toolname
    - integration
  command: >
    miniwdl run
    --task ToolName
    -i tests/tasks/<tool>/inputs.json
    -d test-output/.
    wdl/tasks/<tool>.wdl
  files:
    - path: "test-output/out/<output_name>/<filename>"
      should_exist: true
      contains:
        - "expected string"
```

**`test_custom_validation.py`** - validacoes programaticas:
```python
import json, pathlib, pytest

@pytest.mark.workflow("Test ToolName with C. truncatum subset")
def test_example(workflow_dir):
    f = pathlib.Path(workflow_dir, "test-output", "out", "<output_name>", "<filename>")
    assert f.exists()
    # validar conteudo, contagem de linhas, estrutura, etc.
```

**IMPORTANTE:** arquivos novos precisam estar no git staging antes de rodar testes (por causa do `--git-aware` no pytest):
```bash
git add wdl/tasks/<tool>.wdl tests/tasks/<tool>/
uv run pytest tests/tasks/<tool>/ -v --tag <tool> --symlink --kwdof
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
