"""Veille quotidienne d'Afif (B37, A-ANX1) : relevé ONMP/HAICOP et JORT, comparaison au référentiel, validation.

- `releve.py` : le relevé du jour (outils `onmp_watch` et `jort_watch`, état des sources par `/freshness`),
  écrit par le code, sans LLM ;
- `validations.py` : le registre des décisions du juriste (« validé » / « rejeté »), en ajout seul. Une décision
  n'active JAMAIS une règle : la collecte ne vaut pas validation, et la validation ne vaut pas paramétrage ;
- `routes.py` : `GET /afif/veille` et `POST /afif/veille/validations`.
"""
