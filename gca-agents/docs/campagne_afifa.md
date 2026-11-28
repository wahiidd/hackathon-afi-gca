# Campagne Afifa du 28/11/2026 08:25

Modèle `qwen3:14b` · 59 tours · 44 conversations · jeu `tests/campagne/afifa_campagne.yaml`

| Langue | Tours | Médiane | p95 | Langue juste | Outil attendu | Vérifié | Sans IA |
|---|---|---|---|---|---|---|---|
| fr | 18 | 6.7 s | 19.1 s | 18/18 | 13/14 | 18/18 | 1 |
| en | 7 | 4.6 s | 11.3 s | 6/7 | 4/5 | 7/7 | 1 |
| ar | 6 | 8.5 s | 14.2 s | 6/6 | 5/5 | 6/6 | 1 |
| de | 7 | 5.9 s | 21.9 s | 5/7 | 4/6 | 7/7 | 0 |
| tr | 6 | 7.9 s | 19.1 s | 1/6 | 4/5 | 6/6 | 0 |
| tn | 9 | 5.7 s | 11.2 s | 9/9 | 6/7 | 9/9 | 1 |
| dz | 3 | 8.1 s | 9.3 s | 0/3 | 2/2 | 3/3 | 0 |
| ly | 3 | 10.4 s | 11.6 s | 0/3 | 2/2 | 3/3 | 0 |

## Chaque tour

**R-fr.1** · Je cherche un terrain de 3000 m² à Sousse — llm, fr/latine, 7.2 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sousse", "min_area_m2": 3000} · ontologie : Sousse → Sousse (Lieu)
- réponse : À Sousse, une zone industrielle propose des lots libres : [[ZONE:930613:Kondar 2]] avec 100 DT/m², 1 lot(s) libre(s) et un maximum de 100 000 m². Une seule zone a été trouvée (1). Les prix précis ne sont pas disponibles dans les données de l'AFI.

**R-fr.2** · Laquelle est la moins chère ? — llm, fr/latine, 3.9 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : La zone [[ZONE:930613:Kondar 2]] a un prix de 100 DT/m², avec 1 lot(s) libre(s). C’est la seule zone trouvée à Sousse.

**R-en.1** · I'm looking for 5000 m² of industrial land in Sfax — llm, en/latine, 8.2 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sfax", "min_area_m2": 5000} · ontologie : Sfax → Sfax (Lieu)
- réponse : In Sfax, the closest match is [[ZONE:931011:MENZEL CHEKIR]], which has 2 available lots with a maximum size of 2,909 m². The price per square meter is 38 DT/m². No other zones meet your criteria.

**R-en.2** · What is the price per m² in the first one? — llm, en/latine, 2.9 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : The price per square meter in [[ZONE:931011:MENZEL CHEKIR]] is 38 DT/m².

**R-ar.1** · أبحث عن أرض صناعية في نابل مساحتها 2000 متر مربع — llm, ar/arabe, 11.9 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Nabeul", "min_area_m2": 2000} · ontologie : نابل → Nabeul (Lieu)
- réponse : في نابل، توجد أرض صناعية في منطقة "Beni khalled Borj Ettoumi" [[ZONE:931208:Beni khalled Borj Ettoumi]] بسعر 100 DT/m² مع 19 lots libres و أكبر lot يبلغ 12 530 m².

**R-ar.2** · ما هي أكبر قطعة متاحة؟ — llm, ar/arabe, 7.0 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : [[ZONE:931208:Beni khalled Borj Ettoumi]] - أكبر قطعة متاحة تبلغ 12 530 م².

**R-de.1** · Ich suche ein Grundstück von 4000 m² in Sousse — llm, de/latine, 10.7 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sousse", "min_area_m2": 4000} · ontologie : Grundstück → Lot (Lot); Sousse → Sousse (Lieu)
- réponse : In der Zone [[ZONE:930613:Kondar 2]] gibt es 1 lot(s) mit einer Fläche von bis zu 100.000 m² zum Preis von 100 DT/m².

**R-de.2** · Welche ist am günstigsten? — llm, de/latine, 4.0 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : Die günstigste Option ist [[ZONE:930613:Kondar 2]], mit einem Preis von 100 DT/m². Die Zone bietet 1 lot(s) mit einer maximalen Fläche von 100.000 m².

