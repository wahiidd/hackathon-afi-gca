# Afif, the chat agent (gca-agents/afif, Python), next to the ERP on the data pool's network.
# Built from gca-agents/ (the "gca" context in docker-compose.yml) without changing anything there:
# only the dependencies of gca-agents/pyproject.toml, then the code run in place (config/ is found next to commun/).
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1
COPY --from=gca pyproject.toml ./
RUN python -c "import tomllib; print('\n'.join(tomllib.load(open('pyproject.toml', 'rb'))['project']['dependencies']))" > /tmp/req.txt \
 && pip install --no-cache-dir -r /tmp/req.txt && rm /tmp/req.txt
COPY --from=gca commun ./commun
COPY --from=gca afif ./afif
COPY --from=gca config ./config
USER nobody
EXPOSE 8820
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8820/sante', timeout=2)" || exit 1
# Listens on all interfaces inside the container only (no port published on the host): the ERP calls it by name.
CMD ["uvicorn", "afif.api:creer_app", "--factory", "--host", "0.0.0.0", "--port", "8820"]
