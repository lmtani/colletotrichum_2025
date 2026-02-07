#!/usr/bin/env python3
"""
Script para criar subsets aleatórios de arquivos FASTA.

Itera todos os arquivos .faa de um diretório, seleciona randomicamente N registros
e salva em novos arquivos com nome: basename_original.subset_N.faa

Uso:
    python subset_fasta.py /caminho/para/diretorio --num-sequences 100
    python subset_fasta.py /caminho/para/diretorio -n 100 --seed 42
"""

import argparse
import random
import sys
from pathlib import Path
from typing import List

from Bio import SeqIO


def subset_fasta(
    input_file: Path,
    output_file: Path,
    num_sequences: int,
    seed: int = None,
) -> int:
    """
    Seleciona aleatoriamente N sequências de um arquivo FASTA.
    
    Args:
        input_file: Caminho do arquivo FASTA original
        output_file: Caminho do arquivo FASTA de saída
        num_sequences: Número de sequências a selecionar
        seed: Seed para reprodutibilidade (opcional)
        
    Returns:
        Número de sequências selecionadas
    """
    if seed is not None:
        random.seed(seed)
    
    # Ler todas as sequências
    sequences = list(SeqIO.parse(input_file, "fasta"))
    
    # Verificar se há sequências suficientes
    if len(sequences) < num_sequences:
        print(
            f"⚠️  Aviso: {input_file.name} tem apenas {len(sequences)} sequências, "
            f"mas {num_sequences} foram solicitadas. Usando todas.",
            file=sys.stderr,
        )
        selected = sequences
    else:
        # Selecionar aleatoriamente
        selected = random.sample(sequences, num_sequences)
    
    # Salvar subset
    SeqIO.write(selected, output_file, "fasta")
    
    return len(selected)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument(
        "directory",
        type=Path,
        help="Diretório contendo arquivos .faa",
    )
    
    parser.add_argument(
        "-n",
        "--num-sequences",
        type=int,
        required=True,
        help="Número de sequências a selecionar de cada arquivo",
    )
    
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Seed para reprodutibilidade (opcional)",
    )
    
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Modo verboso",
    )
    
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=None,
        help="Diretório de saída (padrão: mesmo diretório dos arquivos originais)",
    )
    
    args = parser.parse_args()
    
    # Validar diretório de entrada
    if not args.directory.is_dir():
        print(f"❌ Erro: '{args.directory}' não é um diretório válido", file=sys.stderr)
        sys.exit(1)
    
    # Configurar diretório de saída
    output_dir = args.output_dir if args.output_dir else args.directory
    
    # Criar diretório de saída se não existir
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"❌ Erro ao criar diretório de saída '{output_dir}': {e}", file=sys.stderr)
        sys.exit(1)
    
    # Validar número de sequências
    if args.num_sequences <= 0:
        print(f"❌ Erro: --num-sequences deve ser > 0", file=sys.stderr)
        sys.exit(1)
    
    # Encontrar todos os arquivos .faa
    faa_files = sorted(args.directory.glob("*.faa"))
    
    if not faa_files:
        print(f"❌ Erro: Nenhum arquivo .faa encontrado em '{args.directory}'", file=sys.stderr)
        sys.exit(1)
    
    print(f"📁 Processando {len(faa_files)} arquivo(s) .faa")
    print(f"📂 Diretório de saída: {output_dir}")
    if args.seed is not None:
        print(f"🌱 Seed: {args.seed}")
    print()
    
    total_processed = 0
    total_selected = 0
    
    for faa_file in faa_files:
        # Construir nome do arquivo de saída
        output_file = output_dir / f"{faa_file.stem}.subset_{args.num_sequences}.faa"
        
        try:
            num_selected = subset_fasta(
                faa_file,
                output_file,
                args.num_sequences,
                args.seed,
            )
            
            total_processed += 1
            total_selected += num_selected
            
            if args.verbose:
                print(f"✅ {faa_file.name}")
                print(f"   → {output_file.name} ({num_selected} sequências)")
            else:
                print(f"✅ {faa_file.name} → {num_selected} sequências")
                
        except Exception as e:
            print(f"❌ Erro ao processar {faa_file.name}: {e}", file=sys.stderr)
            continue
    
    print()
    print(f"✨ Concluído!")
    print(f"   Arquivos processados: {total_processed}")
    print(f"   Total de sequências selecionadas: {total_selected}")


if __name__ == "__main__":
    main()
