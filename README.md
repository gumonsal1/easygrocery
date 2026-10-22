# 🛒 EasyGrocery — MVP

**EasyGrocery aide une personne à acheter sa liste d'épicerie au plus bas prix, dans les épiceries près de chez elle.**

Projet universitaire — HEC Montréal, cours TECH 60711 (automne 2026).

| | |
|---|---|
| Équipe | _[Nom 1]_, _[Nom 2]_, _[Nom 3]_, _[Nom 4]_ |
| Professeur·e | _[à compléter]_ |
| Date de remise | _[à compléter]_ |

> ⚠️ **Avertissement — EasyGrocery est un projet étudiant.** Les prix proviennent d'**épiceries.ca** et sont **indicatifs seulement** : ils sont mis à jour environ une fois par semaine et peuvent contenir des erreurs ou des retards. **La disponibilité en magasin peut changer ou ne pas être exacte.** Cette application utilise l'IA, et **l'IA peut faire des erreurs**. Vérifiez toujours les prix en magasin. EasyGrocery n'est affilié à aucune épicerie.

---

## 1. Ce que fait l'application

**3 entrées (ni plus, ni moins) :**

| Entrée | Exemple |
|---|---|
| Code postal | `H2X 1Y4` |
| Liste d'épicerie (français, anglais ou texte libre) | `épinards, tomates` |
| Rayon en km | `5` |

**Sortie : les 3 options d'achat.** L'utilisateur choisit A, B ou C :