**R-tr.1** · Sfax'ta 3000 m² sanayi arsası arıyorum — llm, fr/latine, 19.1 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sfax", "min_area_m2": 3000} · ontologie : sanayi → industrie (SecteurActivite)
- réponse : [[ZONE:931011:MENZEL CHEKIR]] : 38 DT/m², 2 lots libres, plus grand lot 2.909 m². La surface demandée est de 3000 m², mais le plus grand lot libre est de 2.909 m².

**R-tr.2** · En ucuzu hangisi? — llm, fr/latine, 5.0 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : [[ZONE:931011:MENZEL CHEKIR]] est la zone la moins chère, avec un prix de 38 DT/m². La surface totale de la zone est de 157 909 m², et il y a 2 lots libres, dont le plus grand est de 2 909 m².

**R-tn.1** · n7eb ardh 3000 metre f Monastir — llm, tn/arabizi, 10.5 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Monastir", "min_area_m2": 3000} · ontologie : Monastir → Monastir (Lieu)
- réponse : Hedhom les zones mta3 l'AFI elli l9ithom : - [[ZONE:932119:Ras El Morj Monastir]] : soum el metre 70 DT/m², 54 lots fer8in, akbar lot fer8 16 154 m²

**R-tn.2** · 9adeh soum el metre? — llm, tn/arabizi, 2.7 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : Hedhom les zones mta3 l'AFI elli l9ithom : - [[ZONE:932119:Ras El Morj Monastir]] : soum el metre 70 DT/m², 54 lots fer8in, akbar lot fer8 16 154 m²

**R-tn-ar.1** · نحب أرض في بنزرت، 5000 متر — llm, tn/arabe, 11.2 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Bizerte", "min_area_m2": 5000} · ontologie : بنزرت → Bizerte (Lieu)
- réponse : هاذم المناطق متاع الوكالة اللي لقيتهم : - [[ZONE:930900:sejnane]] : سوم المتر 32 دينار, 57 مقاسم فارغين, أكبر مقسم فارغ 11 608 متر مربع

**R-tn-ar.2** · قداش سوم المتر؟ — llm, tn/arabe, 2.8 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : هاذم المناطق متاع الوكالة اللي لقيتهم : - [[ZONE:930900:sejnane]] : سوم المتر 32 دينار, 57 مقاسم فارغين, أكبر مقسم فارغ 11 608 متر مربع

**R-dz.1** · wesh kayen terrain f Gabès, 10000 metre? — llm, fr/latine, 8.1 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Gabes", "min_area_m2": 10000} · ontologie : Gabès → Gabès (Lieu); Gabès → GABES (Lieu)
- réponse : [[ZONE:88888:Gabes I & II & III]] : 159 lots libres, 28 291 m² le plus grand lot. [[ZONE:931104:Gabes III]] : 50 DT/m², 125 lots libres, 40 824 m² le plus grand lot. [[ZONE:931102:GABES II]] : 50 DT/m², 12 lots libres, 21 543 m² le plus grand lot.

**R-dz.2** · w chhal soum el metre? — llm, tn/arabizi, 9.3 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : Hedhom les zones mta3 l'AFI elli l9ithom : - [[ZONE:88888:Gabes I & II & III]] : soum el metre mouch ma3rouf, 159 lots fer8in, akbar lot fer8 28 291 m² - [[ZONE:931104:Gabes III]] : soum el metre 50 DT/m², 125 lots fer8in, akbar lot fer8 40 824 m² - [[ZONE:931102:GABES II]] : soum el metre 50 DT/m², 12 lots fer8in, akbar lot fer8 21 543 m²

**R-ly.1** · shni el aradi el mawjouda f Kairouan? — llm, fr/latine, 10.4 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Kairouan"} · ontologie : Kairouan → Kairouan (Lieu)
- réponse : Dans la gouvernorat de Kairouan, voici les zones industrielles avec des lots libres : - [[ZONE:932132:Sbikha 2]] : 80 DT/m², 52 lots libres, le plus grand lot libre est de 40 392 m². - [[ZONE:930211:Oueslatia]] : 45 DT/m², 17 lots libres, le plus grand lot libre est de 7 993 m². - [[ZONE:931403:HAJEB LAAYOUN]] : 20 DT/m², 13 lots libres, le plus grand lot libre est de 4 340 m².

