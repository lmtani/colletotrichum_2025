#!/usr/bin/env python3
"""
Download de proteomas (.faa) do NCBI com rastreabilidade completa.

Aceita identificadores:
  - WGS accessions (ex: WIGN00000000, AMCV00000000.1)
  - Assembly accessions (GCA_/GCF_)

Fluxo:
  identifier -> assembly summary (Entrez)
  -> escolhe RefSeq (preferencial) ou GenBank
  -> baixa via HTTPS:
       *_protein.faa.gz (preferencial)
       *_translated_cds.faa.gz (fallback opcional)
  -> extrai para .faa
  -> registra metadados em YAML (assembly efetivamente usado)

Dependências:
  pip install biopython requests pyyaml
"""

from __future__ import annotations

from pathlib import Path
import gzip
import shutil
import re
from typing import Iterable, Tuple, Dict, Any

import requests
import yaml
from Bio import Entrez


# =========================
# CONFIGURAÇÕES
# =========================

Entrez.email = "ltaniguti@gmail.com"  # obrigatório pelo NCBI

OUTDIR = Path("data/proteomes")
OUTDIR.mkdir(parents=True, exist_ok=True)

METADATA_YAML = OUTDIR / "assemblies_used.yaml"

# Se TRUE, tenta *_translated_cds.faa.gz se *_protein.faa.gz não existir
FALLBACK_TRANSLATED_CDS = True

HTTP_TIMEOUT = 180  # segundos


# =========================
# REGEX / HELPERS
# =========================

_ASSEMBLY_RE = re.compile(r"^(GCA|GCF)_\d+(\.\d+)?$")


def to_plain_str(x: Any) -> str:
    """
    Converte tipos "string-like" do Biopython/Entrez (ex.: StringElement) e afins
    em str puro do Python para evitar erro de serialização no YAML.
    """
    if x is None:
        return ""
    return str(x)


def normalize_ncbi_ftp_to_https(ftp_path: str) -> str:
    ftp_path = to_plain_str(ftp_path)
    if ftp_path.startswith("ftp://"):
        return "https://" + ftp_path[len("ftp://") :]
    return ftp_path


def is_assembly_accession(acc: str) -> bool:
    return bool(_ASSEMBLY_RE.match(acc.strip()))


def url_exists(url: str) -> bool:
    try:
        r = requests.head(url, allow_redirects=True, timeout=30)
        return r.status_code == 200
    except requests.RequestException:
        return False


# =========================
# METADATA YAML
# =========================

def load_metadata() -> Dict[str, Dict[str, str]]:
    if METADATA_YAML.exists():
        with open(METADATA_YAML) as fh:
            data = yaml.safe_load(fh) or {}
            # garante dicionário "simples"
            return {to_plain_str(k): {to_plain_str(kk): to_plain_str(vv) for kk, vv in v.items()}
                    for k, v in data.items()}
    return {}


def save_metadata(metadata: Dict[str, Dict[str, str]]):
    # garante que tudo é string pura
    normalized: Dict[str, Dict[str, str]] = {}
    for sp, rec in metadata.items():
        sp_s = to_plain_str(sp)
        normalized[sp_s] = {to_plain_str(k): to_plain_str(v) for k, v in rec.items()}

    with open(METADATA_YAML, "w") as fh:
        yaml.safe_dump(
            normalized,
            fh,
            sort_keys=True,
            default_flow_style=False,
            allow_unicode=True,
        )


# =========================
# RESOLUÇÃO DE ASSEMBLY
# =========================

def resolve_assembly_and_ftp(identifier: str) -> Tuple[str, str, str]:
    """
    Retorna:
      (assembly_accession, ftp_path_https, source)

    source ∈ {"RefSeq", "GenBank"}
    """
    identifier = identifier.strip()

    # 1) Obter UID do assembly
    handle = Entrez.esearch(db="assembly", term=identifier, retmode="xml")
    sres = Entrez.read(handle)
    handle.close()

    if not sres["IdList"]:
        raise RuntimeError(f"Nenhum assembly encontrado para {identifier}")

    assembly_uid = sres["IdList"][0]

    # 2) Summary
    handle = Entrez.esummary(db="assembly", id=assembly_uid, retmode="xml")
    eres = Entrez.read(handle)
    handle.close()

    docs = eres["DocumentSummarySet"]["DocumentSummary"]
    if not docs:
        raise RuntimeError(f"Assembly sem DocumentSummary para {identifier}")

    doc = docs[0]
    assembly_acc = to_plain_str(doc["AssemblyAccession"])

    ftp_refseq = doc.get("FtpPath_RefSeq")
    ftp_genbank = doc.get("FtpPath_GenBank")

    if ftp_refseq:
        ftp_path = ftp_refseq
        source = "RefSeq"
    elif ftp_genbank:
        ftp_path = ftp_genbank
        source = "GenBank"
    else:
        raise RuntimeError(f"Assembly {assembly_acc} não possui FTP path")

    ftp_path = normalize_ncbi_ftp_to_https(ftp_path)

    return assembly_acc, ftp_path, source


