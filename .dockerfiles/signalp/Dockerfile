FROM python:3.10-slim

LABEL maintainer="taniguti"
LABEL description="SignalP 6.0i (fast) - signal peptide prediction"
LABEL license="Academic/commercial license required from DTU Health Tech"

# Baixar o pacote .tar.gz de https://services.healthtech.dtu.dk/service.php?SignalP-6.0
# e colocar neste diretório antes de rodar o build:
#
#   docker build -t signalp:6.0i .dockerfiles/signalp/
#
# Para rodar:
#   docker run --rm -v $(pwd)/data:/data signalp:6.0i \
#     --fastafile /data/input.fasta --output_dir /data/output --organism eukarya --format txt

ARG SIGNALP_TARBALL=signalp-6.0i.fast.tar.gz

COPY ${SIGNALP_TARBALL} /tmp/

RUN tar -xzf /tmp/${SIGNALP_TARBALL} -C /tmp/ \
    && pip install --no-cache-dir /tmp/signalp6_fast/signalp-6-package/ \
    && pip install --no-cache-dir "numpy<2" \
    && SIGNALP_DIR=$(python3 -c "import signalp; import os; print(os.path.dirname(signalp.__file__))") \
    && cp -r /tmp/signalp6_fast/signalp-6-package/models/* "${SIGNALP_DIR}/model_weights/" \
    && rm -rf /tmp/signalp6_fast /tmp/${SIGNALP_TARBALL}

ENTRYPOINT ["signalp6"]