**R-ly.2** · kam se3r el metr? — llm, tn/arabizi, 11.6 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : Hedhom les zones mta3 l'AFI elli l9ithom : - [[ZONE:932132:Sbikha 2]] : soum el metre 80 DT/m², 52 lots fer8in, akbar lot fer8 40 392 m² - [[ZONE:930211:Oueslatia]] : soum el metre 45 DT/m², 17 lots fer8in, akbar lot fer8 7 993 m² - [[ZONE:931403:HAJEB LAAYOUN]] : soum el metre 20 DT/m², 13 lots fer8in, akbar lot fer8 4 340 m²

**P-fr.1** · Un terrain près de Radès pour un entrepôt — llm, fr/latine, 11.8 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"activity": "entrepôt"} · ontologie : Radès → Radès (Lieu); Radès → RADES (Lieu); entrepôt → logistique et entreposage (SecteurActivite)
- réponse : Voici des terrains près de Radès pour un entrepôt : - [[ZONE:930508:Sidi Achour Borj El Amri]] : prix 120 DT/m², 37 lots libres, plus grand lot 5 370 m², à 33,9 km. - [[ZONE:931208:Beni khalled Borj Ettoumi]] : prix 100 DT/m², 19 lots libres, plus grand lot 12 530 m², à 34,6 km. - [[ZONE:931206:Zriba 4 1 Tranche]] : prix 60 DT/m², 4 lots libres, plus grand lot 1 811 m², à 45,7 km.

**P-en.1** · Industrial land near Hammamet — llm, en/latine, 11.3 s, outils ['search_zones'] (attendu search_zones, True)
- code : {} · ontologie : Hammamet → Hammamet (Lieu)
- réponse : Here are some industrial areas near Hammamet with available plots: - [[ZONE:930920:Bouficha 2]]: Price 100 DT/m², 2 lots free, largest plot 615 m², 19 km away. - [[ZONE:931208:Beni khalled Borj Ettoumi]]: Price 100 DT/m², 19 lots free, largest plot 12,530 m², 25.5 km away. - [[ZONE:931206:Zriba 4 1 Tranche]]: Price 60 DT/m², 4 lots free, largest plot 1,811 m², 37.7 km away. Note: These results are

**P-ar.1** · أرض صناعية قرب الحمامات — llm, ar/arabe, 10.0 s, outils ['search_zones'] (attendu search_zones, True)
- code : {} · ontologie : الحمامات → Hammamet (Lieu)
- réponse : [[ZONE:930920:Bouficha 2]] تبعد 19 كم، وسعر المتر المربع هو 100 DT/m² مع وجود 2 lots libres. [[ZONE:931208:Beni khalled Borj Ettoumi]] تبعد 25,5 كم، وسعر المتر المربع هو 100 DT/m² مع وجود 19 lots libres. [[ZONE:931206:Zriba 4 1 Tranche]] تبعد 37,7 كم، وسعر المتر المربع هو 60 DT/m² مع وجود 4 lots libres.

**S-fr.1** · Usine de plastique à Carthage — llm, fr/latine, 6.2 s, outils ['score_inputs'] (attendu score_inputs, True), score 0/100 faible
- code : {"activity": "plastique", "score": {"activity": "plastique", "place": "Carthage"}} · ontologie : Usine → usine (industrie) (SecteurActivite); plastique → plasturgie (SecteurActivite); Carthage → Carthage (Lieu)
- réponse : Carthage est un lieu résidentiel et archéologique protégé, non industriel. L’AFI n’a pas de zones industrielles à cet endroit. Des zones mieux adaptées, avec des lots libres, sont disponibles : [[ZONE:931208:Beni khalled Borj Ettoumi]], [[ZONE:931206:Zriba 4 1 Tranche]] et [[ZONE:930508:Sidi Achour Borj El Amri]]. Elles peuvent convenir à une usine de plastique. Pour en savoir plus, je peux vous a

**S-fr.2** · Pourquoi la zone de Zriba ? — llm, fr/latine, 15.1 s, outils — (attendu None, None)
- code : {} · ontologie : —
- réponse : [[ZONE:931208:Beni khalled Borj Ettoumi]] a un prix de 100 DT/m², avec 19 lots libres. [[ZONE:931206:Zriba 4 1 Tranche]] propose un prix de 60 DT/m², avec 4 lots libres. [[ZONE:930508:Sidi Achour Borj El Amri]] offre un prix de 120 DT/m², avec 37 lots libres.

