FROM eclipse-temurin:11-jre-jammy

LABEL maintainer="taniguti"
LABEL description="InterProScan 5.77-108.0 - protein function annotation"
LABEL license="Apache-2.0"

# Baixar o pacote .tar.gz de https://interproscan-docs.readthedocs.io/en/latest/HowToDownload.html
# e colocar neste diretório antes de rodar o build:
#
#   docker build -t interproscan:5.77-108.0 .dockerfiles/interproscan/
#
# Para rodar:
#   docker run --rm -v $(pwd)/data:/data interproscan:5.77-108.0 -i /data/input.fasta -f tsv

RUN apt-get update \
    && apt-get install -y --no-install-recommends perl python3 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# ADD auto-extrai o tar.gz sem criar camada extra com o arquivo comprimido
ADD interproscan-5.77-108.0-64-bit.tar.gz /opt/

RUN mv /opt/interproscan-5.77-108.0 /opt/interproscan \
    && chmod +x /opt/interproscan/interproscan.sh

WORKDIR /tmp

ENTRYPOINT ["/opt/interproscan/interproscan.sh"]
