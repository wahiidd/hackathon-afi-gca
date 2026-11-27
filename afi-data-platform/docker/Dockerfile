# pgvector (semantic search) + PostGIS (map geometry) in one Postgres 16
FROM pgvector/pgvector:pg16
RUN echo 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99no-check \
 && echo 'Acquire::Check-Date "false";' >> /etc/apt/apt.conf.d/99no-check \
 && apt-get -o Acquire::Check-Valid-Until=false -o Acquire::Check-Date=false update \
 && apt-get install -y --no-install-recommends postgresql-16-postgis-3 \
 && rm -rf /var/lib/apt/lists/*
