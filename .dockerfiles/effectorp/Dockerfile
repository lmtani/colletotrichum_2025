FROM python:3.10-slim

LABEL maintainer="taniguti"
LABEL description="EffectorP 3.0 - prediction of apoplastic and cytoplasmic effectors in fungi and oomycetes"
LABEL license="GPL-3.0"

# O repositorio sera clonado automaticamente durante o build.
#
#   docker build -t effectorp:3.0 .dockerfiles/effectorp/
#
# Para rodar:
#   docker run --rm -v $(pwd)/data:/data effectorp:3.0 -i /data/secretome.fasta

RUN apt-get update \
    && apt-get install -y --no-install-recommends default-jre-headless unzip git \
    && rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/JanaSperschneider/EffectorP-3.0.git /opt/effectorp \
    && cd /opt/effectorp \
    && unzip weka-3-8-4.zip \
    && chmod +x EffectorP.py

ENV PATH="/opt/effectorp:${PATH}"

ENTRYPOINT ["python", "/opt/effectorp/EffectorP.py"]
