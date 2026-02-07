FROM perl:5.34-slim

LABEL maintainer="taniguti"
LABEL description="TMHMM 2.0d - transmembrane helix prediction"
LABEL license="Academic/commercial license required from DTU Health Tech"

# Baixar o pacote .tar.gz de https://services.healthtech.dtu.dk/services/TMHMM-2.0/
# e colocar neste diretório antes de rodar o build:
#
#   docker build -t tmhmm:2.0d .dockerfiles/tmhmm/
#
# Para rodar:
#   docker run --rm -v $(pwd)/data:/data tmhmm:2.0d /data/input.fasta

ARG TMHMM_TARBALL=tmhmm-2.0d.Linux.tar.gz

COPY ${TMHMM_TARBALL} /tmp/

RUN tar -xzf /tmp/${TMHMM_TARBALL} -C /opt/ \
    && mv /opt/tmhmm-2.0d /opt/tmhmm \
    && rm /tmp/${TMHMM_TARBALL} \
    && chmod +x /opt/tmhmm/bin/* \
    && ln -s /opt/tmhmm/bin/tmhmm /usr/local/bin/tmhmm \
    && ln -s /opt/tmhmm/bin/tmhmmformat.pl /usr/local/bin/tmhmmformat.pl

WORKDIR /tmp

ENTRYPOINT ["/opt/tmhmm/bin/tmhmm"]
