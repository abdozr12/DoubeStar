# FR documentation technique : avant / après

Mode : réécriture. Genre : `technical`. L'API est fictive ; le comportement d'`ETag` et de `304` est celui de HTTP.

## Avant

<!-- before:start -->
# Comprendre La Mise En Cache Avec ETag: Guide Complet

Dans le paysage numérique actuel, la performance est un élément clé de toute API moderne. Il est important de noter que la mise en cache joue un rôle essentiel dans l'optimisation des échanges. Dans ce guide, nous allons plonger dans le fonctionnement de l'en-tête `ETag`.

Tout d'abord, un en-tête `ETag` est renvoyé par l'API avec chaque réponse à `GET /catalogue`, permettant d'identifier la version du contenu. Ensuite, cette valeur doit être sauvegardée par le client, puis renvoyée dans l'en-tête `If-None-Match`, garantissant une communication fluide. Si le catalogue n'a pas été modifié, un code `304 Not Modified` est retourné sans corps, offrant ainsi un gain significatif en termes de bande passante. Dans le cas contraire, un code `200` est retourné avec le nouveau contenu et un nouvel `ETag`.

Par ailleurs, il est crucial de comprendre que la requête conditionnelle évite non seulement le transfert, mais aussi la surcharge du client. Cependant, un aller-retour réseau est toujours effectué. De plus, l'API retourne `Cache-Control: max-age=60`, ce qui signifie que la réponse peut être réutilisée pendant 60 secondes sans aucun appel.

En conclusion, `ETag` est un outil incontournable basé sur les standards HTTP. En prenant avantage de cette fonctionnalité robuste, vous pourrez définitivement optimiser vos applications. N'hésitez pas à l'adopter!
<!-- before:end -->

## Après

<!-- after:start -->
# Ne pas retélécharger un catalogue inchangé

Chaque réponse à `GET /catalogue` contient un en-tête `ETag`, qui identifie la version que vous venez de recevoir. Conservez-le avec le contenu.

Au prochain appel, renvoyez cette valeur dans `If-None-Match` :

```http
GET /catalogue HTTP/1.1
If-None-Match: "v42"
```

Si le catalogue n'a pas bougé, le serveur répond `304 Not Modified`, sans corps : gardez votre copie. Sinon, vous recevez un `200` avec le nouveau contenu et un nouvel `ETag`, qui remplace l'ancien.

Un `304` économise le transfert, pas l'aller-retour. Pour supprimer aussi ce dernier, tenez compte de `Cache-Control: max-age=60`, que l'API envoie également : pendant soixante secondes, votre copie est réputée à jour et il est inutile d'appeler. Passé ce délai, faites une requête conditionnelle.
<!-- after:end -->

## Commentaire

- **Voix.** *Est renvoyé, doit être sauvegardée, est retourné* : le lecteur et le serveur redeviennent sujets.
- **Titre.** Une tâche, en casse française, au lieu d'un « Guide Complet ».
- **Idée mise en valeur.** Un `304` économise le transfert, pas l'aller-retour : le brouillon la noyait.
- **Calques retirés :** *en termes de*, *basé sur*, *en prenant avantage de*, *définitivement*.
- **Ajout.** L'extrait HTTP et la valeur `"v42"` servent d'illustration ; ils ne viennent pas du brouillon.

## Audit

`python3 scripts/style_audit.py examples/fr-before-after-technical.md --section both --genre technical --lang auto --fr-typo france`

| Metric | before | after |
|---|---|---|
| words | 212 | 106 |
| sentences | 13 | 8 |
| mean sentence length | 16.3 | 13.2 |
| sentence-length CV | 0.35 | 0.57 |
| min-max length | 6-25 | 4-29 |
| paragraph CV | 0.36 | 0.51 |
| transition openers | 6 | 0 |
| trailing participles | 3 | 0 |
| triads | 0 | 0 |
| nominalizations /100w | 4.2 | 0.9 |
| inflated vocabulary | 6 | 0 |
| MATTR-50 | 0.862 | 0.853 |
| phrase/typography hits | 18 | 0 |
| signals | 3 | 0 |

Remaining signals in after: none

Signaux stylistiques, et non verdict de détection. Sous 8 phrases, les signaux de rythme sont désactivés.
