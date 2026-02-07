FROM python:3.10-slim

LABEL maintainer="taniguti"
LABEL description="EMBOSS pepstats - protein statistics including amino acid composition"
LABEL version="6.6.0"

# EMBOSS is available in Debian bookworm repositories.
#
#   docker build -t pepstats:6.6.0 .dockerfiles/pepstats/
#
# Para rodar:
#   docker run --rm -v $(pwd)/data:/data pepstats:6.6.0 -sequence /data/proteins.faa -outfile /data/stats.txt

RUN apt-get update \
    && apt-get install -y --no-install-recommends emboss \
    && rm -rf /var/lib/apt/lists/*

ENTRYPOINT ["pepstats"]
