# Dalila 2.0 — prototype (équipe GCA)

Notre propre carte des zones AFI + Dalila en mode « tutoriel de jeu vidéo ».

```bash
uv sync
uv run scripts/importer_afi_sql.py "../../Agentic hackathon/Chatbot Dalila/Dalila use case 1/afi.sql"
uv run uvicorn app:app --reload --app-dir backend
# ouvrir http://localhost:8000
```

- `backend/donnees.py` : seul accès à la base (jamais LOT_PROMOTEUR ni contrats).
- `backend/agent.py` : v0 par règles + score de compatibilité ; renvoie `{message, etapes}` (contrat décrit en tête du fichier).
- `frontend/guide.js` : moteur de visite (voile, halo, bulle qui suit le point, machine à écrire, choix, objets sur la carte).
- `frontend/app.js` : carte, bulle de discussion, visite d'accueil.

Prochaine étape : brancher le LLM dans `agent.comprendre()` / rédaction, sans toucher au front.
