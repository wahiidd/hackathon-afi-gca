"""Le back-office d'Afifa : ce que l'agent de l'AFI consulte et pilote (cahier [01], fonctions BF12, BF15, BF21).

Architecture (la même pour chaque écran) :
- ici, la **logique**, sans réseau ni HTTP : des fonctions pures qui prennent des données (de la plateforme, des
  journaux) et rendent des modèles pydantic ;
- dans `afifa/communication/admin.py`, les **routes HTTP** (`/afifa/admin/...`), protégées par
  `AFIFA_ADMIN_PASSWORD` (.env) : le front les consomme ; leur contrat est publié par FastAPI (`/docs`, `/openapi.json`) ;
- l'accès à la plateforme passe toujours par `commun.plateforme.ClientPlateforme`.

    sources.py    D-BF15 : état de chaque source, relance
    questions.py  D-BF12 : questions mal comprises, par langue et dialecte (journal anonymisé)
"""
