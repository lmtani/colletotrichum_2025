#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple, Dict, List

import pandas as pd
import matplotlib.pyplot as plt


# -------------------------
# Utilitários
# -------------------------

def find_results_dir(base: Path) -> Path:
    """
    Aceita:
      - um diretório Results_*
      - um diretório que contém Results_*
      - um diretório do OrthoFinder que contém Results_*
    """
    base = base.resolve()
    if base.name.startswith("Results_"):
        return base

    # procura em profundidade 2 (cobre: results/OrthoFinder/Results_*)
    candidates = list(base.glob("**/Results_*"))
    candidates = [c for c in candidates if c.is_dir()]
    if not candidates:
        raise FileNotFoundError(f"Não encontrei Results_* dentro de: {base}")

    # pega o mais recente por mtime
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0]

def safe_read_tsv(path: Path) -> Optional[pd.DataFrame]:
    """
    Para TSVs realmente tabulares (ex: GeneCount, PerSpecies).
    """
    if not path.exists():
        return None
    return pd.read_csv(path, sep="\t")


def read_text_file(path: Path, max_lines: int = 200) -> Optional[str]:
    """
    Para arquivos 'TSV' não-estruturados (Statistics_Overall.tsv).
    Retorna texto pré-formatado para HTML.
    """
    if not path.exists():
        return None
    lines = path.read_text(errors="ignore").splitlines()
    return "\n".join(lines[:max_lines])



def ensure_outdir(outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)


