# Report 1 - Avaliacao do Pipeline EffectorPrediction

**Run:** `20260209_062807_EffectorPrediction`
**Data:** 2026-02-09
**Input:** *C. truncatum* 2024 (`Colletotrichum_truncatum_2024.faa`) + 13 proteomas comparativos

## 1. Funil do Secretoma

| Etapa | Proteinas | Filtro aplicado |
|-------|-----------|-----------------|
| Proteoma bruto | 15,733 | - |
| PreprocessFasta | 15,491 | -153 curtas (<50 aa), -89 sem Met inicial |
| SignalP (secretome) | 1,974 | 12.7% com peptideo sinal |
| TMHMM (sem TM) | 1,781 | -193 com dominios transmembrana |
| PredGPI (sem GPI) | **1,604** | -177 ancoradas por GPI |

A taxa de ~12.7% com peptideo sinal e tipica para fungos filamentosos (literatura reporta 8-15%). A remocao de ~10% por TM+GPI esta dentro do esperado para obter o secretoma candidato.

## 2. Evidence Table - Visao Geral

Total de proteinas no secretoma candidato: **1,604**

### 2.1 Categorias de linhagem (OrthoFinder)

| Categoria | Proteinas | % |
|-----------|-----------|---|
| broadly_shared | 1,487 | 92.7% |
| unassigned | 77 | 4.8% |
| species_specific | 21 | 1.3% |
| pathogen_specific | 19 | 1.2% |

### 2.2 EffectorP e SCRPs por categoria

| Categoria | EffectorP+ | % | SCRPs | % |
|-----------|-----------|---|-------|---|
| species_specific | 3/21 | 14.3% | 13/21 | 61.9% |
| pathogen_specific | 5/19 | 26.3% | 10/19 | 52.6% |
| unassigned | 28/77 | 36.4% | 31/77 | 40.3% |
| broadly_shared | 282/1,487 | 19.0% | 388/1,487 | 26.1% |

### 2.3 Distribuicao de probabilidade EffectorP (318 positivas)

- Min: 0.500 | Max: 0.982 | Media: 0.705 | Mediana: 0.711
- Alta confianca (>=0.8): 78
- Media confianca (0.6-0.8): 149
- Baixa confianca (<0.6): 91

### 2.4 InterProScan

- 1,231 proteinas (76.7%) com pelo menos um dominio anotado
- Top candidates (lineage restrita + EffectorP+) tipicamente sem dominios conhecidos - esperado para efetores

## 3. Top 8 Candidatos a LSEC

Proteinas com lineage restrita (species_specific ou pathogen_specific) E predicao positiva do EffectorP:

| Proteina | Ortogrupo | Categoria | N spp | Prob | SCRP | Dominios |
|----------|-----------|-----------|-------|------|------|----------|
| XP_036576527.2 | OG0013382 | pathogen_specific | 4 | 0.894 | - | nenhum |
| XP_070060620.1 | OG0017003 | species_specific | 1 | 0.705 | SCRP | nenhum |
| XP_036583741.1 | OG0013274 | pathogen_specific | 4 | 0.679 | SCRP | nenhum |
| XP_036587328.1 | OG0014896 | pathogen_specific | 3 | 0.633 | SCRP | nenhum |
| XP_036576688.1 | OG0016982 | species_specific | 1 | 0.575 | SCRP | disorder |
| XP_070059918.1 | OG0016982 | species_specific | 1 | 0.575 | SCRP | disorder |
| XP_036581419.2 | OG0013290 | pathogen_specific | 4 | 0.547 | SCRP | nenhum |
| XP_036582455.1 | OG0013302 | pathogen_specific | 4 | 0.511 | SCRP | nenhum |

## 4. Sanity Checks

| Verificacao | Resultado |
|-------------|-----------|
| IDs evidence_table == IDs candidate_secretome | PASS (1,604 = 1,604) |
| IDs SCRP FASTA == is_scrp na evidence_table | PASS (442 = 442) |
| broadly_shared n_species range coerente (2-11) | PASS |

## 5. Problemas Encontrados

### 5.1 BUG: CollectEvidences ignora efetores apoplasticos

O script `collect_evidences.wdl` le apenas a coluna `Cytoplasmic effector` (coluna 2) do output do EffectorP 3.0, ignorando completamente efetores apoplasticos (coluna 3).

**Formato do output EffectorP 3.0:**
```
# Identifier    Cytoplasmic effector    Apoplastic effector    Non-effector    Prediction
```

**Codigo problematico (linhas 133-134 do script embutido):**
```python
prediction = fields[1].strip().lower()   # <- so coluna "Cytoplasmic effector"
probability = float(fields[2].strip())   # <- probabilidade do citoplasmatico
```

**Impacto:**

| Tipo EffectorP | Count |
|----------------|-------|
| Cytoplasmic effector | 318 |
| Apoplastic effector | 326 |
| Apoplastic/cytoplasmic | 141 |
| Cytoplasmic/apoplastic | 58 |
| Non-effector | 960 |
| **Total efetores (perdidos)** | **644 (vs 318 reportados)** |

**326 efetores exclusivamente apoplasticos estao sendo ignorados.** Isso e biologicamente significativo: efetores apoplasticos sao muito relevantes para *Colletotrichum*, que coloniza o apoplasto durante a fase biotrofica.

**Correcao necessaria:** usar a coluna `Prediction` (coluna 5) como classificacao final, e armazenar probabilidades de ambos os tipos (citoplasmatico e apoplastico).

### 5.2 Ponto de atencao: broadly_shared com n_species baixo

118 proteinas classificadas como `broadly_shared` tem `n_species < 5`, ou seja, estao presentes em apenas 2-4 especies incluindo pelo menos 1 nao-patogenica. Dependendo da pergunta biologica, pode ser util refinar a classificacao (ex: `broadly_shared` vs `narrowly_shared`).
