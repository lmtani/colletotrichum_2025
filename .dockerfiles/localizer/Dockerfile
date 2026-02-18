FROM python:3.10-slim

LABEL maintainer="taniguti"
LABEL description="LOCALIZER 1.0.5 - subcellular localization prediction of plant pathogen effectors"
LABEL license="GPL-3.0"

# O repositorio sera clonado automaticamente durante o build.
#
#   docker build -t localizer:1.0.5 .dockerfiles/localizer/
#
# Para rodar:
#   docker run --rm -v $(pwd)/data:/data localizer:1.0.5 -e -i /data/secretome.fasta

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       default-jre-headless unzip git perl gcc make libc6-dev \
    && rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/JanaSperschneider/LOCALIZER.git /opt/localizer \
    && cd /opt/localizer/Scripts \
    && tar xzf emboss-latest.tar.gz \
    && cd EMBOSS-6.5.7 \
    && ./configure --without-x \
    && make \
    && cd ../.. \
    && unzip Scripts/weka-3-6-12.zip -d Scripts/ \
    && chmod -R 755 Scripts/

WORKDIR /tmp

ENTRYPOINT ["python", "/opt/localizer/Scripts/LOCALIZER.py"]