def save_plot(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def html_escape(s: str) -> str:
    return (
        s.replace("&", "&amp;")
         .replace("<", "&lt;")
         .replace(">", "&gt;")
         .replace('"', "&quot;")
         .replace("'", "&#39;")
    )


# -------------------------
# Parsers
# -------------------------

@dataclass
class ParsedLog:
    version: Optional[str] = None
    seq_search: Optional[str] = None
    threads_t: Optional[str] = None
    method_M: Optional[str] = None
    msa_A: Optional[str] = None
    tree_T: Optional[str] = None
    notes: List[str] = None

def parse_log(log_path: Path) -> ParsedLog:
    pl = ParsedLog(notes=[])
    if not log_path.exists():
        return pl

    txt = log_path.read_text(errors="ignore").splitlines()

    # heurísticas: OrthoFinder muda log entre versões; pegamos sinais comuns
    for line in txt[:2000]:
        if "OrthoFinder version" in line:
            pl.version = line.strip()
        # tentativas de capturar opções
        if re.search(r"\b-S\b", line) and "diamond" in line:
            pl.seq_search = line.strip()
        if re.search(r"\b-t\b", line):
            pl.threads_t = line.strip()
        if re.search(r"\b-M\b", line):
            pl.method_M = line.strip()
        if re.search(r"\b-A\b", line):
            pl.msa_A = line.strip()
        if re.search(r"\b-T\b", line):
            pl.tree_T = line.strip()

        # warnings comuns
        if "WARNING" in line.upper() or "Error" in line or "ERROR" in line:
            pl.notes.append(line.strip())

    return pl


# -------------------------
# Métricas principais
# -------------------------

def load_gene_count(gene_count_path: Path) -> pd.DataFrame:
    """
    Orthogroups.GeneCount.tsv:
    Orthogroup <tab> species1 <tab> species2 ...
    """
    df = pd.read_csv(gene_count_path, sep="\t")
    # garantir colunas numéricas exceto Orthogroup
    for c in df.columns:
        if c != "Orthogroup":
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    return df


def compute_summary_from_gene_count(df_gc: pd.DataFrame) -> Dict:
    species_cols = [c for c in df_gc.columns if c != "Orthogroup"]

    # tamanho do orthogroup (total de genes somando espécies)
    og_size = df_gc[species_cols].sum(axis=1)

    # presença por espécie (>=1)
    presence = (df_gc[species_cols] > 0)

    # orthogroups com pelo menos 2 espécies (não “species-specific”)
    n_species_per_og = presence.sum(axis=1)
    shared_ogs = int((n_species_per_og >= 2).sum())

    # single-copy por OG: todo mundo tem exatamente 1
    # (nota: às vezes você pode querer “single-copy among present species”; aqui é estrito)
    single_copy_all = int(((df_gc[species_cols] == 1).all(axis=1)).sum())

    # species-specific OGs: só 1 espécie presente
    species_specific = int((n_species_per_og == 1).sum())

    # genes totais por espécie (na tabela de OGs)
    genes_in_ogs_by_species = df_gc[species_cols].sum(axis=0).to_dict()

    # quantos OGs cada espécie participa
    ogs_by_species = (df_gc[species_cols] > 0).sum(axis=0).to_dict()

    return {
        "num_orthogroups": int(df_gc.shape[0]),
        "num_species": int(len(species_cols)),
        "shared_orthogroups_ge2species": shared_ogs,
        "species_specific_orthogroups": species_specific,
        "strict_single_copy_orthogroups_all_species": single_copy_all,
        "genes_in_orthogroups_by_species": genes_in_ogs_by_species,
        "orthogroups_participated_by_species": ogs_by_species,
        "orthogroup_size_stats": {
            "min": int(og_size.min()),
            "p50": int(og_size.median()),
            "p90": int(og_size.quantile(0.90)),
            "max": int(og_size.max()),
            "mean": float(og_size.mean()),
        }
    }


def compute_pairwise_exclusive_ogs(df_gc: pd.DataFrame) -> pd.DataFrame:
    """
    Matriz NxN:
      cell[A,B] = #OGs onde A>0 e B==0 (A "exclusive vs B")
    """
    species = [c for c in df_gc.columns if c != "Orthogroup"]
    mat = pd.DataFrame(index=species, columns=species, data=0, dtype=int)
    for a in species:
        a_present = df_gc[a] > 0
        for b in species:
            b_absent = df_gc[b] == 0
            mat.loc[a, b] = int((a_present & b_absent).sum())
    return mat


# -------------------------
# Plots
# -------------------------

def plot_orthogroup_size_hist(df_gc: pd.DataFrame, out_png: Path) -> None:
    species_cols = [c for c in df_gc.columns if c != "Orthogroup"]
    og_size = df_gc[species_cols].sum(axis=1)

    fig = plt.figure()
    plt.hist(og_size, bins=60)
    plt.xlabel("Tamanho do orthogroup (#genes somando espécies)")
    plt.ylabel("Contagem de orthogroups")
    plt.yscale("log")
    save_plot(fig, out_png)


def plot_genes_in_ogs_bar(summary: Dict, out_png: Path) -> None:
    data = summary["genes_in_orthogroups_by_species"]
    s = pd.Series(data).sort_values(ascending=False)

    fig = plt.figure(figsize=(10, 4.5))
    plt.bar(s.index, s.values)
    plt.xticks(rotation=75, ha="right")
    plt.ylabel("# genes em orthogroups")
    plt.title("Genes atribuídos a orthogroups (por espécie)")
    save_plot(fig, out_png)


def plot_ogs_participation_bar(summary: Dict, out_png: Path) -> None:
    data = summary["orthogroups_participated_by_species"]
    s = pd.Series(data).sort_values(ascending=False)

    fig = plt.figure(figsize=(10, 4.5))
    plt.bar(s.index, s.values)
    plt.xticks(rotation=75, ha="right")
    plt.ylabel("# orthogroups com >=1 gene")
    plt.title("Participação em orthogroups (por espécie)")
    save_plot(fig, out_png)


def plot_pairwise_exclusive_heatmap(mat: pd.DataFrame, out_png: Path, top_n: int = 25) -> None:
    """
    Se muitas espécies, corta para top_n por soma total de exclusividades.
    """
    if mat.shape[0] > top_n:
        scores = mat.sum(axis=1).sort_values(ascending=False)
        keep = scores.head(top_n).index
        mat = mat.loc[keep, keep]

    fig = plt.figure(figsize=(10, 8))
    plt.imshow(mat.values)
    plt.colorbar(label="#OGs (A presente, B ausente)")
    plt.xticks(range(len(mat.columns)), mat.columns, rotation=90)
    plt.yticks(range(len(mat.index)), mat.index)
    plt.title("Orthogroups exclusivos por par (A vs B)")
    save_plot(fig, out_png)


# -------------------------
# HTML report
# -------------------------

def df_to_html_table(df: pd.DataFrame, max_rows: int = 30) -> str:
    if df is None:
        return "<p><i>Arquivo não encontrado.</i></p>"
    if len(df) > max_rows:
        df = df.head(max_rows).copy()
    return df.to_html(index=False, escape=True)


def series_to_html_list(s: pd.Series, max_items: int = 30) -> str:
    s = s.sort_values(ascending=False)
    items = []
    for i, (k, v) in enumerate(s.items()):
        if i >= max_items:
            items.append("<li>…</li>")
            break
        items.append(f"<li><b>{html_escape(str(k))}</b>: {html_escape(str(v))}</li>")
    return "<ul>" + "\n".join(items) + "</ul>"


def build_html(
    results_dir: Path,
    outdir: Path,
    log: ParsedLog,
    summary: Dict,
    stats_overall_text: Optional[str],
    stats_perspecies: Optional[pd.DataFrame],
    pairwise_exclusive: pd.DataFrame,
    images: Dict[str, str],
) -> str:
    title = f"OrthoFinder Dashboard — {results_dir.name}"

    notes_html = "<p><i>Sem avisos detectados no trecho analisado do log.</i></p>"
    if log.notes:
        notes_html = "<ul>" + "\n".join(f"<li>{html_escape(n)}</li>" for n in log.notes[:50]) + "</ul>"

    # pequenas métricas
    sm = summary
    ogs = sm["num_orthogroups"]
    spp = sm["num_species"]
    shared = sm["shared_orthogroups_ge2species"]
    specspec = sm["species_specific_orthogroups"]
    sc = sm["strict_single_copy_orthogroups_all_species"]

    og_size = sm["orthogroup_size_stats"]

    genes_by_species = pd.Series(sm["genes_in_orthogroups_by_species"])
    ogs_by_species = pd.Series(sm["orthogroups_participated_by_species"])

    html = f"""<!doctype html>
<html lang="pt-br">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1"/>
  <title>{html_escape(title)}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, Arial, sans-serif; margin: 24px; }}
    h1, h2, h3 {{ margin: 0.2em 0; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
    .card {{ border: 1px solid #ddd; border-radius: 10px; padding: 14px; background: #fff; }}
    .kpi {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
    .kpi .box {{ border: 1px solid #eee; border-radius: 10px; padding: 10px; background: #fafafa; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace; }}
    table {{ border-collapse: collapse; width: 100%; font-size: 0.92em; }}
    th, td {{ border: 1px solid #eee; padding: 6px 8px; }}
    th {{ background: #fafafa; text-align: left; }}
    img {{ max-width: 100%; height: auto; border: 1px solid #eee; border-radius: 8px; }}
    .small {{ color: #444; font-size: 0.92em; }}
  </style>
</head>
<body>
  <h1>{html_escape(title)}</h1>
  <p class="small">
    Results dir: <span class="mono">{html_escape(str(results_dir))}</span><br/>
    Report output: <span class="mono">{html_escape(str(outdir))}</span>
  </p>

  <h2>Resumo</h2>
  <div class="kpi">
    <div class="box"><div class="small">Espécies</div><div class="mono" style="font-size: 1.4em;">{spp}</div></div>
    <div class="box"><div class="small">Orthogroups</div><div class="mono" style="font-size: 1.4em;">{ogs}</div></div>
    <div class="box"><div class="small">OGs ≥2 espécies</div><div class="mono" style="font-size: 1.4em;">{shared}</div></div>
    <div class="box"><div class="small">OGs species-specific</div><div class="mono" style="font-size: 1.4em;">{specspec}</div></div>
    <div class="box"><div class="small">Strict single-copy (todas)</div><div class="mono" style="font-size: 1.4em;">{sc}</div></div>
  </div>

  <div class="grid" style="margin-top: 18px;">
    <div class="card">
      <h3>OrthoFinder / Log</h3>
      <div class="small mono">{html_escape(log.version or "Log.txt não encontrado ou versão não detectada")}</div>
      <div class="small" style="margin-top: 10px;">
        <b>Notas / avisos</b>
        {notes_html}
      </div>
    </div>

    <div class="card">
      <h3>Distribuição de tamanho de orthogroup</h3>
      <div class="small">
        min={og_size["min"]}, p50={og_size["p50"]}, p90={og_size["p90"]}, max={og_size["max"]}, mean={og_size["mean"]:.2f}
      </div>
      <img src="{html_escape(images["og_size_hist"])}" alt="Histogram orthogroup size"/>
    </div>
  </div>

  <div class="grid" style="margin-top: 18px;">
    <div class="card">
      <h3>Genes em orthogroups por espécie</h3>
      <img src="{html_escape(images["genes_bar"])}" alt="Genes in OGs per species"/>
      <h4 style="margin-top: 10px;">Top espécies</h4>
      {series_to_html_list(genes_by_species)}
    </div>

    <div class="card">
      <h3>Participação em orthogroups por espécie</h3>
      <img src="{html_escape(images["ogs_bar"])}" alt="OG participation per species"/>
      <h4 style="margin-top: 10px;">Top espécies</h4>
      {series_to_html_list(ogs_by_species)}
    </div>
  </div>

  <div class="card" style="margin-top: 18px;">
    <h3>Exclusividade par-a-par (A presente, B ausente)</h3>
    <p class="small">
      Interpretação: célula(A,B) = # orthogroups onde A tem ≥1 gene e B tem 0 genes.
      Se você quer “proteínas exclusivas” entre dois proteomas, essa matriz é um ótimo primeiro resumo.
    </p>
    <img src="{html_escape(images["pairwise_heatmap"])}" alt="Pairwise exclusive OGs heatmap"/>
  </div>

  <div class="grid" style="margin-top: 18px;">
    <div class="card">
        <h3>Comparative_Genomics_Statistics — Overall</h3>
        <pre class="mono">{html_escape(stats_overall_text or "Arquivo não encontrado.")}</pre>
    </div>
    <div class="card">
      <h3>Comparative_Genomics_Statistics — Per species (primeiras linhas)</h3>
      {df_to_html_table(stats_perspecies, max_rows=40)}
    </div>
  </div>

  <div class="card" style="margin-top: 18px;">
    <h3>Matriz A vs B (top-left)</h3>
    <p class="small">
      Nota: por legibilidade, o HTML não renderiza a matriz inteira quando há muitas espécies;
      consulte o CSV exportado ao lado do report se quiser tudo.
    </p>
    {pairwise_exclusive.head(20).iloc[:, :20].to_html(escape=True)}
  </div>

  <p class="small" style="margin-top: 22px;">
    Gerado por orthofinder_dashboard.py
  </p>
</body>
</html>
"""
    return html


# -------------------------
# Main
# -------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="Gera dashboard HTML para outputs do OrthoFinder.")
    ap.add_argument("--results", required=True, help="Caminho para Results_* ou diretório que contenha Results_*")
    ap.add_argument("--outdir", required=True, help="Diretório onde salvar report.html, imagens, csv e summary.json")
    args = ap.parse_args()

    results_dir = find_results_dir(Path(args.results))
    outdir = Path(args.outdir).resolve()
    ensure_outdir(outdir)

    # arquivos esperados
    log_path = results_dir / "Log.txt"

    stats_overall_path = results_dir / "Comparative_Genomics_Statistics" / "Statistics_Overall.tsv"
    stats_perspecies_path = results_dir / "Comparative_Genomics_Statistics" / "Statistics_PerSpecies.tsv"

    gene_count_path = results_dir / "Orthogroups" / "Orthogroups.GeneCount.tsv"

    if not gene_count_path.exists():
        raise FileNotFoundError(f"Não encontrei {gene_count_path} — necessário para as métricas principais.")

    # parse log
    plog = parse_log(log_path)

    # load tables
    stats_overall_text = read_text_file(stats_overall_path)
    stats_perspecies = safe_read_tsv(stats_perspecies_path)

    df_gc = load_gene_count(gene_count_path)

    # métricas
    summary = compute_summary_from_gene_count(df_gc)
    pairwise_exclusive = compute_pairwise_exclusive_ogs(df_gc)

    # export dados tabulares para uso em outros passos
    df_gc.to_csv(outdir / "Orthogroups.GeneCount.csv", index=False)
    pairwise_exclusive.to_csv(outdir / "pairwise_exclusive_orthogroups.csv")

    # plots
    images = {
        "og_size_hist": "orthogroup_size_hist.png",
        "genes_bar": "genes_in_ogs_by_species.png",
        "ogs_bar": "orthogroups_participation_by_species.png",
        "pairwise_heatmap": "pairwise_exclusive_heatmap.png",
    }

    plot_orthogroup_size_hist(df_gc, outdir / images["og_size_hist"])
    plot_genes_in_ogs_bar(summary, outdir / images["genes_bar"])
    plot_ogs_participation_bar(summary, outdir / images["ogs_bar"])
    plot_pairwise_exclusive_heatmap(pairwise_exclusive, outdir / images["pairwise_heatmap"], top_n=25)

    # write summary.json (bom para pipeline)
    with open(outdir / "summary.json", "w") as fh:
        json.dump(
            {
                "results_dir": str(results_dir),
                "summary": summary,
                "log": {
                    "version": plog.version,
                    "seq_search": plog.seq_search,
                    "threads_t": plog.threads_t,
                    "method_M": plog.method_M,
                    "msa_A": plog.msa_A,
                    "tree_T": plog.tree_T,
                    "notes": plog.notes[:200] if plog.notes else [],
                },
            },
            fh,
            indent=2,
            ensure_ascii=False,
        )

    # HTML report
    html = build_html(
        results_dir=results_dir,
        outdir=outdir,
        log=plog,
        summary=summary,
        stats_overall_text=stats_overall_text,
        stats_perspecies=stats_perspecies,
        pairwise_exclusive=pairwise_exclusive,
        images=images,
    )

    report_path = outdir / "report.html"
    report_path.write_text(html, encoding="utf-8")

    print(f"[OK] Report: {report_path}")
    print(f"[OK] Summary JSON: {outdir / 'summary.json'}")
    print(f"[OK] CSVs: {outdir / 'Orthogroups.GeneCount.csv'} , {outdir / 'pairwise_exclusive_orthogroups.csv'}")
    print(f"[OK] Images: {', '.join(str(outdir / p) for p in images.values())}")


if __name__ == "__main__":
    main()
