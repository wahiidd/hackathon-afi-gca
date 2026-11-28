"""Les réponses juridiques d'Afif (B34 : A-BF02, A-BF03, A-BF17, A-REC).

- `questions.py` : reconnaître, par des règles fixes (sans LLM), une question juridique, une question sur le
  délai d'évaluation de 15 jours, et la date d'un message ;
- `citations.py` : transformer un passage de `/search?agent=afif` en citation (texte, article, version, lien,
  rang) et dire ce qui lui manque ;
- `reponses.py` : les deux chemins, appelés par `afif/graphe/pipeline.py` après la garde A-BF18 :
  le conflit des 15 jours (outil `deadline`, sans LLM) et la question juridique libre (LLM pour la seule
  formulation, sinon réponse écrite par le code ; refus honnête et contact si la citation est incomplète).
"""
