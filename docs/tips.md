# Metodologia para Identificação de Candidatos a Efetores Específicos de Linhagem (LSECs)

A identificação dos candidatos a efetores específicos de linhagem (LSECs) no genoma de referência de *Colletotrichum truncatum* (versão atualizada com 22 contigs) foi realizada seguindo uma abordagem de triagem *in silico* combinada com genômica comparativa, conforme descrito anteriormente para o complexo *C. truncatum* e *C. orchidearum*.

## 1. Predição do Secretoma
O conjunto inicial de proteínas preditas foi submetido a uma filtragem para identificação de proteínas secretadas classicamente. A presença de peptídeos sinal de clivagem foi predita utilizando o software **SignalP v.5.0**. Subsequentemente, as sequências contendo domínios transmembrana ou âncoras de glicosilfosfatidilinositol (GPI) foram identificadas e removidas utilizando, respectivamente, as ferramentas **TMHMM v.2.0** e **PredGPI**. O secretoma final foi definido como o conjunto de proteínas contendo peptídeo sinal, mas ausentes de domínios transmembrana e âncoras GPI.

## 2. Análise de Genômica Comparativa e Ortologia
Para determinar a especificidade de linhagem, o secretoma de *C. truncatum* foi comparado com proteomas de outras espécies do gênero, incluindo espécies patogênicas à soja (*C. musicola*, *C. plurivorum*, *C. sojae*) e não patogênicas (ex: *C. graminicola*, *C. higginsianum*, *C. gloeosporioides*, entre outras).

As proteínas foram agrupadas com base em similaridade utilizando o software **OrthoFinder** e submetidas a buscas **BLASTp** com um *e-value cutoff* de 1E-5. Os candidatos foram classificados como **LSECs** (Lineage Specific Effector Candidates) se atendessem aos seguintes critérios de exclusividade:
*   Ausência de homologia com proteínas de qualquer outro organismo fora do gênero *Colletotrichum*.
*   Ausência de homologia com outras espécies dentro do gênero, sendo exclusivas de *C. truncatum* (LSECs específicos da espécie).

## 3. Anotação Funcional e Caracterização de Efetores
Os LSECs identificados foram submetidos a varreduras funcionais para confirmar a ausência de domínios conservados conhecidos, uma característica comum em efetores.
*   **Domínios e Homologia:** As sequências foram analisadas via **InterProScan** para identificação de domínios conservados e via BLAST contra as bases de dados **NCBI nr** e **PHI-base** (Pathogen Host Interactions). Proteínas com domínios funcionais conhecidos ou homologia fora do grupo de interesse foram descartadas.
*   **Predição de Efetores:** A probabilidade das proteínas secretadas atuarem como efetores foi avaliada utilizando a ferramenta de aprendizado de máquina **EffectorP v.2.0**.

## 4. Propriedades Físico-Químicas e Localização Subcelular
Para refinar a lista de candidatos, foram analisadas características adicionais associadas à patogenicidade:
*   **Conteúdo de Cisteína:** Identificação de proteínas ricas em cisteína (>2% da sequência de aminoácidos).
*   **Proteínas com Repetições:** Detecção de repetições em tandem utilizando o algoritmo **T-REKs**.
*   **Localização Subcelular:** A predição do destino das proteínas na célula vegetal hospedeira (apoplasto, núcleo, cloroplasto ou mitocôndria) foi realizada utilizando as ferramentas **LOCALIZER** e **ApoplastP**.

## 5. Validação por Expressão e Conservação (Opcional)
A relevância biológica dos LSECs identificados foi verificada cruzando os dados com evidências de expressão gênica (RNA-Seq) obtidas durante a infecção de soja (12, 48 e 120 hpi) e crescimento *in vitro*. Adicionalmente, a conservação desses genes foi avaliada pela presença/ausência em genomas re-sequenciados de isolados adicionais de *C. truncatum*.
