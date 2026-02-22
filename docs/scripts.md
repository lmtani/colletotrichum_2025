# Scripts utilitarios

Scripts auxiliares em `scripts/` para preparacao de dados do pipeline.

## download_ncbi_faa.py

Baixa proteomas (.faa) do NCBI a partir de accessions WGS ou Assembly, com rastreabilidade completa dos assemblies utilizados.

### Funcionalidades

- Aceita WGS accessions (ex: `WIGN00000000`) e Assembly accessions (ex: `GCF_014235925.2`)
- Prioriza RefSeq sobre GenBank
- Tenta `*_protein.faa.gz` primeiro, com fallback para `*_translated_cds.faa.gz`
- Registra metadados de cada download em `data/proteomes/assemblies_used.yaml`

### Dependencias

```bash
uv sync  # biopython, requests, pyyaml
```

### Uso

```bash
uv run python scripts/download_ncbi_faa.py
```

A lista de especies e accessions esta hardcoded no `main()` do script. Edite a variavel `species_list` para adicionar ou remover especies. Os proteomas sao salvos em `data/proteomes/<Especie_nome>.faa`.

### Saida

```
data/proteomes/
├── Colletotrichum_truncatum_2024.faa
├── Colletotrichum_truncatum_2020.faa
├── Colletotrichum_musicola.faa
├── ...
└── assemblies_used.yaml
```

O arquivo `assemblies_used.yaml` contem, para cada especie:
- `input_identifier`: accession original
- `assembly_accession`: accession do assembly resolvido
- `source`: RefSeq ou GenBank
- `ftp_path`: URL do diretorio FTP
- `fasta_type`: protein ou translated_cds
- `download_url`: URL exata do arquivo baixado

---

## tajimad_to_bed.py

Converte a saida do VCFtools `--TajimaD` para formato BED, renomeando cromossomos e filtrando por um cutoff.

### Problema resolvido

O VCFtools gera nomes de cromossomos baseados na descricao do FASTA (ex: `Contig_0001`), mas o GFF3 do NCBI RefSeq usa os record IDs (ex: `NW_027222398.1`). Este script faz o mapeamento automaticamente a partir dos headers do FASTA de referencia.

### Parametros

| Parametro | Obrigatorio | Descricao |
|-----------|-------------|-----------|
| `--input` | Sim | Arquivo Tajima's D do VCFtools |
| `--fasta` | Sim | FASTA de referencia (.fna ou .fna.gz) |
| `--cutoff` | Sim | Valor minimo de Tajima's D para manter |
| `--output` | Nao | Arquivo BED de saida (default: stdout) |
| `--window-size` | Nao | Tamanho da janela usada no calculo (default: 10000) |

### Uso

```bash
# Gerar BED com intervalos de Tajima's D >= 2.0
uv run python scripts/tajimad_to_bed.py \
    --input data/genome/out.Tajima.D.csv \
    --fasta data/genome/GCF_014235925.2_CTRU02v2_genomic.fna.gz \
    --cutoff 2.0 \
    --output data/genome/tajimad_intervals.bed

# Explorar diferentes cutoffs (saida em stdout)
uv run python scripts/tajimad_to_bed.py \
    --input data/genome/out.Tajima.D.csv \
    --fasta data/genome/GCF_014235925.2_CTRU02v2_genomic.fna.gz \
    --cutoff 1.5
```

### Formato de entrada

Arquivo TSV do VCFtools com colunas: `CHROM`, `BIN_START`, `N_SNPS`, `TajimaD`

```
CHROM       BIN_START  N_SNPS  TajimaD
Contig_0001 0          755     -0.952137
Contig_0001 10000      1021    -0.813819
```

### Formato de saida

BED com 4 colunas: `chrom`, `start`, `end`, `tajimaD`

```
NW_027222398.1  290000  300000  2.10634
NW_027222398.1  310000  320000  2.08588
```

### Detalhes

- Valores `NaN` de Tajima's D sao automaticamente descartados
- A coluna `N_SNPS` e removida da saida
- O mapeamento de cromossomos e construido parseando headers FASTA no formato NCBI:
  `>NW_027222398.1 ... Contig_0001, whole genome ...`
- O BED gerado pode ser usado diretamente como input do workflow `interval_annotation.wdl`
