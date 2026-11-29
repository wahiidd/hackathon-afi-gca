# Afif sur l'ERP AFIF

Afif est l'assistant interne des marchés de l'AFI (cas d'usage 2). Il vit dans le chat de l'ERP AFIF
(`dev/AFIF/afif-erp/`) et lit l'ERP par le **serveur MCP** de l'ERP. Il ne fait que **lire et proposer** : chaque
proposition s'affiche comme une carte que l'agent applique ou ignore (A-BF18). Décision : Q98 dans
`docs/decisions.md`.

```
chat de l'ERP ─POST /api/chat─▶ ERP (conteneur afif-erp) ─message + jeton 10 min─▶ Afif :8820
                                                                                     │
                       ERP /mcp ◀── outils MCP, avec le jeton (droits de l'utilisateur) ─┤
                       Ollama   ◀── commun/llm/passerelle.py (principal, secours, sans IA) ─┘
```

## Lancer

1. La plateforme de données : `docker compose up -d` dans `afi-data-platform/`.
2. L'ERP : `docker compose up -d --build` dans `dev/AFIF/afif-erp/`, puis ouvrir http://127.0.0.1:3300.
3. Ollama avec les modèles de `config/moteurs.yaml` (`qwen3:14b`, secours `qwen3:4b-instruct`).
4. Afif, depuis `gca-agents/` :

```powershell
python -m afif.api
```

Afif écoute sur `127.0.0.1:8820` (`config/afif.yaml`) et appelle l'ERP sur `http://127.0.0.1:3300/mcp`
(`ERP_MCP_URL` dans `.env` pour changer). Depuis le conteneur, l'ERP le joint par `http://host.docker.internal:8820`
(Docker Desktop sur Windows et Mac ; `AFIF_URL` dans le compose pour changer).

Sans Ollama ou sans modèle, Afif répond quand même : la journée de l'agent est écrite par le code (repli sans IA).
Sans Afif, le chat de l'ERP affiche « Afif est indisponible » et le reste de l'ERP fonctionne.

## Ce qu'il fait

- **« Qu'est-ce que je dois faire aujourd'hui ? »** (fr, ar, en, tunisien) : le code appelle `due_checkpoints`,
  `alerts_to_confirm` et `my_tasks`, puis propose d'envoyer chaque alerte que l'ERP a préparée. Le LLM rédige la
  réponse avec des étiquettes `{F1}` ; le vérificateur contrôle chaque chiffre.
- **Autres questions** : le LLM choisit parmi les outils MCP accordés au rôle (3 tours au plus).
- **Demande de décision** (« attribue le marché à… », « approuve… », « أرسِ الصفقة… ») : refus poli, codé, sans
  appeler ni l'ERP ni le LLM (`decisions_interdites` dans `config/afif.yaml`).
- **Une mise à jour proposée** ne reprend que les chiffres écrits par l'agent : un chiffre ajouté par le modèle
  est retiré (`CRITERES_ERP` dans `commun/llm/garde_arguments.py`).

## Fichiers

```
afif/api.py         POST /afif/chat, GET /sante (port 8820)
afif/pipeline.py    langue → garde A-BF18 → outils MCP → rédaction vérifiée → repli sans IA
afif/erp_mcp.py     client MCP de l'ERP (JSON-RPC sur httpx), résultats en EnveloppeOutil
afif/contrat.py     requête et réponse (reprend AfifResponse d'Angular + propositions)
afif/textes.py      détection de la langue, textes écrits par le code (fr, ar, en, tn)
afif/config.py      lecture de config/afif.yaml
config/afif.yaml    adresse d'écoute, adresse de l'ERP, outils par rôle, demandes de décision refusées
tests/afif/         tests avec un faux ERP (réponses MCP réelles dans tests/fixtures/erp_mcp/) et un faux Ollama
```

Tests : `pytest tests/afif` (aucun ERP, aucun Ollama nécessaire).
