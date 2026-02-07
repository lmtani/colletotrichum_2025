# Metodologia de Sequenciamento de RNA (RNA-Seq): Interação *Colletotrichum truncatum* e Soja

O experimento de transcriptoma foi desenhado para investigar a reprogramação molecular da soja (*Glycine max*) durante os estágios iniciais da infecção por *Colletotrichum truncatum*, comparando fenótipos de resistência e suscetibilidade, bem como para validar a expressão de genes de patogenicidade do fungo.

### Delineamento Experimental
*   **Material Biológico:** Fragmentos de hipocótilos de plântulas de soja coletados após a inoculação.
*   **Hospedeiro (Soja):** Foram utilizadas duas cultivares comerciais com respostas contrastantes:
    *   **Monsoy IPRO7739 (Gm1)**
    *   **IPRO8372 (Gm2)**
*   **Patógeno (*C. truncatum*):** Foram utilizadas duas linhagens do fungo:
    *   **CMES1059**
    *   **CMES1080**
*   **Interações Avaliadas:** O cruzamento das cultivares e linhagens gerou dois grupos fenotípicos:
    *   *Fenótipo Mais Resistente (MRP):* Gm1 infectada com 1080; Gm2 infectada com 1059.
    *   *Fenótipo Mais Suscetível (MSP):* Gm1 infectada com 1059; Gm2 infectada com 1080.

### Procedimento de Sequenciamento
1.  **Amostragem:** As coletas foram realizadas em quatro pontos de tempo: **0, 12, 48 e 120 horas após a inoculação (hpi)**. O ponto 0 hpi serve como controle negativo (plantas tratadas com água).
2.  **Extração e Bibliotecas:** O RNA total foi extraído de um *pool* de cinco plantas por réplica. Foram preparadas bibliotecas de RNA utilizando o kit *NEBNext Ultra RNA Library Prep Kit*.
3.  **Plataforma:** O sequenciamento foi realizado na plataforma **Illumina HiSeq4000**, gerando leituras *paired-end* de **2 × 150 bp**.
4.  **Volume de Dados:** Foram geradas um total de **48 bibliotecas** (2 cultivares × 2 linhagens × 4 tempos × 3 repetições biológicas), totalizando mais de 1,2 bilhões de *reads*. Adicionalmente, dados de crescimento do fungo *in vitro* (meio líquido batata dextrose) foram gerados para controle de expressão fúngica.

### Tabela de Dados e Acesso
As fontes fornecidas indicam que os dados brutos de sequenciamento não estão listados individualmente com códigos SRA (ex: SRRxxxx) no corpo do texto, mas estão depositados coletivamente sob um número de acesso **BioProject** no GenBank (NCBI).

| Ponto de Tempo (hpi) | Cultivares | Linhagens Fúngicas | Descrição da Amostra | Acesso aos Dados (NCBI) |
| :--- | :--- | :--- | :--- | :--- |
| **0 hpi** | Gm1, Gm2 | (Controle) | Início do ensaio (Mock/Água) | **PRJNA879726** |
| **12 hpi** | Gm1, Gm2 | 1059, 1080 | Fase de germinação/apressório (Assintomática) | **PRJNA879726** |
| **48 hpi** | Gm1, Gm2 | 1059, 1080 | Fase de penetração/biotrofia inicial | **PRJNA879726** |
| **120 hpi** | Gm1, Gm2 | 1059, 1080 | Fase necrotrófica (Sintomas severos no MSP) | **PRJNA879726** |
| **120 hpi** | (In vitro) | 1059 | Crescimento em meio de cultura (Controle fúngico)* | **PRJNA879726** / **PRJNA563581** |

> **Nota:** Para obter os arquivos `.fastq` específicos, deve-se acessar o **BioProject PRJNA879726** no SRA (Sequence Read Archive), onde as 48 bibliotecas estão listadas. O controle *in vitro* e dados usados para anotação do genoma também podem estar associados ao BioProject do genoma de referência (**PRJNA563581**).