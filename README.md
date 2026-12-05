# 🛒 EpicerIA — MVP

**EpicerIA aide une personne à acheter sa liste d'épicerie au plus bas prix, dans les épiceries près de chez elle.**

Projet universitaire — HEC Montréal, cours TECH 60711 (automne 2026).

| | |
|---|---|
| Équipe | Audrey Jacob, Mariah Mawlawi, Gustavo Monsalvo, Emilie Fatyma Zegrour |
| Professeur | Hamza Ali |
| Présentation | 3 décembre 2026 |

*Le projet s'appelait d'abord EasyGrocery (renommé EpicerIA le 22 octobre 2026). Le dépôt GitHub et le fichier `easygrocery.py` gardent ce nom, car le site en ligne les utilise.*

> ⚠️ **Avertissement — EpicerIA est un projet étudiant.** Les prix proviennent d'**épiceries.ca** et des **circulaires de la semaine** (Economilk) et sont **indicatifs seulement**. épiceries.ca n'a relevé aucun nouveau prix depuis le 29 octobre 2026 (constaté jusqu'au 3 décembre 2026) : le site indique l'âge des prix, et seules les circulaires sont de la semaine. Les prix peuvent contenir des erreurs. **La disponibilité en magasin peut changer ou ne pas être exacte.** Cette application utilise l'IA, et **l'IA peut faire des erreurs**. Vérifiez toujours les prix en magasin. EpicerIA n'est affilié à aucune épicerie.

---

## 1. Ce que fait l'application

**3 entrées, plus un choix :**

| Entrée | Exemple |
|---|---|
| Code postal : les 3 premiers caractères suffisent (la zone) | `H2X` (le code complet `H2X 1Y4` est aussi accepté) |
| Liste d'épicerie (français, anglais ou texte libre) | `épinards, tomates` |
| Rayon en km | `5` |
| Type de trajet (choix ajouté le 27 octobre 2026) | *Trajet multiple* (par défaut, jusqu'à 3 magasins) ou *Trajet unique* (1 magasin) |

**Écran 1 (maquette de l'équipe, 23 novembre 2026).** En haut, « Comment ça marche » en 3 étapes numérotées, puis le formulaire. Sous le bouton, l'avis de confidentialité et le lien « Politique de confidentialité », qui ouvre une fenêtre (texte dans `politique_confidentialite.md`).

**Sortie en trajet multiple : les 3 options d'achat.** L'utilisateur choisit A, B ou C :

| Option | Nom | Signification |
|---|---|---|
| **A** | Un seul magasin | Le magasin qui a **toute la liste** au plus bas total |
| **B** | Le moins cher | Chaque produit là où il est le moins cher (jusqu'à `MAX_STORES` = 3 magasins) |
| **C** | Équilibré | Le meilleur total avec **au plus 2 magasins** |

L'option **recommandée** (🏆) ajoute un magasin seulement s'il fait économiser au moins 5 $ de plus, à quantité égale et à la caisse (voir la section 4, « Magasin de plus »). Une option non recommandée dit ce qu'elle économise vraiment de plus (« 🚶 Pas recommandé : 1 magasin de plus que l'option A pour seulement 0,51 $ d'économie (il en faut au moins 5,00 $) »).

**Économie estimée (24 novembre 2026).** Chaque carte affiche « Économie estimée : 3,64 $ » : ce que l'option fait payer de moins (montant à payer) que l'épicerie la plus chère près de vous parmi celles qui ont **toute la liste**. La plus chère est celle qui coûte le plus à quantité égale (le petit montant des cartes) : c'est la dernière épicerie complète de « Vos magasins ». La carte dit avec quelle épicerie elle compare, par exemple « par rapport à Provigo (≈ 19,80 $ à payer) ». Une note sous les cartes l'explique.

L'économie n'est affichée que si l'option coûte aussi moins à quantité égale ; sinon, un plus gros emballage pourrait passer pour une économie. Deux cas particuliers :
- Si une seule épicerie a toute la liste, on compare avec elle (« la seule épicerie près de vous qui a toute votre liste »).
- Si aucune ne l'a, aucune économie n'est affichée, comme quand il n'y a rien à économiser : la carte montre alors « 1 magasin » ou « 2 magasins ».

Avant, seules les options moins chères que A affichaient « −0,51 $ · 2 magasins », par rapport à l'option A : l'option recommandée n'avait souvent aucune économie.

Quand deux options donnent le **même résultat** (mêmes magasins, mêmes produits, mêmes totaux), l'écran 3 n'en montre qu'une, avec « ✓ L'option C · Équilibré donne le même résultat. » ; le titre devient « Vos 2 options », ou « Votre option » si les 3 sont identiques (23 novembre 2026).

**Sortie en trajet unique : « Vos magasins ».** Chaque épicerie à proximité avec le coût de la liste chez elle, la moins chère d'abord ; celles où il manque un produit sont à la fin (« Il manque ici »). L'utilisateur choisit un magasin. Pour une liste d'un seul produit, chaque épicerie dit aussi ce que contient l'emballage (« pour 12 unités de 200 g »). Si le 🏆 coûte plus cher à la caisse qu'une autre épicerie, une ligne 💡 dit pourquoi, et une ligne 💵 montre l'épicerie la moins chère à payer (27 novembre 2026).

**Temporaire (5 novembre 2026) : « 🔍 Comment ce prix est calculé ».** Sous chaque option et chaque magasin de l'écran 3, le détail du total, produit par produit : prix unitaire × quantité comparée = coût (ex. riz chez Maxi : 0,16 $/100g × 500 (50 kg) = 80,00 $), puis ce qu'on paie en emballages entiers (7 × 12,99 $ = 90,93 $). Pour l'enlever : `SHOW_CALCULATION = False` au début de `app.py`.

**Démo (23 novembre 2026) : publicités fictives.** Pour montrer où des publicités pourraient aller, le site affiche 3 publicités **inventées** (maquettes de l'équipe : pâtes Tavolino, céréales Croquelune, lait Clairval), toujours marquées « Publicité » et « Offre fictive (maquette) ». Elles bougent (prix qui pulse et change de couleur, reflet qui traverse, boîte qui se balance, céréales qui tombent dans le bol, coupon au cadre pointillé qui défile). Sur un écran assez large (au moins 1250 px, un peu plus petites sur un écran bas comme celui d'un portable), une publicité haute de chaque côté de la page, sur **tous les écrans** : elles restent visibles quand on fait défiler la page. Dans la page : écran 1, la bannière du lait sous le formulaire (seulement sur les petits écrans, sans les côtés) ; écran 2, la bannière du lait au-dessus des questions ; écran 3, la bannière des céréales sous les options (ou sous les magasins) ; écran 4, la publicité des pâtes sous la carte. Jamais deux fois la même publicité sur un écran : côtés pâtes + céréales (écrans 1 et 2), pâtes + lait (écran 3), lait + céréales (écran 4), choisis dans `SIDE_ADS`. Pour les enlever : `SHOW_ADS = False` au début de `app.py`.

Ensuite, l'application affiche la **liste détaillée** (quel produit, dans quel magasin, à quel prix, avec 2 autres choix dans le même magasin si un produit manque), une **carte** des magasins et une courte **explication** écrite par l'IA.

**Démo (23 novembre 2026) : « 🚩 Signaler un problème ».** À l'écran 4, sous chaque produit, un petit bouton ouvre une fenêtre : on choisit le problème (💲 Prix erroné, 📦 Rupture de stock, 🔄 Mauvais produit ou ✏️ Autre), on peut ajouter une précision (300 caractères au plus), puis « Envoyer le signalement ». Le site remercie, mais **rien n'est enregistré ni envoyé** (il faudrait une base de données) : c'est pour montrer comment les clients pourraient signaler les mauvais prix et les ruptures de stock. La fenêtre ne dit pas que c'est une démo (demande de l'équipe, 23 novembre 2026) : seule la politique de confidentialité le précise.

**Exemple réel (21 octobre 2026, H2X 1Y4, 5 km, « épinards frais » + « tomates rouges ») :**

```
Option A – 1 magasin : IGA ............... 19,50 $
Option B – moins cher : IGA + Provigo .... 10,20 $  (économie de 9,30 $)
Option C – équilibré : IGA + Provigo ..... 10,20 $  (économie de 9,30 $)
```
*(Totaux = prix pour 1 kg de chaque produit ; voir section 4. Ici, B et C sont identiques : depuis le 23 novembre 2026, le site n'en montre qu'une.)*

---

## 2. Comment ça fonctionne — approche hybride

**Notre code Python** fait tout ce qui doit être exact (localisation, magasins, prix, calculs). **L'IA** (Claude Haiku 5.5 sur le site web, Google Gemini dans le notebook) fait seulement les tâches de langage. **Les prix viennent toujours d'épiceries.ca ou des circulaires de la semaine (Economilk), jamais de l'IA.**

| Étape | Qui | Ce qui se passe |
|---|---|---|
| 1. Lire les 3 entrées | Notre code | Vérifie et nettoie le code postal (on garde seulement la zone : `H2X 1Y4` → `H2X`), la liste, le rayon |
| 2. Zone → coordonnées | Notre code → **fichier GeoNames** (sur notre ordinateur) | `J3Y` → centre de la zone (45,491, -73,399) |
| 3. Magasins à proximité | Notre code → **OpenStreetMap** (site web : fichier `data/stores_QC.json` ; notebook : Overpass) | Le Maxi, IGA, Super C, Metro, Provigo et Walmart le plus proche de chaque chaîne |
| 4. Comprendre la liste | **IA** | « I need spinach and organic 2% milk » → `épinards` ; `lait 2%` + précision `biologique` ; la catégorie d'épiceries.ca de chaque produit (ex. `lait` → 7 Lait) ; et la quantité, si la liste la donne (« 50kg de riz » → 50 kg ; « 24 boîtes de conserve de tomates » → `tomates` + précision `en conserve`, 24 unités) ; la marque écrite (« Great Value beurre de peanut » → `beurre d'arachide`, marque `Great Value`), seulement pour le dire à l'écran 2 |
| 5. Chercher les produits | Notre code → **épiceries.ca** | Une seule recherche par produit, dans toutes les chaînes à la fois (orthographes `2%` / `2 %` et `œufs` / `oeufs` ; aussi `lait bio` si on demande du biologique). Un mot coupé à 600 résultats (ex. « lait » : 1 607) est cherché de nouveau dans sa catégorie (« lait » dans Lait : 261). En même temps, notre code demande à **Economilk** les offres des circulaires de la semaine près de la zone (depuis le 22 novembre 2026) |
| 6. Clarifier avec l'utilisateur | **IA** + notre code | « tomates » → Roma ? cerises ? en conserve ? Les types sont nommés comme dans les magasins (« Lait 2 % », « Lait écrémé »). Toutes les questions sur un seul écran ; le type demandé, ex. « biologique », est déjà choisi |
| 7. Choisir le produit équivalent | **IA** + notre code | Si la recherche d'un mot a été coupée à 600 (ex. « lait »), notre code cherche aussi le type choisi (ex. `lait 2 %`), car certains produits n'ont pas de catégorie ; l'IA trouve les bons produits, aussi sous un autre nom (« Pommes de terre tout usage » chez Walmart pour « Pommes de terre blanches »), mais pas les conserves d'un produit frais ; si une épicerie proche n'a alors aucun produit de ce type, l'IA regarde une **2e fois** seulement les produits de cette épicerie (2 novembre 2026 : parmi 584 riz, elle avait oublié tous ceux d'IGA), et notre code y refuse le riz précuit ou instantané si l'IA n'en a choisi dans aucune autre épicerie ; notre code lit le **dernier prix de chaque chaîne** (détail du produit sur épiceries.ca) et garde le meilleur prix unitaire par chaîne, plus les 2 suivants (autres choix). S'il n'y a pas de prix unitaire, notre code divise le prix par le nombre d'unités écrit sur l'emballage (12 œufs à 4,08 $ → 0,34 $ l'œuf) |
| 8. Calculer les options A, B, C | Notre code (mathématiques, **sans IA**) | Teste tous les groupes de magasins possibles ; calcule aussi le coût de la liste dans chaque magasin (trajet unique). Si la liste donne une quantité, on compare cette quantité dans chaque magasin (50 kg de riz = 500 × 100 g) et on compte les emballages à acheter (7 sacs de 8 kg) |
| 9. Afficher les options | Notre code | L'utilisateur choisit A, B ou C, ou un magasin de « Vos magasins » (trajet unique) |
| 10. Liste détaillée + carte | Notre code → **Folium** | Pour chaque produit : marque, date du prix (⚠️ si plus de 7 jours), « en rabais », 2 autres choix dans le même magasin et, si la liste donne une quantité, les emballages à acheter (« Pour 50 kg : 7 × 12,99 $ = 90,93 $ ») ; carte interactive (OpenStreetMap) |
| 11. Explication amicale | **IA** | 2-3 phrases qui expliquent nos chiffres (l'IA ne calcule rien) |

---

## 3. Installation et exécution (Windows)

### 3.1 Installer Python et les bibliothèques
Dans PowerShell :

```
winget install -e --id Python.Python.3.12
```
Fermer et rouvrir PowerShell, puis :
```
py -m pip install notebook requests geopy folium google-genai
```

### 3.2 Clés de l'IA
1. **Claude** (site web) : créer un compte sur **console.anthropic.com**, acheter un crédit prépayé (sans recharge automatique), créer une clé, puis dans PowerShell : `setx ANTHROPIC_API_KEY "votre-clé"`
2. **Gemini** (notebook, gratuit) : créer une clé dans **Google AI Studio** → *Get API key*, puis : `setx GEMINI_API_KEY "votre-clé"`
3. *(Optionnel)* **Groq** : clé sur **console.groq.com**, puis `setx GROQ_API_KEY "votre-clé"`
4. Installer les bibliothèques : `py -m pip install anthropic groq`
5. Fermer et rouvrir PowerShell.

⚠️ Ne jamais écrire la clé dans un fichier du projet.

### 3.3 Lancer le notebook
```
cd "<dossier du projet>"
py -m notebook EpicerIA_MVP.ipynb
```
Exécuter les cellules de haut en bas (Maj + Entrée), ou seulement la **Partie 2** (`run_easygrocery()`) après avoir exécuté la Partie 0 et les étapes une fois.

Le notebook est le **prototype du 22 octobre 2026** (IA : Google Gemini). Le site web a beaucoup évolué depuis (Claude Haiku 5.5, circulaires de la semaine, quantités, trajet unique, règle des 5 $…) : son code à jour est dans `easygrocery.py` et `app.py`.

### 3.4 Lancer le site web (en français)
```
py -m pip install -r requirements.txt
py -m streamlit run app.py
```
Puis ouvrir http://localhost:8501 dans le navigateur. Le site a 4 écrans : accueil (les entrées), précisions, « Vos 3 options » (trajet multiple) ou « Vos magasins » (trajet unique), puis la liste et la carte.

---

## 4. Décisions principales

| Sujet | Décision | Pourquoi |
|---|---|---|
| Langage | Python | Le plus simple à lire pour des débutants |
| Données de prix | épiceries.ca (gratuit, sans clé) | Seule source ouverte avec les prix des grandes chaînes du Québec |
| Prix comparé | Le **dernier prix relevé dans chaque chaîne** (détail du produit d'épiceries.ca) ; les prix relevés il y a plus de 30 jours ne sont pas comparés | La recherche d'épiceries.ca montre un seul prix par produit, parfois un rabais terminé (29 octobre 2026 : lait chez IGA affiché 6,99 $, prix actuel 8,79 $) |
| Vitesse | Une seule recherche dans toutes les chaînes ; les appels à l'IA en même temps ; réponses d'épiceries.ca et de l'IA gardées **24 h** | 1er clic : environ 8 s pour 3 produits (avant : environ 49 s). La même recherche refaite dans les 24 h est presque instantanée et ne coûte rien |
| Liens IGA | Dans le lien du produit, le point est écrit `%2E` (`béatrice-3.25--…` → `béatrice-3%2E25--…`) | épiceries.ca écrit le lien avec un point, et iga.ca répond alors par une erreur 404 (30 octobre 2026 : environ 7 % des liens IGA) |
| Code postal | Fichier GeoNames (`LOCATION_PROVIDER = "geonames"`) : centre de la zone des 3 premiers caractères | Gratuit, sans internet, sans limite. Nominatim ne trouvait pas plusieurs codes (ex. `J3Y 5E8`) et la version gratuite de geocoder.ca nous a bloqués après quelques essais. Les deux restent dans le code, mais ils ne recevraient plus que la zone |
| Seulement la zone du code postal (22 novembre 2026) | Le site demande seulement les 3 premiers caractères (ex. `H2X`). Si on écrit le code complet, il garde seulement la zone. Economilk (circulaires) exige 6 caractères : on lui envoie la zone + `0A0` (ex. `H2X0A0`), qu'il place au centre de la zone, jamais le code de l'utilisateur. L'IA ne reçoit jamais le code postal | Moins de renseignements personnels (principe de la Loi 25 : ne recueillir que le nécessaire) ; la position venait déjà du centre de la zone. Test du 22 novembre 2026 : les mêmes 1 347 offres pour `H2X0A0` que pour `H2X1Y4`, et pour `G5B0A0` que pour `G5B1A1`. Ce n'est pas écrit dans la documentation d'Economilk : s'il refuse un jour ces codes, le site compare seulement les prix d'épiceries.ca |
| Magasins à proximité | Site web : fichier `data/stores_QC.json`, les 860 épiceries des 6 chaînes au Québec, téléchargées d'OpenStreetMap avec `update_stores.py` (à la main ; dernière fois le 23 novembre 2026 ; le fichier GeoNames, vérifié le même jour, n'avait pas changé). Notebook : Overpass (OpenStreetMap) à chaque recherche | Gratuit, sans clé. Le fichier ne dépend pas d'internet et n'est jamais « occupé » : l'étape 3 prend environ 0,25 s, contre jusqu'à 48 s avec Overpass |
| IA (site web) | **Claude Haiku 5.5** (Anthropic) pour les 4 étapes avec IA | Meilleure qualité à l'étape 7 lors de nos tests, pas de saturation. Payant avec crédit prépayé (sans recharge automatique) : environ 0,6 ¢ par recherche de 3 produits (29 octobre 2026). Les versions gratuites testées avant posaient problème (Gemini : 20 requêtes/jour et souvent saturé ; Groq : 8 000 jetons/minute, trop peu pour l'étape 7). Gemini et Groq restent configurables par étape (`AI_PROVIDER`). Le notebook utilise Gemini |
| Comparer les quantités | **Prix unitaire** (par 100 g, 100 ml ou unité) | 200 g à 15 $ est meilleur que 100 g à 10 $ ; on compare seulement des unités identiques |
| Montant affiché à l'écran 3 (23 novembre 2026) | En grand, le **montant à payer** (« ≈ 19,12 $ à payer », le même qu'à l'écran 4) ; en petit, la comparaison (« Comparaison : 11,07 $ (1 kg / 1 L / 1 unité) » ; depuis le 27 novembre 2026, « Prix au kilo » ou « À quantité égale », voir « Contenu du format »). Les options A, B, C restent calculées sur la comparaison (étiquette « 🏆 Meilleur prix unitaire », remplacée le même jour par « 🏆 Recommandé », voir la ligne suivante) ; l'économie affichée (« −1,98 $ ») est celle du montant à payer, par rapport à l'option A (depuis le 24 novembre 2026 : « Économie estimée », voir plus bas) | Avant, le grand chiffre de l'écran 3 (la comparaison) n'était pas celui de l'écran 4 (ex. 11,07 $ puis ≈ 19,12 $), ce qui pouvait surprendre. Option 2 choisie par l'équipe parmi 3 propositions |
| Magasin de plus (23 novembre 2026) | L'option **recommandée** (🏆, cadre et bouton verts) ajoute un magasin seulement s'il fait économiser **au moins 5 $ de plus par magasin** (`MIN_SAVING_PER_EXTRA_STORE`), à la fois à quantité égale (le petit montant) et à la caisse (« à payer ») : de 1 à 2 magasins, 5 $ ; de 2 à 3, 5 $ ; de 1 à 3, 10 $. Les options A, B, C ne changent pas ; une option non recommandée dit pourquoi, avec ce qu'elle économise vraiment de plus depuis le 24 novembre 2026 (« Pas recommandé : 2 magasins de plus que l'option A pour seulement 3,10 $ d'économie (il en faut au moins 10,00 $) » ; avant : « pour moins de 10,00 $ d'économie ») | Personne ne fait 3 arrêts pour économiser 2 $. Les deux montants, car chacun seul peut tromper : à la caisse seulement, l'option C près de J7V 8P7 semblait 31,93 $ moins chère que A surtout parce qu'elle achetait 390 g de bifteck au lieu de 1 kg ; à quantité égale seulement, 3 magasins près de H2X 1Y4 économisaient 7,63 $ mais coûtaient 2,73 $ de plus à la caisse. Sur nos 6 listes de test du 22 novembre (5 produits) : 1 magasin recommandé dans 5 listes, 2 dans 1 (avant : 3 magasins dans 5 listes) |
| Économie estimée (24 novembre 2026) | À l'écran 3, « Économie estimée : X $ » (pastille dorée) remplace « −0,51 $ · 2 magasins ». C'est l'écart du montant à payer avec l'épicerie la plus chère près de vous parmi celles qui ont toute la liste (le plus haut montant à quantité égale), nommée sur la carte. Il est affiché seulement si l'option coûte aussi moins à quantité égale. L'écran « Vos magasins » (trajet unique) et l'explication de l'IA (écran 4) ne changent pas | Demande de l'équipe : un texte plus direct, et une économie aussi pour l'option recommandée (« pourquoi IGA et pas Provigo ? »). Comparer avec la plus chère donne de plus grands chiffres : la carte dit donc toujours avec quelle épicerie. Une épicerie où il manque un produit ne compte pas, car son total est pour moins de produits. La double condition est la même idée que pour « Magasin de plus » : un plus gros emballage ne doit pas passer pour une économie |
| Contenu du format (27 novembre 2026) | À l'écran 3, sous le montant à payer d'une liste d'un seul produit, ce que contient l'emballage : « pour 12 unités de 200 g » contre « pour 1 unité de 156 g » (ou « pour 8 kg » quand aucune épicerie ne vend ce produit en paquet). Le nombre d'unités vient seulement du format (« 12 x 200 g ») : s'il n'est écrit que dans le nom (« paquet de 6 »), rien n'est affiché. Le petit montant s'appelle « Prix au kilo » (« au litre », « à l'unité ») pour un seul produit, sinon « À quantité égale » (avant : « Comparaison »). En trajet unique, si le 🏆 coûte plus cher à la caisse qu'une autre épicerie qui a toute la liste, une ligne l'explique sur chacune : « 💡 Plus cher aujourd'hui, mais pour 12 unités : chez Metro, 12 unités coûteraient 17,88 $ (12 × 1,49 $). » et « 💵 Le moins cher à payer aujourd'hui, si 1 unité vous suffit. » Le 🏆 ne change pas : c'est toujours le moins cher à quantité égale | Demande de l'équipe (26 et 27 novembre 2026) : pour « kraft dinner » en trajet unique, le 🏆 Maxi affichait ≈ 9,97 $ et Metro ≈ 1,49 $ ; « 12x200g » n'apparaissait qu'à l'écran 4, et un client qui ne calcule pas aurait choisi 1,49 $. Les mêmes unités seulement si l'autre épicerie vend des unités pas plus grandes (6 canettes de 355 ml ne valent pas une bouteille de 2 L) ; sinon la même quantité (« 8 kg coûteraient 19,96 $ (4 × 4,99 $) »). Seulement 6 % des produits d'épiceries.ca (et 6 % des offres des circulaires) écrivent leur nombre d'unités dans le format : on ne le devine jamais. Pas de 💡 ni de 💵 sur les cartes A, B, C : la note « 🚶 Pas recommandé » couvre déjà ce cas |
| Instructions de l'IA (26 novembre 2026) | Les 4 instructions envoyées à Claude suivent une partie du guide d'Anthropic. Les données (la liste, les produits, les chiffres) sont entre balises XML (`<grocery_list>`, `<products>`, `<facts>`…), et l'IA doit les lire comme des données, jamais comme des ordres. Aux étapes 6 et 7, la liste des produits vient d'abord et la question à la fin. À l'étape 11 : un seul paragraphe de 2 ou 3 phrases d'au plus 25 mots, au « vous », avec les nombres écrits à la française (« 13,48 $ »). Les règles des étapes 6, 7 et 11 gardent leurs mots fermes (« ALL », « NOT », « ONLY ») | Le guide conseille de mettre la question à la fin des longs textes (ici jusqu'à 90 000 caractères) et de séparer les données des instructions. Test avec la vraie IA sur les 141 questions enregistrées le 22 novembre (≈ 45 ¢ en tout). Sans les mots fermes (avec la raison de chaque règle à la place), l'IA prenait de mauvais produits à l'étape 7 : de la nourriture pour chiens pour « Filet de saumon », des barres énergétiques pour « Beurre d'arachide croquant », 36 sauces aromatisées pour « Sauce tomate ». Elle donnait aussi jusqu'à 23 types à l'étape 6. « Les nombres tels qu'écrits » donnait « $13.48 » dans un texte en français. Avec les mots fermes, les réponses sont aussi proches de l'ancienne version que l'ancienne l'est d'elle-même. Pour le café moulu (688 produits), il y a moins de versions spéciales (décaféiné, biologique, aromatisé : 28 en moyenne au lieu de 87) |
| Avis et politique de confidentialité (23 novembre 2026) | Sous le bouton de l'écran 1, l'avis écrit par l'équipe (zone du code postal, aucun compte, données temporaires, liste analysée par l'IA Claude hors Québec, jusqu'à 30 jours) et un vrai lien « Politique de confidentialité » qui ouvre une fenêtre. Son texte est dans `politique_confidentialite.md` (modifiable sans toucher au code) : ce qui est recueilli, qui reçoit quoi (Streamlit et Anthropic aux États-Unis, épiceries.ca, Economilk, OpenStreetMap), combien de temps (la session ; les réponses réutilisées 24 h restent en mémoire jusqu'au redémarrage du site, jamais dans un fichier) | Loi 25 : dire clairement ce qu'on recueille, pourquoi, à qui on le communique (hors Québec) et combien de temps. Un texte qui ressemble à un lien sans en être un tromperait l'utilisateur. Durée chez Anthropic vérifiée le 23 novembre 2026 : 30 jours par défaut pour l'API, plus longtemps seulement en cas d'abus ou d'obligation légale |
| Publicités fictives (23 novembre 2026, démo) | 3 publicités **inventées** (`ads.py`, `ads.css`), dessinées en SVG et animées en CSS (pas de fichiers .gif), toujours marquées « Publicité » et « Offre fictive (maquette) ». Places : les côtés de la page sur tous les écrans (écran d'au moins 1250 px ; lait en version haute pour les écrans 3 et 4), et dans la page : une bannière sous le formulaire (petits écrans), au-dessus des questions de l'écran 2, sous les options de l'écran 3, sous la carte de l'écran 4. Jamais deux fois la même sur un écran. Les boutons des publicités ne mènent nulle part. `SHOW_ADS = False` les enlève toutes | Demande de l'équipe : montrer comment le site pourrait avoir de la publicité. Rien n'est envoyé à une régie publicitaire et rien n'est chargé d'un autre site (la politique de confidentialité le dit). Mouvements lents, sans clignotement rapide, et arrêtés si l'ordinateur demande moins d'animations (« prefers-reduced-motion »). De vraies publicités payantes seraient un usage commercial : les conditions de Streamlit (novembre 2025) réservent à un usage personnel et non commercial les applications Community Cloud qui traitent des renseignements personnels ; à vérifier avant d'en mettre |
| Options identiques (23 novembre 2026) | Si deux options donnent le même résultat (mêmes magasins, mêmes produits aux mêmes prix, mêmes totaux), l'écran 3 montre une seule carte, celle de la première lettre, avec « ✓ L'option C · Équilibré donne le même résultat. ». Titre « Vos 2 options », ou « Votre option » (une carte au centre) si les 3 sont identiques. Une option impossible garde sa carte (elle dit pourquoi) | Demande de l'équipe : 3 cartes identiques (ex. IGA 17,14 $ trois fois, toutes « Recommandé ») font croire à un choix qui n'existe pas. L'option recommandée est toujours la première de ses options identiques : sa carte reste visible |
| Signaler un problème (23 novembre 2026, démo) | À l'écran 4, sous chaque produit, un bouton « 🚩 Signaler un problème » ouvre une fenêtre : le produit et le magasin, 4 choix (prix erroné, rupture de stock, mauvais produit, autre), une précision facultative (300 caractères) et « Envoyer le signalement ». Le site remercie (« Merci ! Signalement reçu »), mais rien n'est enregistré ni envoyé | Demande de l'équipe : montrer comment les clients pourraient signaler les mauvais prix et les ruptures de stock. Les garder demanderait une base de données, et la politique de confidentialité devrait alors le dire ; pour l'instant, elle dit que ce bouton est une démo. La fenêtre ne le dit pas (demande de l'équipe, 23 novembre 2026) |
| Lien vers la circulaire (3 décembre 2026) | À l'écran 4, un produit de circulaire (Economilk) affiche « 🏷️ circulaire Maxi jusqu'au 9 déc. (Economilk) » : « circulaire Maxi » ouvre la circulaire de la semaine sur le site de la chaîne, dans un nouvel onglet (Maxi, Provigo, Metro, Super C et IGA). Le nom du produit reste sans lien | Demande de Gustavo : Economilk donne la chaîne de l'offre, mais pas de page par produit (vérifié le 24 novembre 2026). Chaque adresse a été prise dans le menu du site de la chaîne et ouverte le 3 décembre 2026. Walmart n'a pas de lien : son site a demandé une vérification d'identité (anti-robots) à notre navigateur, la page n'a pas pu être ouverte. La circulaire montrée est celle du magasin choisi sur le site de la chaîne |
| Total des options | Coût de la **même quantité** dans chaque magasin : la quantité écrite dans la liste (« 50kg de riz »), sinon 1 kg / 1 L / 1 unité de chaque produit ; + le total à payer pour les emballages (ex. 7 sacs de 8 kg) | Comparaison juste + idée de ce qu'on paie à la caisse. Avant le 1er novembre 2026, « 24 boîtes de conserve de tomates, 50kg de riz, 12L d'eau » donnait le prix de 1 kg / 1 L / 1 unité, et l'IA oubliait « de conserve » |
| Option C | Meilleur total avec au plus 2 magasins | Simple à expliquer |
| Erreurs | Une exception avec un message clair (pas de données inventées) | KISS |

Le détail de toutes les décisions est dans `projectInstructions.md`.

---

## 5. Limites connues

- **Prix par chaîne, pas par succursale :** épiceries.ca donne un prix par chaîne ; on suppose qu'il est le même dans toutes les succursales.
- **Super C :** les derniers prix Super C d'épiceries.ca datent du 29 août 2026, plus de 30 jours avant ceux des autres chaînes : ils ne sont pas comparés. Depuis le 22 novembre 2026, les produits Super C des circulaires de la semaine (Economilk) sont comparés, et le site l'indique (« ⏳ Super C : prix d'épiceries.ca trop anciens, seuls les produits de la circulaire de cette semaine sont comparés ») ; sans circulaire, Super C n'est pas comparé (« ⏳ Non comparé »).
- **Adresses manquantes :** certains magasins n'ont pas d'adresse dans OpenStreetMap (le point sur la carte reste exact).
- **Recherche par mots :** épiceries.ca cherche les lettres exactes, dans l'ordre (`œufs` ≠ `oeufs`, `2%` ≠ `2 %`, et « lait 2% biologique » ne trouve rien). On cherche donc les deux orthographes, et le produit sans ses précisions (`lait 2%`, puis `lait bio`).
- **Mots très généraux :** « lait » donne environ 1 600 résultats et « pain » plus de 1 100, mais nous lisons les 600 premiers. épiceries.ca les trie par date de mise à jour, pas par pertinence : le 31 octobre 2026, les 600 premiers de « lait » étaient surtout des savons, du chocolat et du lait de coco, l'écran 2 proposait « Lait de vache », et le site disait « Il manque ici : lait ». Maintenant, ces mots sont cherchés dans la catégorie du produit choisie par l'IA (« lait » dans Lait : 261 résultats, dont 64 des 77 laits ordinaires), et l'étape 7 cherche aussi le type choisi à l'écran 2 (`lait 2 %`, `pain blanc`) pour trouver les produits sans catégorie (ex. le lait 2 % de 4 L à 8,16 $ d'IGA et de Metro). Si l'IA se trompe de catégorie, un produit peut encore manquer.
- **Prix unitaire manquant :** certains produits n'ont pas de prix unitaire dans épiceries.ca (1er novembre 2026 : aucun des 8 œufs frais de Walmart). Si le nom ou le lien dit combien d'unités il y a (« 12 oeufs », « 30 compte »), notre code calcule le prix par unité (4,08 $ ÷ 12 = 0,34 $ l'œuf). Sinon, le produit ne peut pas être comparé, et le site peut dire qu'il manque (ex. « Gray Ridge oeufs blancs moyens »).
- **Prix unitaire mal écrit :** épiceries.ca écrit parfois le prix unitaire en cents, avec un caractère abîmé (2 novembre 2026 : « 49.0Â¢/100g » pour les « Pâtes spaghetti great value » de Walmart), et la recherche s'arrêtait avec une erreur. Notre code lit maintenant les cents (49 ¢ → 0,49 $) et ignore un prix unitaire qui n'est pas un nombre. Un prix de 0 $ dans une chaîne (le même spaghetti chez Walmart : « 0.00/100g ») n'est pas comparé. Dans la recherche, « 0.00 » est fréquent (56 riz sur 600) alors que le détail du produit a le vrai prix : ces produits restent donc vérifiés.
- **Singulier et pluriel :** une précision au pluriel correspond à un type au singulier (11 novembre 2026 : « 2 poulets entiers » affichait « Nous n'avons pas trouvé exactement « poulets entiers » » alors que le type « Poulet entier » était trouvé).
- **Autres noms d'un produit :** épiceries.ca ne trouve que les lettres exactes (11 novembre 2026 : « rib steak », traduit « steak de côtes », ne donnait aucun produit, alors que les épiceries écrivent « Bifteck de côte »). L'IA de l'étape 4 donne maintenant d'autres noms du même produit ; l'étape 5 les cherche seulement quand la première recherche ne trouve rien. Ils ne sont donc pas cherchés quand la première recherche trouve quelques produits, même mauvais (3 décembre 2026 : « viande hachée » ne trouve que « Garniture pour tarte à la viande hachée » et deux produits sans viande, car les épiceries écrivent « bœuf haché », « porc haché »… : il faut écrire « bœuf haché »). Pas encore corrigé.
- **Marques :** EpicerIA cherche le prix le plus bas pour un produit équivalent, pas une marque précise. Les marques de la liste ne sont donc pas cherchées (10 novembre 2026, J4K 1N1 : « Great Value beurre de peanut, Selection fromage cheddar, Sans Nom jus d'orange » en trajet unique → Metro, 19,40 $, avec d'autres marques). L'écran 2 le dit : « Marques non prises en compte : Great Value (beurre d'arachide)… ».
- **Rabais terminés :** un rabais peut avoir pris fin depuis la dernière lecture d'épiceries.ca. La date de chaque prix est affichée en gris dans la liste (« prix du … »). Quand les prix les plus récents d'épiceries.ca ont plus de 7 jours (c'est le cas depuis novembre 2026 : aucun prix relevé après le 29 octobre), un seul avis en haut de la liste dit depuis combien de jours ils ont été relevés (« Prix d'épiceries.ca relevés il y a 24 à 54 jours : vérifiez le prix et la disponibilité en magasin »). Quand les prix sont récents, un ⚠️ signale seulement ceux relevés il y a plus de 7 jours.
- **Disponibilité :** épiceries.ca ne dit pas si un produit est en stock. Le site de chaque épicerie montre le prix et la disponibilité du magasin choisi sur ce site (pour IGA, sans magasin choisi : IGA Atwater, à Montréal), pas forcément ceux du magasin près de chez vous. Notre site le rappelle sous le total à payer, et propose pour chaque produit 2 autres choix du même type dans le même magasin (« Si ce produit manque »).
- **Quantités :** les prix restent ceux d'épiceries.ca, au détail (aucun rabais de gros inventé). Le nombre d'emballages est compté seulement si le format d'épiceries.ca correspond au prix unitaire (prix ÷ format ≈ prix unitaire) : le 1er novembre 2026, le paquet de 24 bouteilles d'eau de Maxi avait le format d'une seule bouteille (« 500ml »). Sinon, le site montre « ≈ prix unitaire × quantité » (au moins le prix d'un emballage : pour 1 L de lait chez Walmart, le contenant d'environ 4 L, sans format sur épiceries.ca, coûte 8,16 $, pas 2,00 $) et demande de vérifier le format en magasin. Un nombre de boîtes (« 24 boîtes ») est multiplié par le format le plus fréquent des produits trouvés (ex. 796 ml), pour comparer la même quantité partout. Le prix unitaire d'épiceries.ca est arrondi au cent (8 kg à 12,99 $ → 0,16 $/100 g au lieu de 0,162 $) : pour 50 kg, le total comparé (80,00 $) n'est donc pas exactement proportionnel au prix des 7 sacs (90,93 $ pour 56 kg). Enfin, on choisit le produit au meilleur prix unitaire, pas l'emballage qui correspond le mieux à la quantité (pour 12 œufs, la boîte de 30 peut sortir : on paie alors 30 œufs). Une quantité qu'on ne peut pas convertir (ex. « 2 L » d'un produit vendu au poids) est comparée pour 1 kg / 1 L / 1 unité, et le site le dit.
- **Unités différentes :** un produit vendu « à l'unité » ne peut pas être comparé à un produit vendu au poids. Pour chaque produit, on compare dans l'unité la plus fréquente parmi les produits trouvés. Si deux unités sont aussi fréquentes, on prend la première dans l'ordre alphabétique (100 g avant 100 ml), pour que le résultat ne change pas au hasard.
- **IA :** le choix des produits peut varier un peu d'une exécution à l'autre (29 octobre 2026 : le pain blanc chez IGA est sorti à 4,99 $, puis à 7,99 $). Pendant 24 h, la même liste donne le même résultat (mémoire), sauf si le site redémarre. Dans une très longue liste, l'IA peut oublier les produits qu'une épicerie nomme autrement (1er novembre 2026 : « Compliments Riz long graines blanches 2 kg » chez IGA, parmi 584 riz). Si l'épicerie n'a alors aucun produit de ce type, la 2e chance de l'étape 7 le corrige, mais dans cette liste plus courte l'IA est moins stricte (2 novembre 2026 : elle a aussi pris du riz précuit, que notre code refuse maintenant) ; si elle en a déjà un, un produit un peu moins cher peut encore être oublié (2 novembre 2026 : un pain blanc chez Walmart, 1 ¢/100 g de moins).
- **Coût et quotas de l'IA :** site web (Claude Haiku 5.5) ≈ 0,6 ¢ par recherche de 3 produits (29 octobre 2026), ≈ 2 ¢ pour 5 produits dont « lait » et « pain » (31 octobre 2026) et ≈ 2,2 ¢ pour « 24 boîtes de conserve de tomates, 50kg de riz, 12L d'eau » (1er novembre 2026 : l'IA trie 584 riz et 543 tomates), rien si la même recherche est refaite dans les 24 h ; la 2e chance de l'étape 7 ajoute ≈ 0,1 ¢ par épicerie sans produit (2 novembre 2026) ; il s'arrête quand le crédit prépayé est épuisé. Notebook (Gemini gratuit) : 2 × (nombre de produits) + 2 requêtes, limite de 20 par jour, parfois saturé (erreur 503).
- **Position approximative :** on utilise le centre de la zone des 3 premiers caractères du code postal (ex. `J3Y`), la seule partie que le site demande et garde. En ville, l'écart est d'environ 0,3 à 2 km ; à la campagne, il peut être plus grand. Les distances aux magasins sont donc approximatives.
- **Liste des épiceries :** le site web utilise une copie d'OpenStreetMap (23 novembre 2026, date affichée en bas du site). Un magasin ouvert ou fermé depuis n'est pas à jour tant qu'on ne relance pas `py update_stores.py` (à la main).
- **Overpass occupé (notebook et `update_stores.py`) :** le serveur gratuit d'OpenStreetMap répond parfois avec une erreur (502/504) ou lentement (jusqu'à ~50 s) ; il faut alors réessayer une minute plus tard.
- **Temps (3 produits, mesuré sur notre ordinateur le 29 octobre 2026) :** environ 8 s pour lire la liste et chercher les produits, puis 15 à 18 s pour comparer les prix. Comparer est plus long : on lit le dernier prix de chaque produit dans chaque chaîne, en respectant la limite de quelques requêtes par seconde d'épiceries.ca. Une 2e chance à l'étape 7 ajoute quelques secondes (2 novembre 2026 : 5 s pour l'IA, 79 riz d'IGA). Depuis le 11 novembre 2026, les requêtes à épiceries.ca partent à 0,3 s d'intervalle (4 par seconde au plus) au lieu d'une pause de 0,5 s après chacune : environ 3 à 6 s de moins à chaque étape, mesuré sans l'IA.

---

## 6. Tests

La **Partie 3** du notebook contient 6 tests automatiques (sans IA) : lecture des entrées, reconnaissance des chaînes, orthographes, prix unitaires, calcul des options A/B/C comparé à un calcul fait **à la main**, et localisation de `H2X 1Y4` à Montréal. Les étapes avec IA sont vérifiées en lisant les résultats.

**Site web.** Chaque changement du site a été testé avant d'être publié :
- des scripts de test de Streamlit (`AppTest`) qui parcourent les 4 écrans avec une « fausse IA » et des produits préparés à la main (aucun coût, aucune donnée réelle), par exemple les 6 cas du lien vers la circulaire (3 décembre 2026) ;
- le site lancé sur notre ordinateur et vérifié dans un navigateur ;
- pour les changements des instructions de l'IA, des recherches avec la vraie IA (quelques cents par essai).

Ces scripts de test ne sont pas dans le dépôt : ils utilisent des chemins de notre ordinateur. Leurs résultats sont décrits, avec leur date, dans les sections 4 et 5.

---

## 7. Fichiers du projet

```
├── README.md                  ← ce fichier
├── projectInstructions.md     ← document de départ (en anglais) : l'idée, les règles et les décisions jusqu'au 11 novembre 2026
├── EpicerIA_MVP.ipynb         ← le notebook : le prototype du 22 octobre 2026 (les 11 étapes expliquées + tests, IA Gemini)
├── test_gemini_epiceries.py   ← premier test de connexion épiceries.ca + Gemini (octobre 2026)
├── easygrocery.py             ← les fonctions du site web (étapes 1 à 11), venues du notebook puis améliorées
├── app.py                     ← le site web Streamlit, en français (4 écrans)
├── style.css                  ← l'apparence du site (tailles, cartes, les 4 étapes en haut de l'écran)
├── politique_confidentialite.md ← la politique de confidentialité ouverte par le lien de l'écran 1
├── ads.py                     ← les publicités fictives (démo, dessins SVG ; SHOW_ADS dans app.py)
├── ads.css                    ← l'apparence et les mouvements de ces publicités
├── requirements.txt           ← les bibliothèques Python du site (installées par Streamlit Community Cloud)
├── .streamlit/config.toml     ← les couleurs du site (vert « marché »)
├── update_stores.py           ← télécharge (à la main) la liste des épiceries du Québec depuis OpenStreetMap
├── data/stores_QC.json        ← cette liste (créée par update_stores.py ; © OpenStreetMap, ODbL)
├── data/geonames_CA.txt       ← position des zones de codes postaux (GeoNames, CC-BY 4.0)
└── data/geonames_readme.txt   ← la description des fichiers de GeoNames
```

---

## 8. Sources et crédits

- **Prix :** [épiceries.ca](https://epiceries.ca) — données indicatives, crédit exigé par leurs conditions d'utilisation.
- **Circulaires de la semaine :** [Economilk](https://economilk.ca) — utilisation de leur API approuvée pour notre projet le 21 novembre 2026.
- **Codes postaux :** [GeoNames](https://www.geonames.org), sous licence [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/) (fichier `data/geonames_CA.txt`).
- **Cartes et magasins :** © les contributeurs d'[OpenStreetMap](https://www.openstreetmap.org/copyright) (Overpass, Folium ; Nominatim en option).
- **IA :** Claude Haiku 5.5 (Anthropic) pour le site web ; Google Gemini pour le notebook ; Groq (gpt-oss-120b) en option.
- EpicerIA n'est affilié à aucune épicerie.
