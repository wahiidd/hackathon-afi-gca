#!/usr/bin/env bash
# Lance toute la démo de la carte AFI+ (Mac / Linux) :
#   plateforme 8800 (Docker) · Afifa 8810 (gca-agents) · voix locale 8830 · portail 8840 · site 4202
# Usage, depuis le dossier du site :  bash scripts/demarrer.sh      (Ctrl+C arrête tout)
set -euo pipefail
SITE="$(cd "$(dirname "$0")/.." && pwd)"
AGENTS="${GCA_AGENTS_DIR:-$(dirname "$SITE")/gca-agents}"
pids=()
trap 'kill "${pids[@]}" 2>/dev/null || true' EXIT
up() { curl -s -o /dev/null -m 3 "$1"; }

echo "1/5 Plateforme (8800)"; up http://127.0.0.1:8800/tools || (cd "$SITE" && docker compose up -d db scheduler)

echo "2/5 Afifa (8810)"
if up http://127.0.0.1:8810/sante; then echo "   déjà lancée"
elif [ -x "$AGENTS/.venv/bin/python" ]; then
  [ -f "$AGENTS/var/ontologie/afi.ttl" ] || (cd "$AGENTS" && .venv/bin/python -m afifa.ontologie generer)
  (cd "$AGENTS" && .venv/bin/python -m afifa.api) & pids+=($!)
else echo "   gca-agents absent ($AGENTS) : Afifa gardera ses réponses par défaut"; fi

echo "3/5 Voix (8830)"
if up "http://127.0.0.1:8830/api/voice/status?langue=fr"; then echo "   déjà lancée"
elif [ -x "$SITE/voix/.venv/bin/python" ]; then (cd "$SITE/voix" && .venv/bin/python app.py) & pids+=($!)
else echo "   voix non installée : voir voix/README.md"; fi

echo "4/5 Portail (8840)"
if up http://127.0.0.1:8840/api/portail/sante; then echo "   déjà lancé"
elif [ -f "$SITE/portail/.env" ]; then (cd "$SITE/portail" && .venv/bin/python app.py) & pids+=($!)
else echo "   portail non installé : voir portail/README.md"; fi

echo "5/5 Site (4202)"
[ -d "$SITE/node_modules" ] || (cd "$SITE" && npm ci)
(cd "$SITE" && npm start -- --port 4202) & pids+=($!)
echo "Ouvrez http://localhost:4202  (Ctrl+C pour tout arrêter)"
wait
