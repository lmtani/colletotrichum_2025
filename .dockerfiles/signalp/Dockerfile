FROM python:3.10-slim

LABEL maintainer="taniguti"
LABEL description="SignalP 6.0h - signal peptide prediction"
LABEL license="Academic/commercial license required from DTU Health Tech"

# Baixar o pacote .tar.gz de https://services.healthtech.dtu.dk/service.php?SignalP-6.0
# e colocar neste diretório antes de rodar o build:
#
#   docker build -t signalp:6.0h .dockerfiles/signalp/
#
# Para rodar:
#   docker run --rm -v $(pwd)/data:/data signalp:6.0h \
#     --fastafile /data/input.fasta --output_dir /data/output --organism eukarya --format txt

ARG SIGNALP_PACKAGE=signalp-6-package

COPY ${SIGNALP_PACKAGE}/ /tmp/signalp-6-package/

RUN pip install --no-cache-dir /tmp/signalp-6-package/ \
    && pip install --no-cache-dir "numpy<2" \
    && SIGNALP_DIR=$(python3 -c "import signalp; import os; print(os.path.dirname(signalp.__file__))") \
    && cp -r /tmp/signalp-6-package/models/* "${SIGNALP_DIR}/model_weights/" \
    && rm -rf /tmp/signalp-6-package

ENTRYPOINT ["signalp6"]
