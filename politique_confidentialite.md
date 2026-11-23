*EpicerIA est un projet étudiant de HEC Montréal (cours TECH 60711, automne 2026), sans but commercial. Dernière mise à jour : 23 novembre 2026.*

**Ce que nous recueillons**

- La **zone** de votre code postal : les 3 premiers caractères (ex. « H2X »). Si vous écrivez le code complet, seule la zone est gardée.
- Le **texte de votre liste**, vos choix de l'écran 2, le rayon et le type de trajet.
- Le bouton « 🚩 Signaler un problème » de l'écran 4 est une **démo** : ce que vous y choisissez ou écrivez n'est ni enregistré ni transmis (ni à l'équipe, ni aux épiceries, ni à l'IA). Il reste seulement dans votre session, comme votre liste.
- Rien d'autre : ni compte, ni nom, ni courriel, ni adresse, ni paiement. Si Streamlit vous demande de vous connecter pour ouvrir le site (site privé), c'est Streamlit qui le fait : EpicerIA ne lit ni ne garde votre nom ou votre courriel.

**Pourquoi**

Seulement pour trouver les épiceries proches et comparer les prix de votre liste. Pas de profil, rien n'est vendu.

Si le site montre des publicités, ce sont des **maquettes fictives** (marques et offres inventées) écrites dans notre propre code : aucune régie publicitaire ne reçoit vos données, rien n'est chargé d'un autre site pour elles, et elles ne changent pas selon votre liste.

**Qui reçoit quoi**

- **Streamlit** (Snowflake) héberge le site aux **États-Unis** : ce que vous écrivez passe par ses serveurs, et il voit votre adresse IP, comme tout hébergeur.
- **Anthropic** (IA Claude, **États-Unis**) reçoit le texte de votre liste et les produits trouvés (noms, prix, enseignes), jamais votre code postal. Anthropic peut les garder jusqu'à 30 jours, plus longtemps seulement en cas d'abus de ses règles d'utilisation ou d'obligation légale.
- **épiceries.ca** reçoit les noms des produits à chercher (ex. « lait »), sans votre zone.
- **Economilk** reçoit votre zone et les noms des chaînes, pour trouver les circulaires de la semaine.
- **OpenStreetMap** : votre navigateur charge la carte de l'écran 4 depuis ses serveurs (et des serveurs publics de bibliothèques), qui voient votre adresse IP et la région de la carte. Si un magasin proche n'a pas d'adresse, le site la demande à OpenStreetMap avec la position du magasin, jamais la vôtre.
- La position de votre zone (GeoNames) et la liste des épiceries (OpenStreetMap) sont dans nos propres fichiers : rien n'est envoyé pour cela.

**Combien de temps**

- Votre session (zone, liste, choix) reste dans la mémoire du serveur pendant votre visite. Elle est effacée par « Nouvelle recherche » ou peu après la fermeture de la page.
- Pour aller plus vite et ne pas payer deux fois l'IA, les réponses de l'IA, d'épiceries.ca et d'Economilk sont réutilisées pendant 24 heures. Elles contiennent les mots de votre liste ou votre zone, mais rien qui vous identifie, et restent en mémoire au plus tard jusqu'au redémarrage du site.
- Rien n'est écrit dans un fichier ni dans une base de données.

**Vos choix**

- La zone suffit : vous n'avez pas à écrire votre code postal complet.
- N'écrivez dans votre liste aucun renseignement personnel (nom, santé…) : elle est lue par l'IA. Pas de renseignement personnel non plus dans un signalement.
- Rien n'étant lié à votre nom, nous ne pouvons pas retrouver vos données pour vous les montrer ou les corriger : elles s'effacent d'elles-mêmes.

**Questions**

Écrivez à l'équipe du projet EpicerIA (HEC Montréal). Politiques de nos fournisseurs : [Streamlit](https://streamlit.io/privacy) · [Anthropic](https://www.anthropic.com/legal/privacy) · [OpenStreetMap](https://osmfoundation.org/wiki/Privacy_Policy).
