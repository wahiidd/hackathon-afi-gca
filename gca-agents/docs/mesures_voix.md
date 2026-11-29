# Mesures de la reconnaissance vocale (29/11/2026 06:00)

Machine : arm64, Darwin 27.0.0 · service : http://127.0.0.1:8830 (faster-whisper small int8 sur CPU, voix Piper ; `afi-data-platform/voix/voix.toml`).

Phrases du domaine lues par les voix de synthèse Piper, puis transcrites par Whisper (`outils/mesurer_voix.py`). Seuil D-BNF3 : 4 s de la fin de la phrase au texte.

| Langue | Phrases | Temps médian | Temps max | Sous 4 s | Erreurs par mot (WER) | Phrases exactes |
|---|---|---|---|---|---|---|
| fr | 12 | 1.10 s | 1.16 s | 12/12 | 3.8 % | 8/12 |
| en | 12 | 1.01 s | 1.03 s | 12/12 | 2.1 % | 10/12 |
| ar | 12 | 1.17 s | 1.58 s | 12/12 | 2.4 % | 10/12 |
| de | 12 | 1.04 s | 1.45 s | 12/12 | 11.9 % | 10/12 |
| tr | 12 | 1.06 s | 1.09 s | 12/12 | 14.2 % | 6/12 |
| **Total** | 60 | 1.06 s | 1.58 s | 60/60 | 6.9 % | 44/60 |