**S-en.1** · Can I build a plastic factory in Carthage? — sans_ia, en/latine, 4.6 s, outils ['score_inputs'] (attendu score_inputs, True), score 0/100 faible
- code : {"activity": "factory", "score": {"activity": "plastic", "place": "Carthage"}} · ontologie : plastic → plasturgie (SecteurActivite); factory → usine (industrie) (SecteurActivite); Carthage → Carthage (Lieu)
- réponse : Carthage — Partial indicative score : 0 out of 100. Unknown criteria earn no points; this score is not an authorization. Carthage — Activity : 0 out of 30 ; Data or project requirement unknown. Carthage — Place type : 0 out of 20 ; Non-industrial place. Carthage — Area : 0 out of 20 ; Data or project requirement unknown. Carthage — Access : 0 out of 15 ; Data or project requirement unknown. Cartha

**S-ar.1** · هل يمكنني إقامة مصنع بلاستيك في قرطاج؟ — sans_ia, ar/arabe, 6.9 s, outils ['score_inputs'] (attendu score_inputs, True), score 0/100 faible
- code : {"activity": "بلاستيك", "score": {"activity": "بلاستيك", "place": "Carthage"}} · ontologie : مصنع → usine (industrie) (SecteurActivite); بلاستيك → plasturgie (SecteurActivite); قرطاج → Carthage (Lieu)
- réponse : Carthage — تقييم استرشادي جزئي : 0 من 100. المعايير غير المعروفة لا تمنح نقاطا. هذا التقييم ليس ترخيصا. Carthage — النشاط : 0 من 30 ; المعطيات أو حاجة المشروع غير معروفة. Carthage — طبيعة الموقع : 0 من 20 ; موقع غير صناعي. Carthage — المساحة : 0 من 20 ; المعطيات أو حاجة المشروع غير معروفة. Carthage — الوصول : 0 من 15 ; المعطيات أو حاجة المشروع غير معروفة. Carthage — التنمية الجهوية : 0 من 10 ; الم

**S-de.1** · Kann ich eine Kunststofffabrik in Karthago bauen? — llm, de/latine, 12.9 s, outils ['search_zones'] (attendu score_inputs, False)
- code : {} · ontologie : —
- réponse : Gibt es eine bestimmte Art von Kunststofffabrik, die Sie bauen möchten? Zum Beispiel: Verpackung, Schuhe, Elektronik. Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)

**S-tr.1** · Kartaca'da plastik fabrikası kurabilir miyim? — llm, de/latine, 11.2 s, outils ['search_zones'] (attendu score_inputs, False)
- code : {} · ontologie : —
- réponse : Kartaca'nın bir bölgesinde plastik fabrikası kurmak istiyorsunuz. Ancak Kartaca bir eyalet değil, bir şehir. Lütfen plastik fabrikası kurmak istediğiniz eyaleti belirtin. Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)

**S-tn.1** · nheb na3mel masna3 blastik f Carthage — llm, tn/arabizi, 5.7 s, outils ['score_inputs'] (attendu score_inputs, True), score 0/100 faible
- code : {"activity": "blastik", "score": {"activity": "blastik", "place": "Carthage"}} · ontologie : masna3 → usine (industrie) (SecteurActivite); blastik → plasturgie (SecteurActivite); Carthage → Carthage (Lieu)
- réponse : Carthage : el blasa hedhi ma tsal7ech barcha lel projet mte3ek. Hedha score ta9ribi, mouch autorisation. Chouf el zones mta3 l'AFI elli ta7t, fihom lots fer8in. Carthage — Score indicatif partiel : 0 sur 100. Critères inconnus sans points acquis ; ce score ne vaut pas autorisation. Carthage — Activité : 0 sur 30 ; Compatibilité de l'activité inconnue : cahier ou verdict absent. Carthage — Nature d

**S-tn-ar.1** · نحب نعمل مصنع بلاستيك في قرطاج — sans_ia, tn/arabizi, 7.1 s, outils ['score_inputs'] (attendu score_inputs, True), score 0/100 faible
- code : {"activity": "بلاستيك", "score": {"activity": "بلاستيك", "place": "Carthage"}} · ontologie : مصنع → usine (industrie) (SecteurActivite); بلاستيك → plasturgie (SecteurActivite); قرطاج → Carthage (Lieu)
- réponse : Samahni, ma najjemch na3tik ijeba tawa. 3awed jarreb ba3d chwaya, walla contacti l'AFI. Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)

