"""Les réponses juridiques d'Afif (B34 : A-BF02, A-BF03, A-BF17).

- `questions.py` : reconnaître, par des règles fixes (sans LLM), une question juridique ;
- `citations.py` : transformer un passage de `/search?agent=afif` en citation (texte, article, version, lien,
  rang) et dire ce qui lui manque ;
- `reponses.py` : la question juridique (LLM pour la seule formulation, sinon réponse écrite par le code ;
  refus honnête et contact si la citation est incomplète). Le chemin est choisi par `afif/graphe/aiguillage.py`
  (Q63) ; le conflit des 15 jours est montré par le calcul des délais (B30), qui donne déjà les deux échéances.
"""