| Option | Nom | Signification |
|---|---|---|
| **A** | Un seul magasin | Le magasin qui a **toute la liste** au plus bas total |
| **B** | Le moins cher | Chaque produit là où il est le moins cher (jusqu'à `MAX_STORES` = 3 magasins) |
| **C** | Équilibré | Le meilleur total avec **au plus 2 magasins** |

Ensuite, l'application affiche la **liste détaillée** (quel produit, dans quel magasin, à quel prix), une **carte** des magasins et une courte **explication** écrite par l'IA.

**Exemple réel (21 octobre 2026, H2X 1Y4, 5 km, « épinards frais » + « tomates rouges ») :**

```
Option A – 1 magasin : IGA ............... 19,50 $
Option B – moins cher : IGA + Provigo .... 10,20 $  (économie de 9,30 $)
Option C – équilibré : IGA + Provigo ..... 10,20 $  (économie de 9,30 $)
```
*(Totaux = prix pour 1 kg de chaque produit ; voir section 4.)*

---

## 2. Comment ça fonctionne — approche hybride

**Notre code Python** fait tout ce qui doit être exact (localisation, magasins, prix, calculs). **L'IA (Google Gemini)** fait seulement les tâches de langage. **Les prix viennent toujours d'épiceries.ca, jamais de l'IA.**

| Étape | Qui | Ce qui se passe |
|---|---|---|
| 1. Lire les 3 entrées | Notre code | Vérifie et nettoie le code postal, la liste, le rayon |
| 2. Code postal → coordonnées | Notre code → **fichier GeoNames** (sur notre ordinateur) | `J3Y 5E8` → centre de la zone `J3Y` (45,491, -73,399) |
| 3. Magasins à proximité | Notre code → **Overpass** (OpenStreetMap) | Le Maxi, IGA, Super C, Metro, Provigo et Walmart le plus proche de chaque chaîne |
| 4. Comprendre la liste | **IA (Gemini)** | « I need spinach and tomatoes » → `épinards`, `tomates` |
| 5. Chercher les produits | Notre code → **épiceries.ca** | Tous les produits trouvés dans chaque chaîne |
| 6. Clarifier avec l'utilisateur | **IA** + notre code | « tomates » → Roma ? cerises ? en conserve ? (toutes les questions sur un seul écran) |
| 7. Choisir le produit équivalent | **IA** + notre code | L'IA trouve les bons produits ; notre code garde le meilleur prix unitaire par chaîne |
| 8. Calculer les options A, B, C | Notre code (mathématiques, **sans IA**) | Teste tous les groupes de magasins possibles |
| 9. Afficher les options | Notre code | L'utilisateur choisit A, B ou C |
| 10. Liste détaillée + carte | Notre code → **Folium** | Carte interactive (OpenStreetMap) |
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
py -m notebook EasyGrocery_MVP.ipynb
```
Exécuter les cellules de haut en bas (Maj + Entrée), ou seulement la **Partie 2** (`run_easygrocery()`) après avoir exécuté la Partie 0 et les étapes une fois.

### 3.4 Lancer le site web (en français)
```
py -m pip install streamlit
py -m streamlit run app.py
```
Puis ouvrir http://localhost:8501 dans le navigateur. Le site a 4 écrans : accueil (les 3 entrées), précisions, les 3 options, la liste et la carte.

---

## 4. Décisions principales

| Sujet | Décision | Pourquoi |
|---|---|---|
| Langage | Python | Le plus simple à lire pour des débutants |
| Données de prix | épiceries.ca (gratuit, sans clé) | Seule source ouverte avec les prix des grandes chaînes du Québec |
| Code postal | Fichier GeoNames (`LOCATION_PROVIDER = "geonames"`) : centre de la zone des 3 premiers caractères | Gratuit, sans internet, sans limite. Nominatim ne trouvait pas plusieurs codes (ex. `J3Y 5E8`) et la version gratuite de geocoder.ca nous a bloqués après quelques essais. Les deux restent disponibles, et Google Maps pourra être ajouté plus tard |
| Magasins à proximité | Overpass (OpenStreetMap) | Gratuit, sans clé, sans carte de crédit |
| IA (site web) | **Claude Haiku 5.5** (Anthropic) pour les 4 étapes avec IA | Meilleure qualité à l'étape 7 lors de nos tests, pas de saturation. Payant avec crédit prépayé (sans recharge automatique) : environ 0,5 ¢ par recherche de 2 produits. Les versions gratuites testées avant posaient problème (Gemini : 20 requêtes/jour et souvent saturé ; Groq : 8 000 jetons/minute, trop peu pour l'étape 7). Gemini et Groq restent configurables par étape (`AI_PROVIDER`). Le notebook utilise Gemini |
| Comparer les quantités | **Prix unitaire** (par 100 g, 100 ml ou unité) | 200 g à 15 $ est meilleur que 100 g à 10 $ ; on compare seulement des unités identiques |
| Total des options | Coût de la **même quantité** (1 kg / 1 L / 1 unité de chaque produit) + total des emballages | Comparaison juste + idée de ce qu'on paie à la caisse |
| Option C | Meilleur total avec au plus 2 magasins | Simple à expliquer |
| Erreurs | Une exception avec un message clair (pas de données inventées) | KISS |

Le détail de toutes les décisions est dans `projectInstructions.md`.

---

## 5. Limites connues

- **Prix par chaîne, pas par succursale :** épiceries.ca donne un prix par chaîne ; on suppose qu'il est le même dans toutes les succursales.
- **Super C :** épiceries.ca ne contient actuellement aucun produit Super C ; cette chaîne n'est donc jamais comparée.
- **Adresses manquantes :** certains magasins n'ont pas d'adresse dans OpenStreetMap (le point sur la carte reste exact).
- **Recherche par mots :** épiceries.ca cherche les lettres exactes (`œufs` ≠ `oeufs`) ; on cherche les deux orthographes.
- **Unités différentes :** un produit vendu « à l'unité » ne peut pas être comparé à un produit vendu au poids.
- **IA :** le choix des produits peut varier un peu d'une exécution à l'autre.
- **Coût et quotas de l'IA :** site web (Claude Haiku 5.5) ≈ 0,5 ¢ par recherche de 2 produits, ≈ 1,3 ¢ pour 5 produits ; il s'arrête quand le crédit prépayé est épuisé. Notebook (Gemini gratuit) : 2 × (nombre de produits) + 2 requêtes, limite de 20 par jour, parfois saturé (erreur 503).
- **Position approximative :** on utilise le centre de la zone des 3 premiers caractères du code postal (ex. `J3Y`). En ville, l'écart est d'environ 0,3 à 2 km ; à la campagne, il peut être plus grand. Les distances aux magasins sont donc approximatives.
- **Overpass occupé :** le serveur gratuit d'OpenStreetMap répond parfois avec une erreur (502/504) ou lentement (jusqu'à ~50 s) ; il faut alors réessayer une minute plus tard.
- **Temps :** environ 10 secondes par produit pour la recherche (on respecte la limite de quelques requêtes par seconde d'épiceries.ca).

---

## 6. Tests

La **Partie 3** du notebook contient 6 tests automatiques (sans IA) : lecture des entrées, reconnaissance des chaînes, orthographes, prix unitaires, calcul des options A/B/C comparé à un calcul fait **à la main**, et localisation de `H2X 1Y4` à Montréal. Les étapes avec IA sont vérifiées en lisant les résultats.

---

## 7. Fichiers du projet

```
├── README.md                  ← ce fichier
├── projectInstructions.md     ← contexte complet, décisions et apprentissages (en anglais)
├── EasyGrocery_MVP.ipynb      ← le notebook : les 11 étapes expliquées + tests
├── test_gemini_epiceries.py   ← premier test de connexion épiceries.ca + Gemini
├── easygrocery.py             ← les fonctions (copiées du notebook), utilisées par le site web
├── app.py                     ← le site web Streamlit, en français (4 écrans)
├── .streamlit/config.toml     ← les couleurs du site (vert « marché »)
├── update_stores.py           ← télécharge (à la main) la liste des épiceries du Québec depuis OpenStreetMap
├── data/stores_QC.json        ← cette liste (créée par update_stores.py ; © OpenStreetMap, ODbL)
├── data/geonames_CA.txt       ← position des zones de codes postaux (GeoNames, CC-BY 4.0)
└── EasyGrocery_presentation_equipe.docx ← présentation simple du projet pour l'équipe
```

---

## 8. Sources et crédits

- **Prix :** [épiceries.ca](https://epiceries.ca) — données indicatives, crédit exigé par leurs conditions d'utilisation.
- **Codes postaux :** [GeoNames](https://www.geonames.org), sous licence [CC-BY 4.0](https://creativecommons.org/licenses/by/4.0/) (fichier `data/geonames_CA.txt`).
- **Cartes et magasins :** © les contributeurs d'[OpenStreetMap](https://www.openstreetmap.org/copyright) (Overpass, Folium ; Nominatim en option).
- **IA :** Claude Haiku 5.5 (Anthropic) pour le site web ; Google Gemini pour le notebook ; Groq (gpt-oss-120b) en option.
- EasyGrocery n'est affilié à aucune épicerie.
