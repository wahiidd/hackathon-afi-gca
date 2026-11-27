---
language: fr (traduction complète de l'original arabe)
document: Pénalités de retard — règle appliquée par l'AFI
source: "Cycle de vie des marchés publics/غرامات التأخير.docx"
---

# Pénalités de retard

**Cas d'application :**

- En cas de retard sur l'ensemble du marché.
- En cas de retard dans la réalisation d'une partie des travaux objet du marché.

**Règle :** le prestataire (entreprise ou bureau d'études) est passible d'une pénalité de retard égale à un taux fixé par le marché, appliqué au montant du marché hors taxe sur la valeur ajoutée (HTVA), par jour de retard (1/600, 1/1000, 1/400, …), sans que le montant des pénalités de retard puisse dépasser **5 %** du montant définitif du marché HTVA.

Ces pénalités et sanctions s'appliquent **sans mise en demeure préalable** ni aucune autre formalité. Leur application n'empêche pas de réclamer des indemnités en réparation des préjudices résultant de ce retard ou du manquement aux autres obligations contractuelles, l'AFI conservant son droit de résilier le marché.

## Formule (pour le moteur de règles)

```
pénalité = min( taux_journalier × montant_marché_HTVA × jours_de_retard ,
                0,05 × montant_définitif_marché_HTVA )
```

- `taux_journalier` : lu dans le marché (ex. 1/1000), aucune valeur par défaut.
- Retard sur une partie des travaux : assiette = montant de la partie concernée si le marché le prévoit (à vérifier dans le CCAP).
- Calcul **indicatif**, soumis à validation humaine (BF14).
