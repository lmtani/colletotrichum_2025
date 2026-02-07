## 1️⃣ Sanidade geral da execução (sempre primeiro)

### `Log.txt`

Comece **sempre** aqui.

```bash
less results/Results_run/Log.txt
```

Verifique:

* número de espécies detectadas
* número total de genes
* método usado (`diamond`, `msa`, etc.)
* se houve warnings ou fallbacks silenciosos

Se algo estiver errado, **todo o resto fica comprometido**.

---

## 2️⃣ Quantos ortogrupos existem? Quem entrou em cada um?

### `Orthogroups/Orthogroups.tsv`

Este é **o arquivo central do OrthoFinder**.

```bash
column -t -s $'\t' results/Results_run/Orthogroups/Orthogroups.tsv | less -S
```

Cada linha:

```
Orthogroup  SpeciesA  SpeciesB  SpeciesC ...
```

Boas inspeções iniciais:

```bash
# Quantos ortogrupos no total
tail -n +2 results/Results_run/Orthogroups/Orthogroups.tsv | wc -l

# Ortogrupos single-copy (1 gene por espécie)
grep -P '\t[^\t,]+(\t[^\t,]+)*$' results/Results_run/Orthogroups/Orthogroups.tsv | wc -l
```

---

## 3️⃣ Single-copy orthologues (para filogenia)

### `Single_Copy_Orthologue_Sequences/`

Esses são **os genes “bons” para árvore de espécies**.

```bash
ls results/Results_run/Single_Copy_Orthologue_Sequences | head
```

Cada arquivo:

* FASTA
* 1 sequência por espécie

Verifique rapidamente:

```bash
grep -c '^>' results/Results_run/Single_Copy_Orthologue_Sequences/*.fa | head
```

---

## 4️⃣ Estatísticas globais (overview rápido)

### `Comparative_Genomics_Statistics/`

Contém resumos tabulares.

```bash
ls results/Results_run/Comparative_Genomics_Statistics
```

O mais útil geralmente é:

```bash
column -t -s $'\t' results/Results_run/Comparative_Genomics_Statistics/Statistics_Overall.tsv
```

Aqui você vê:

* genes por espécie
* % genes em ortogrupos
* duplicações
* single-copy %

Se algo parece estranho aqui, volte para os FASTAs.

---

## 5️⃣ Árvore de espécies (sanity check filogenético)

### `Species_Tree/`

Arquivos `.tree` / `.nwk`.

```bash
ls results/Results_run/Species_Tree
cat results/Results_run/Species_Tree/*.tree
```

Visualize com:

* **FigTree**
* **iTOL**
* **ETE3**

Pergunta-chave:

> As espécies estão agrupando como esperado biologicamente?

---

## 6️⃣ Duplicações gênicas

### `Gene_Duplication_Events/`

Útil se você estuda:

* expansão de famílias
* eventos específicos de linhagem

```bash
ls results/Results_run/Gene_Duplication_Events
```

Comece por:

```bash
column -t -s $'\t' results/Results_run/Gene_Duplication_Events/Gene_Duplications.tsv | less -S
```

---

## 7️⃣ Gene trees (quando necessário)

### `Gene_Trees/` e `Resolved_Gene_Trees/`

Só entre aqui se:

* você precisa inspecionar famílias específicas
* está estudando evolução de genes

Exemplo:

```bash
ls results/Results_run/Gene_Trees | head
```

Esses arquivos são **muitos** — geralmente você filtra por ortogrupo antes.

---

## 8️⃣ Ortólogos pareados (comparações espécie–espécie)

### `Orthologues/`

Bom para:

* análises de 1:1
* anotação cruzada

```bash
ls results/Results_run/Orthologues
```

Exemplo:

```bash
column -t -s $'\t' results/Results_run/Orthologues/SpeciesA__v__SpeciesB.tsv | less -S
```

---

## 9️⃣ Coisas para ignorar (na maioria dos casos)

* `WorkingDirectory/`
* `Orthogroup_Sequences/` (a não ser que vá realinhar)
* `Phylogenetically_Misplaced_Genes/` (só se algo estiver estranho)
* `Putative_Xenologs/` (casos específicos)

---

## 🔟 Workflow recomendado (resumo)

1. `Log.txt` → execução OK?
2. `Statistics_Overall.tsv` → números fazem sentido?
3. `Orthogroups.tsv` → estrutura geral
4. `Single_Copy_Orthologue_Sequences/` → qualidade
5. `Species_Tree/` → filogenia bate com o esperado?
6. Só então: duplicações, gene trees, etc.

---

## Dica prática para seu caso (Colletotrichum)

Para **Colletotrichum**, eu faria:

```bash
# % de genes em single-copy orthogroups por espécie
column -t -s $'\t' results/Results_run/Comparative_Genomics_Statistics/Statistics_PerSpecies.tsv

# Ver se C. sojae está se comportando como esperado
grep 'Colletotrichum_sojae' results/Results_run/Orthogroups/Orthogroups.tsv | head
```
