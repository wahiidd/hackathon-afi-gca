# Interface de démonstration d’Afifa

Widget autonome sans framework : dialogue translucide, choix et balises carte, arabe RTL et commandes vocales du navigateur. La carte et les réponses sont des données de démonstration, pas des informations AFI.

## Lancer

Depuis `gca-agents/` :

```powershell
python afifa/front/serve_demo.py
```

Ouvrir `http://127.0.0.1:8000`. Le serveur ne s’écoute que sur la machine locale. Le navigateur doit être compatible avec les modules JavaScript ES et, pour le micro, une version de Web Speech qui prend explicitement en charge la reconnaissance locale (`processLocally`). Le consentement est demandé avant de commencer l’écoute. La synthèse vocale n’utilise que les voix signalées comme locales; l’audio n’est pas enregistré par ce widget.

## Brancher les services réels

- Sans configuration, `chat-service.mjs` renvoie une fausse réponse dans le même contrat que `/chat` : `message`, `mapActions` et `choices`.
- Définir `window.AFIFA_CHAT_ENDPOINT = "http://127.0.0.1:8810/chat"` avant `app.mjs` pour envoyer `POST /chat` avec `{ message, history, lang }`. Seuls les endpoints localhost sont autorisés. La réponse doit respecter le même contrat.
- Si le widget est chargé dans la page de la carte AFI, l’adaptateur détecte `window.openZoneFromChat(zoneId)` et `window.openLotFromChat(lotId)`. Ces hooks ouvrent la fiche réelle de la zone ou du lot. `window.MapActionsService` reste prioritaire s’il est fourni par l’application hôte; pour ancrer les notes et suivre la caméra, il peut aussi fournir `onCameraMove(callback)` et `getScreenPoint(action)`.
- **Cette branche ne contient pas le code Laravel de la carte.** La page autonome lancée sur `127.0.0.1:8000` ne peut pas appeler les fonctions JavaScript d’un autre site/origine : elle conserve donc sa carte fictive. L’adaptateur ne déploie ni n’intègre le widget à `carte.afi.nat.tn`; cela nécessite une modification séparée de la page hôte. Il ne branche pas non plus le chatbot existant du site (`/chatbot`), dont le contrat diffère de `/chat`.

Balises reconnues dans `message` : `[[ZONE:id:nom]]`, `[[LOT:id:nom]]` et `[[CHOIX:libellé]]`. Le texte est rendu comme texte, sans interprétation HTML.

Tests depuis `gca-agents/` :

```powershell
node --test tests/afifa/front/*.test.mjs
```