# =========================
# DOWNLOAD
# =========================

def choose_faa_url(ftp_path_https: str) -> Tuple[str, str]:
    """
    Retorna (url, fasta_type) onde:
      fasta_type ∈ {"protein", "translated_cds"}
    """
    base = ftp_path_https.rstrip("/")
    assembly_dir = base.split("/")[-1]

    protein_url = f"{base}/{assembly_dir}_protein.faa.gz"
    if url_exists(protein_url):
        return protein_url, "protein"

    if FALLBACK_TRANSLATED_CDS:
        cds_url = f"{base}/{assembly_dir}_translated_cds.faa.gz"
        if url_exists(cds_url):
            return cds_url, "translated_cds"

    raise RuntimeError(f"Nenhum *_protein.faa.gz (nem fallback) em {ftp_path_https}")


def download_and_extract_faa(url: str, species_name: str) -> Path:
    print(f"  ↓ Baixando {url}")

    r = requests.get(url, stream=True, timeout=HTTP_TIMEOUT)
    r.raise_for_status()

    gz_path = OUTDIR / f"{species_name}.faa.gz"
    faa_path = OUTDIR / f"{species_name}.faa"

    with open(gz_path, "wb") as fh:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                fh.write(chunk)

    with gzip.open(gz_path, "rb") as fin, open(faa_path, "wb") as fout:
        shutil.copyfileobj(fin, fout)

    gz_path.unlink(missing_ok=True)
    return faa_path


# =========================
# PIPELINE PRINCIPAL
# =========================

def process_species(species: str, identifier: str, metadata: Dict[str, Dict[str, str]]):
    species = to_plain_str(species)
    identifier = to_plain_str(identifier)

    print(f"\n▶ {species} ({identifier})")

    assembly_acc, ftp_path, source = resolve_assembly_and_ftp(identifier)
    print(f"  Assembly: {assembly_acc}")
    print(f"  Source: {source}")
    print(f"  FTP: {ftp_path}")

    url, fasta_type = choose_faa_url(ftp_path)

    faa = download_and_extract_faa(
        url=url,
        species_name=species.replace(" ", "_"),
    )

    metadata[species] = {
        "input_identifier": identifier,
        "assembly_accession": to_plain_str(assembly_acc),
        "source": to_plain_str(source),
        "ftp_path": to_plain_str(ftp_path),
        "fasta_type": to_plain_str(fasta_type),
        "download_url": to_plain_str(url),
    }

    save_metadata(metadata)

    print(f"  ✔ Proteoma salvo em {faa}")


def main():
    metadata = load_metadata()

    species_list: Iterable[Tuple[str, str]] = [
        ("Colletotrichum truncatum 2024", "GCF_014235925.2"),
        ("Colletotrichum truncatum 2020", "GCF_014235925.1"),
        ("Colletotrichum orbiculare", "AMCV00000000.1"),
        ("Colletotrichum gloeosporioides", "AMYD00000000.1"),
        ("Colletotrichum higginsianum", "LTAN00000000.1"),
        ("Colletotrichum tofieldiae", "LFHQ00000000.1"),
        ("Colletotrichum graminicola", "ACOD00000000.1"),
        ("Colletotrichum orchidophilum", "MJBS00000000.1"),
        ("Colletotrichum fioriniae", "JARH00000000.1"),
        ("Colletotrichum nymphaeae", "JEMN00000000.1"),
        ("Colletotrichum musicola", "WIGM00000000"),
        ("Colletotrichum plurivorum", "WIGO00000000"),
        ("Colletotrichum sojae", "WIGN00000000"),
    ]

    for species, acc in species_list:
        try:
            process_species(species, acc, metadata)
        except Exception as e:
            print(f"  ✖ ERRO: {e}")


if __name__ == "__main__":
    main()