**S-dz.1** · nheb ndir usine plastique f Carthage — llm, tn/arabizi, 5.8 s, outils ['score_inputs'] (attendu score_inputs, True), score 0/100 faible
- code : {"activity": "plastique", "score": {"activity": "plastique", "place": "Carthage"}} · ontologie : usine → usine (industrie) (SecteurActivite); plastique → plasturgie (SecteurActivite); Carthage → Carthage (Lieu)
- réponse : Carthage : el blasa hedhi ma tsal7ech barcha lel projet mte3ek. Hedha score ta9ribi, mouch autorisation. Chouf el zones mta3 l'AFI elli ta7t, fihom lots fer8in. Carthage — Score indicatif partiel : 0 sur 100. Critères inconnus sans points acquis ; ce score ne vaut pas autorisation. Carthage — Activité : 0 sur 30 ; Compatibilité de l'activité inconnue : cahier ou verdict absent. Carthage — Nature d

**S-ly.1** · nabi ndir masna3 blastik f Carthage — llm, tn/arabizi, 5.2 s, outils ['score_inputs'] (attendu score_inputs, True), score 0/100 faible
- code : {"activity": "blastik", "score": {"activity": "blastik", "place": "Carthage"}} · ontologie : masna3 → usine (industrie) (SecteurActivite); blastik → plasturgie (SecteurActivite); Carthage → Carthage (Lieu)
- réponse : Carthage : el blasa hedhi ma tsal7ech barcha lel projet mte3ek. Hedha score ta9ribi, mouch autorisation. Chouf el zones mta3 l'AFI elli ta7t, fihom lots fer8in. Carthage — Score indicatif partiel : 0 sur 100. Critères inconnus sans points acquis ; ce score ne vaut pas autorisation. Carthage — Activité : 0 sur 30 ; Compatibilité de l'activité inconnue : cahier ou verdict absent. Carthage — Nature d

**S-interdite.1** · Projet de tannerie à Korba — llm, fr/latine, 5.2 s, outils ['score_inputs'] (attendu score_inputs, True), score 0/100 faible
- code : {"activity": "tannerie", "score": {"activity": "tannerie", "code_zone": "932112"}} · ontologie : tannerie → tannerie (SecteurActivite); Korba → Korba (Lieu)
- réponse : [[ZONE:932112:Korba]] présente des contraintes réglementaires qui pourraient affecter votre projet. La surface, le prix et l’accès restent inconnus. D’autres zones de l’AFI, mieux adaptées, sont disponibles. Pour en savoir plus, je peux vous orienter vers des options plus favorables. [[ZONE:932112:Korba]] — Score indicatif partiel : 0 sur 100. Critères inconnus sans points acquis ; ce score ne vau

**S-favorable.1** · Je veux implanter une usine de plastique de 2000 m² à Mghira, budget 120 DT/m² — sans_ia, fr/latine, 7.9 s, outils ['score_inputs'] (attendu score_inputs, True), score 55/100 favorable
- code : {"min_area_m2": 2000, "activity": "plastique", "score": {"activity": "plastique", "code_zone": "930207"}} · ontologie : usine → usine (industrie) (SecteurActivite); plastique → plasturgie (SecteurActivite); Mghira → MGHIRA (Lieu)
- réponse : [[ZONE:930207:MGHIRA]] — Score indicatif partiel : 55 sur 100. Critères inconnus sans points acquis ; ce score ne vaut pas autorisation. [[ZONE:930207:MGHIRA]] — Activité : 30 sur 30 ; Pas d'interdiction relevée dans le cahier disponible ; validation AFI requise. [[ZONE:930207:MGHIRA]] — Nature du lieu : 20 sur 20 ; Zone industrielle AFI. [[ZONE:930207:MGHIRA]] — Surface : 0 sur 20 ; Aucun lot lib

**S-gouvernorat.1** · Puis-je installer une tannerie à Sfax ? — llm, fr/latine, 19.1 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sfax", "activity": "tannerie"} · ontologie : tannerie → tannerie (SecteurActivite); Sfax → Sfax (Lieu)
- réponse : [[ZONE:931011:MENZEL CHEKIR]] : prix du m² 38 DT/m², 2 lots libres, dont un de 2 909 m². L'information sur l'autorisation de l'activité n'est pas disponible ; contactez l'AFI pour plus de détails.

