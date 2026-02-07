FROM perl:5.34-slim

LABEL maintainer="taniguti"
LABEL description="TMHMM 2.0 - transmembrane helix prediction"
LABEL license="Academic/commercial license required from DTU Health Tech"

# Baixar o pacote de https://services.healthtech.dtu.dk/services/TMHMM-2.0/
# e extrair neste diretório antes de rodar o build:
#
#   docker build -t tmhmm:2.0 .dockerfiles/tmhmm/
#
# Para rodar:
#   docker run --rm -v $(pwd)/data:/data tmhmm:2.0 /data/input.fasta

ARG TMHMM_PACKAGE=tmhmm-2.0c

COPY ${TMHMM_PACKAGE}/ /opt/tmhmm/

RUN chmod +x /opt/tmhmm/bin/* \
    && ln -s /opt/tmhmm/bin/tmhmm /usr/local/bin/tmhmm \
    && ln -s /opt/tmhmm/bin/tmhmmformat.pl /usr/local/bin/tmhmmformat.pl

ENTRYPOINT ["tmhmm"]
