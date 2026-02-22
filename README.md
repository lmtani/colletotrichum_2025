# colletotrichum_2025

Pipeline de genômica comparativa para identificação de **Lineage-Specific Effector Candidates (LSECs)** em *Colletotrichum truncatum*, fungo patogênico da soja. Compara proteomas de 12 espécies de *Colletotrichum* usando OrthoFinder e aplica filtros sucessivos (peptídeo sinal, domínios transmembrana, âncora GPI) para obter o secretoma candidato, seguido de caracterização com EffectorP, InterProScan e análise de composição.

Documentação completa do workflow: [docs/workflow.md](docs/workflow.md)

## Requisitos

- Python >= 3.13
- [uv](https://docs.astral.sh/uv/) (gerenciador de pacotes)
- Docker (para as imagens das ferramentas bioinformáticas)

## Instalação

```bash
git clone https://github.com/taniguti/colletotrichum_2025.git
cd colletotrichum_2025
uv sync
```

### Docker images

As tasks WDL dependem de imagens Docker específicas. Cada ferramenta tem seu Dockerfile em `.dockerfiles/<tool>/`:

```bash
docker build -t signalp:6.0i .dockerfiles/signalp/
docker build -t tmhmm:2.0d .dockerfiles/tmhmm/
docker build -t effectorp:3.0 .dockerfiles/effectorp/
docker build -t interproscan:5.77-108.0 .dockerfiles/interproscan/
```

## Executar o workflow

O workflow é implementado em WDL e executado com miniwdl. Edite o arquivo de inputs conforme necessário:

```bash
# Editar inputs (paths dos FASTAs e parâmetros)
vim wdl/workflow/effector_prediction_inputs.json

# Executar
uv run miniwdl run \
  -i wdl/workflow/effector_prediction_inputs.json \
  wdl/workflow/effector_prediction.wdl \
  --verbose \
  --cfg miniwdl.conf
```

O output principal é `evidence_table.tsv` — tabela com uma linha por proteína do secretoma candidato, incluindo ortologia, predição de efetores, domínios e um score de priorização (0.0–7.0).

## Testes

Os testes usam [pytest-workflow](https://pytest-workflow.readthedocs.io/) para validar cada task WDL individualmente via miniwdl.

```bash
# Rodar todos os testes
uv run pytest -v --symlink --kwd

# Rodar testes de uma ferramenta específica
uv run pytest tests/tasks/signalp/ -v --tag signalp --symlink --kwd
```

Arquivos novos precisam estar no git staging antes de rodar testes (por causa de `--git-aware` no pytest):

```bash
git add wdl/tasks/nova_task.wdl tests/tasks/nova_task/
uv run pytest tests/tasks/nova_task/ -v --tag nova_task --symlink --kwdof
```

## Estrutura do projeto

```
colletotrichum_2025/
├── wdl/
│   ├── tasks/              # Tasks WDL individuais (13 tasks)
│   └── workflow/            # Workflow principal + inputs JSON
├── .dockerfiles/            # Dockerfiles das ferramentas
├── tests/tasks/             # Testes pytest-workflow por task
├── scripts/                 # Scripts auxiliares (download, dashboard)
├── data/                    # Dados (gitignored)
└── docs/                    # Documentação do workflow
```