Limites : voix de synthèse (de vraies voix, des accents et du bruit donneront plus d'erreurs) ; le tunisien est dicté avec la reconnaissance arabe (pas de modèle tunisien local) ; les noms de lieux sont aidés par une liste de vocabulaire donnée à Whisper (`voix.py`, INVITES).

## Détail

| Langue | Attendu | Transcrit | Temps | WER |
|---|---|---|---|---|
| fr | Je cherche un terrain industriel à Sousse. | Je cherche en terrain industriel à Sousse. | 1.15 s | 14 % |
| fr | Je cherche un terrain industriel à Sousse. | Je cherche en terrain industriel à Sousse. | 1.03 s | 14 % |
| fr | Quel est le prix du mètre carré à Monastir ? | Quel est le prix du mètre carré à Monastir ? | 1.09 s | 0 % |
| fr | Quel est le prix du mètre carré à Monastir ? | Quel est le prix du mètre carré à Monastir ? | 1.11 s | 0 % |
| fr | J'ai besoin de trois mille mètres carrés pour une usine de plastique. | J'ai besoin de 3000 mètres carré pour une usine de plastique. | 1.16 s | 8 % |
| fr | J'ai besoin de trois mille mètres carrés pour une usine de plastique. | J'ai besoin de 3000 mètres carré pour une usine de plastique. | 1.15 s | 8 % |
| fr | Quelles zones ont encore des lots libres à Bizerte ? | Quelles zones ont encore des lots libres à Bizerte ? | 1.06 s | 0 % |
| fr | Quelles zones ont encore des lots libres à Bizerte ? | Quelles zones ont encore des lots libres à Bizerte ? | 1.06 s | 0 % |
| fr | Comment acheter un lot à l'Agence Foncière Industrielle ? | Comment acheter un lot à l'agence foncière industrielle ? | 1.12 s | 0 % |
| fr | Comment acheter un lot à l'Agence Foncière Industrielle ? | Comment acheter un lot à l'agence foncière industrielle ? | 1.12 s | 0 % |
| fr | Mets les zones dans un tableau. | Mets les zones dans un tableau. | 0.97 s | 0 % |
| fr | Mets les zones dans un tableau. | Mets les zones dans un tableau. | 0.97 s | 0 % |
| en | I am looking for industrial land in Sfax. | I am looking for industrial land in Sfax. | 1.0 s | 0 % |
| en | I am looking for industrial land in Sfax. | I am looking for industrial land in Sfax. | 1.01 s | 0 % |
| en | What is the price per square meter in Monastir? | What is the price per square metre in Monastir? | 1.03 s | 0 % |
| en | What is the price per square meter in Monastir? | What is the price per square metre in Monastir? | 1.02 s | 0 % |
| en | I need three thousand square meters for a food factory. | I need 3000 square metres for a food factory. | 1.03 s | 0 % |
| en | I need three thousand square meters for a food factory. | I need 3000 square metres for a food factory. | 1.02 s | 0 % |
| en | Which zones still have free plots in Bizerte? | Which zones still have free plots and Bizerte. | 0.98 s | 12 % |
| en | Which zones still have free plots in Bizerte? | Which zones still have free plots and Bizerte. | 0.98 s | 12 % |
| en | How do I buy a plot from the industrial land agency? | How do I buy a plot from the industrial land agency? | 1.01 s | 0 % |
| en | How do I buy a plot from the industrial land agency? | How do I buy a plot from the industrial land agency? | 1.01 s | 0 % |
| en | Put the zones in a table. | Put the zones in a table. | 0.93 s | 0 % |
| en | Put the zones in a table. | Put the zones in a table. | 0.93 s | 0 % |
| ar | أبحث عن أرض صناعية في سوسة. | أبحث عن أرض صناعية في سوسة. | 1.13 s | 0 % |
| ar | أبحث عن أرض صناعية في سوسة. | أبحث عن أرض صناعية في سوسة. | 1.11 s | 0 % |
| ar | كم سعر المتر المربع في المنستير؟ | كم سعر المتر المربع في المنستير؟ | 1.13 s | 0 % |
| ar | كم سعر المتر المربع في المنستير؟ | كم سعر المتر المربع في المنستير؟ | 1.11 s | 0 % |
| ar | أحتاج ثلاثة آلاف متر مربع لمصنع بلاستيك. | أحتاج ثلاثة آلاف متر مربع لمصنع بلستي. | 1.27 s | 14 % |
| ar | أحتاج ثلاثة آلاف متر مربع لمصنع بلاستيك. | أحتاج ثلاثة آلاف متر مربع لمصنع بلستي. | 1.58 s | 14 % |
| ar | ما هي المناطق التي فيها مقاسم شاغرة في بنزرت؟ | ما هي المناطق التي فيها مقاسم شاغرة في بنزرت؟ | 1.23 s | 0 % |
| ar | ما هي المناطق التي فيها مقاسم شاغرة في بنزرت؟ | ما هي المناطق التي فيها مقاسم شاغرة في بنزرت؟ | 1.22 s | 0 % |
| ar | كيف أقتني مقسما من الوكالة العقارية الصناعية؟ | كيف أقتني مقسما من الوكالة العقارية الصناعية؟ | 1.25 s | 0 % |
| ar | كيف أقتني مقسما من الوكالة العقارية الصناعية؟ | كيف أقتني مقسما من الوكالة العقارية الصناعية؟ | 1.24 s | 0 % |
| ar | ضع المناطق في جدول. | ضع المناطق في جدول. | 1.0 s | 0 % |
| ar | ضع المناطق في جدول. | ضع المناطق في جدول. | 1.0 s | 0 % |
| de | Ich suche ein Industriegrundstück in Sousse. | Ich suche ein Industriegrundstück in Sousse. | 1.07 s | 0 % |
| de | Ich suche ein Industriegrundstück in Sousse. | Ich suche ein Industriegrundstück in Sousse. | 1.07 s | 0 % |
| de | Wie viel kostet der Quadratmeter in Monastir? | Wie viel kostet der Quadratmeter in Monastir? | 1.02 s | 0 % |
| de | Wie viel kostet der Quadratmeter in Monastir? | Wie viel kostet der Quadratmeter in Monastir? | 1.04 s | 0 % |
| de | Ich brauche dreitausend Quadratmeter für eine Fabrik. | Ich brauche 3000 Quadratmeter für eine Fabrik. | 1.04 s | 0 % |
| de | Ich brauche dreitausend Quadratmeter für eine Fabrik. | Ich brauche 3000 Quadratmeter für eine Fabrik. | 1.45 s | 0 % |
| de | Welche Zonen haben noch freie Grundstücke in Bizerte? | Welche Zonen haben noch freie Grundstücke in Bizerte? | 1.22 s | 0 % |
| de | Welche Zonen haben noch freie Grundstücke in Bizerte? | Welche Zonen haben noch freie Grundstücke in Bizerte? | 1.16 s | 0 % |
| de | Wie kaufe ich ein Grundstück bei der Agentur? | Wie kaufe ich ein Grundstück bei der Agentur? | 1.04 s | 0 % |
| de | Wie kaufe ich ein Grundstück bei der Agentur? | Wie kaufe ich ein Grundstück bei der Agentur? | 1.03 s | 0 % |
| de | Zeig mir die Zonen in einer Tabelle. | Zeitmedizonen in eine Tabelle. | 0.99 s | 71 % |
| de | Zeig mir die Zonen in einer Tabelle. | Zeitmedizonen in eine Tabelle. | 0.99 s | 71 % |
| tr | Sousse'ta sanayi arsası arıyorum. | Sosyeta Sanayi arsası arıyorum. | 1.07 s | 40 % |
| tr | Sousse'ta sanayi arsası arıyorum. | Sosyeta Sanayi arsası arıyorum. | 1.06 s | 40 % |
| tr | Monastir'de metrekare fiyatı ne kadar? | Monastir'de metrekare fiyatı ne kadar? | 1.08 s | 0 % |
| tr | Monastir'de metrekare fiyatı ne kadar? | Monastir'de metrekare fiyatı ne kadar? | 1.08 s | 0 % |
| tr | Plastik fabrikası için üç bin metrekare lazım. | Plastik fabrikası için 3.000 metrekare lazım. | 1.09 s | 0 % |
| tr | Plastik fabrikası için üç bin metrekare lazım. | Plastik fabrikası için 3.000 metrekare lazım. | 1.07 s | 0 % |
| tr | Bizerte'de hangi bölgelerde boş arsa var? | Bizerte'de hangi bölgelerde boş arsa var? | 1.06 s | 0 % |
| tr | Bizerte'de hangi bölgelerde boş arsa var? | Bizerte'de hangi bölgelerde boş arsa var? | 1.06 s | 0 % |
| tr | Ajanstan nasıl arsa satın alırım? | Aranstan nasıl arsa satın alırım. | 1.01 s | 20 % |
| tr | Ajanstan nasıl arsa satın alırım? | Aranstan nasıl arsa satın alırım. | 1.0 s | 20 % |
| tr | Bölgeleri tablo halinde göster. | Bölgeleri tabla halinde göster. | 0.99 s | 25 % |
| tr | Bölgeleri tablo halinde göster. | Bölgeleri tabla halinde göster. | 0.99 s | 25 % |