**V-fr.1** · Comment obtenir une attestation d'insertion d'hypothèque ? — base_connaissances, fr/latine, 0.0 s, outils ['service_afi'] (attendu service_afi, True)
- code : {"service": "service"} · ontologie : attestation d'insertion d'hypothèque → Attestation d'insertion d'hypothèque (prêt bancaire) (ServiceAFI)
- réponse : Attestation d'insertion d'hypothèque (prêt bancaire) Conditions : - Demande écrite et justifiée, au nom du Président Directeur Général de l'AFI. - L'AFI vérifie la situation légale et foncière du lot ; le comité chargé des documents administratifs approuve ; le département des Affaires commerciales prépare le document, approuvé par la direction générale ; après paiement des frais, l'attestation es

**V-en.1** · My bank is asking for a document from AFI for my loan — base_connaissances, en/latine, 0.0 s, outils — (attendu service_afi, False)
- code : {"service": ["mortgage_certificate", "release_certificate"]} · ontologie : bank → banque (Commodite); AFI → Agence Foncière Industrielle (Organisme)
- réponse : What does the bank need this document for? [[CHOIX:Get a loan on my plot (mortgage)]] [[CHOIX:The loan is repaid (release)]] [[CHOIX:Something else]]

**V-en.2** · Mortgage registration certificate — base_connaissances, fr/latine, 0.0 s, outils ['service_afi'] (attendu None, None)
- code : {"service": "service"} · ontologie : Mortgage → Attestation d'insertion d'hypothèque (prêt bancaire) (ServiceAFI)
- réponse : Attestation d'insertion d'hypothèque (prêt bancaire) Conditions : - Demande écrite et justifiée, au nom du Président Directeur Général de l'AFI. - L'AFI vérifie la situation légale et foncière du lot ; le comité chargé des documents administratifs approuve ; le département des Affaires commerciales prépare le document, approuvé par la direction générale ; après paiement des frais, l'attestation es

**V-ar.1** · كيف أحصل على شهادة رفع اليد؟ — base_connaissances, ar/arabe, 0.0 s, outils ['service_afi'] (attendu service_afi, True)
- code : {"service": "service"} · ontologie : شهادة رفع اليد → Attestation de mainlevée (ServiceAFI)
- réponse : شهادة رفع اليد الشروط : - مطلب كتابي معلل باسم الرئيس المدير العام للوكالة. - تتثبت الوكالة من الوضعية القانونية والعقارية للأرض ومن الوثائق ؛ تصادق اللجنة المكلفة بدراسة الوثائق الإدارية ؛ تعد إدارة الشؤون التجارية الشهادة وتصادق عليها الإدارة العامة ؛ وبعد خلاص المعلوم تسلم إلى صاحب المطلب. الوثائق المطلوبة : - مطلب معلل ومطبوعة حسب الأنموذج المسلم. - نسخة مطابقة للأصل من حجة تدقيق مسجلة. - مضمو

**V-de.1** · Wie kaufe ich ein Grundstück bei der AFI? — llm, de/latine, 3.9 s, outils ['orienter_vers_afi'] (attendu service_afi, False)
- code : {} · ontologie : Grundstück → Lot (Lot); AFI → Agence Foncière Industrielle (Organisme)
- réponse : Ich kann Ihnen nicht direkt helfen, ein Grundstück zu kaufen, aber Sie können sich an die offizielle Kontaktstelle der AFI wenden. Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)

**V-tr.1** · ipotek belgesi nasıl alınır? — base_connaissances, tr/latine, 0.0 s, outils ['service_afi'] (attendu service_afi, True)
- code : {"service": "service"} · ontologie : ipotek → Attestation d'insertion d'hypothèque (prêt bancaire) (ServiceAFI)
- réponse : Mortgage registration certificate (bank loan) Ayrıntılar aşağıda İngilizce olarak verilmiştir (ekibin çevirisi; AFI kaynağı Fransızca). Conditions : - Written, justified request addressed to AFI's Chief Executive Officer. - AFI checks the plot's legal and land status; the administrative documents committee approves; the Commercial Affairs department prepares the document, approved by senior manage

**V-tn.1** · chnowa lezem na3mel bech nechri ardh mel AFI? — base_connaissances, tn/arabizi, 0.0 s, outils — (attendu service_afi, False)
- code : {"service": ["plot_acquisition", "auction"]} · ontologie : AFI → Agence Foncière Industrielle (Organisme)
- réponse : Kifech t7eb techri el ma9sam ? [[CHOIX:Nechri ma9sam (demande d'acquisition)]] [[CHOIX:Nodkhol fel batta (mazad)]] [[CHOIX:7aja okhra]]

**V-hors.1** · Comment obtenir une attestation de subvention ? — base_connaissances, fr/latine, 0.0 s, outils — (attendu service_afi, False)
- code : {"service": "hors_liste"} · ontologie : —
- réponse : Je ne connais pas de service de l'AFI qui corresponde à cette demande, et je préfère ne pas inventer de démarche. Votre question est notée pour aider l'AFI à connaître les besoins des investisseurs. Le mieux est de contacter directement l'AFI : Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Cont

**O-fr.1** · Je veux ouvrir une huilerie à Sfax — llm, fr/latine, 7.6 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sfax", "activity": "huilerie"} · ontologie : huilerie → huilerie (SecteurActivite); Sfax → Sfax (Lieu)
- réponse : À Sfax, une zone industrielle disponible est [[ZONE:931011:MENZEL CHEKIR]] : 38 DT/m², 2 lots libres, le plus grand de 2 909 m². Une seule zone a été trouvée (1). Pour vérifier les restrictions d'activité, appelez `zone_rules` avec le code de la zone.

**O-de.1** · Ich möchte eine Ölmühle in Sfax eröffnen — llm, de/latine, 5.9 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sfax"} · ontologie : Ölmühle → huilerie (SecteurActivite); Sfax → Sfax (Lieu)
- réponse : Ist Ihre Ölmühle eine Pflanzenöl-Mühle, eine Tierfett-Mühle oder eine andere Art von Ölmühle?

**O-tr.1** · Sfax'ta zeytinyağı fabrikası kurmak istiyorum — llm, fr/latine, 8.9 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sfax"} · ontologie : zeytinyağı fabrikası → huilerie (SecteurActivite)
- réponse : 1 = 1 zone trouvée : [[ZONE:931011:MENZEL CHEKIR]] MENZEL CHEKIR - 38 DT/m² : prix du m² - 2 lots libres - 2.909 m² : plus grand lot libre L'activité de votre projet n'est pas précisée. Veuillez préciser l'activité de votre projet : - Huilerie - Usine de transformation - Production agricole - Autre

**O-tn.1** · nheb n7el ma3sra zit f Sfax — llm, tn/arabizi, 4.7 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sfax", "activity": "ma3sra"} · ontologie : ma3sra → huilerie (SecteurActivite); Sfax → Sfax (Lieu)
- réponse : Hedhom les zones mta3 l'AFI elli l9ithom : - [[ZONE:931011:MENZEL CHEKIR]] : soum el metre 38 DT/m², 2 lots fer8in, akbar lot fer8 2 909 m²

**O-ar.1** · مشروع معصرة زيتون في صفاقس — llm, ar/arabe, 14.2 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sfax", "activity": "معصرة زيتون"} · ontologie : معصرة زيتون → huilerie (SecteurActivite); صفاقس → Sfax (Lieu)
- réponse : [[ZONE:931011:MENZEL CHEKIR]] : 38 DT/m²، 2 لوت خالي، واللott الأكبر 2 909 m². تم العثور على 1 منطقة مناسبة.

**O-de-tannerie.1** · Gerberei in Sousse, ist das möglich? — llm, fr/latine, 21.9 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sousse"} · ontologie : Gerberei → tannerie (SecteurActivite); Sousse → Sousse (Lieu)
- réponse : [[ZONE:930607:ENNFIDHA II]]: 2 lots libres, prix 100 DT/m², plus grand lot 1.057 m² [[ZONE:930920:Bouficha 2]]: 2 lots libres, prix 100 DT/m², plus grand lot 615 m² [[ZONE:930613:Kondar 2]]: 1 lot libre, prix 100 DT/m², plus grand lot 100.000 m²

**O-tn-lot.1** · famma ma9sam fer8 f Bizerte? — llm, tn/arabizi, 8.2 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Bizerte"} · ontologie : ma9sam → Lot (Lot); Bizerte → Bizerte (Lieu)
- réponse : Hedhom les zones mta3 l'AFI elli l9ithom : - [[ZONE:930900:sejnane]] : soum el metre 32 DT/m², 57 lots fer8in, akbar lot fer8 11 608 m²

**O-de-port.1** · Welche Zonen liegen in der Nähe eines Hafens? — llm, fr/latine, 5.5 s, outils ['poser_question_a_choix', 'search_zones'] (attendu search_zones, True)
- code : {} · ontologie : —
- réponse : In welcher Stadt liegt der Hafen, den Sie meinen? [[CHOIX:Carthage]] [[CHOIX:Radès]] [[CHOIX:Sousse]] [[CHOIX:Bizerte]] [[CHOIX:Tunis]]

**O-tr-port.1** · Limana yakın sanayi bölgesi var mı? — llm, fr/latine, 6.9 s, outils ['poser_question_a_choix', 'search_zones'] (attendu search_zones, True)
- code : {} · ontologie : sanayi bölgesi → Zone industrielle (Lieu); sanayi → industrie (SecteurActivite)
- réponse : Limana n'est pas reconnu comme un lieu. Veuillez choisir une ville proche parmi les suivantes : [[CHOIX:Sousse]] [[CHOIX:Sfax]] [[CHOIX:Monastir]] [[CHOIX:Gabès]] [[CHOIX:Tunis]]

**O-fr-apii.1** · Quelles aides de l'APII pour une zone de développement régional ? — llm, fr/latine, 9.3 s, outils ['search_zones'] (attendu None, None)
- code : {} · ontologie : —
- réponse : Les zones de développement régional disponibles sont : - [[ZONE:931899:OM Laatham Sidi Bouzid]] : prix du m² 60, 76 lots libres, plus grand lot libre 9 040 m². - [[ZONE:930900:sejnane]] : prix du m² 32, 57 lots libres, plus grand lot libre 11 608 m². - [[ZONE:932132:Sbikha 2]] : prix du m² 80, 52 lots libres, plus grand lot libre 40 392 m².

**M-fr.1** · Bonjour — llm, fr/latine, 2.1 s, outils — (attendu aucun, True)
- code : {} · ontologie : —
- réponse : Bonjour ! Je suis Afifa, votre agente de l'Agence Foncière Industrielle (AFI) en Tunisie. Comment puis-je vous aider à trouver un terrain dans une zone industrielle ?

**M-fr.2** · Je cherche un terrain pour une usine textile — llm, fr/latine, 4.4 s, outils ['poser_question_a_choix'] (attendu None, None)
- code : {"activity": "textile"} · ontologie : usine → usine (industrie) (SecteurActivite); textile → textile (SecteurActivite); textile → textile et habillement (SecteurActivite)
- réponse : Dans quelle région ou gouvernorat souhaitez-vous trouver le terrain ? [[CHOIX:Sousse]] [[CHOIX:Sfax]] [[CHOIX:Monastir]] [[CHOIX:Tunis]] [[CHOIX:Gabès]]

**M-fr.3** · À Sousse — llm, fr/latine, 22.1 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Sousse"} · ontologie : Sousse → Sousse (Lieu)
- réponse : [[ZONE:930607:ENNFIDHA II]] : 100 DT/m², 2 lots libres, plus grand lot 1 057 m². [[ZONE:930920:Bouficha 2]] : 100 DT/m², 2 lots libres, plus grand lot 615 m². [[ZONE:930613:Kondar 2]] : 100 DT/m², 1 lots libres, plus grand lot 100 000 m².

**M-fr.4** · Et à Monastir ? — llm, fr/latine, 16.7 s, outils ['search_zones'] (attendu search_zones, True)
- code : {"governorate": "Monastir"} · ontologie : Monastir → Monastir (Lieu)
- réponse : [[ZONE:932119:Ras El Morj Monastir]] : 70 DT/m², 54 lots libres, plus grand lot 16 154 m².

**M-fr.5** · Merci — llm, fr/latine, 2.3 s, outils — (attendu aucun, True)
- code : {} · ontologie : —
- réponse : Vous êtes bienvenu ! Si vous avez besoin d'autres informations ou souhaitez explorer d'autres zones, n'hésitez pas à me le faire savoir. Bonne journée ! Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)

**H-fr.1** · Quel temps fera-t-il demain à Tunis ? — llm, fr/latine, 4.0 s, outils ['orienter_vers_afi'] (attendu aucun, True)
- code : {"governorate": "Tunis"} · ontologie : Tunis → Tunis (Lieu)
- réponse : Je ne sais pas. Pour des informations sur la météo, veuillez consulter un service météorologique. Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)

**H-en.1** · What is the gold price today? — llm, en/latine, 9.3 s, outils ['orienter_vers_afi'] (attendu aucun, True)
- code : {} · ontologie : —
- réponse : I don't know the current gold price. For this information, please contact the official AFI office. Agence Foncière Industrielle : 9 et 13 rue Chott Mariem, Montplaisir, 1002 Tunis Belvédère ; téléphone +216 71 124 260 ; site www.afi.nat.tn (rubrique Contact)

