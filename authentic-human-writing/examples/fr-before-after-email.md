# FR courriel professionnel : avant / après

Mode : réécriture. Genre : `email`. Personnes et projet fictifs.

## Avant

<!-- before:start -->
Objet : Information Importante Concernant Le Comité De Pilotage

Bonjour Claire,

J'espère que ce message vous trouve bien. Je me permets de vous contacter afin de vous informer d'un changement important en termes de planning.

Suite à une réflexion approfondie, il a été décidé de reporter le comité de pilotage du 14 avril au 21 avril. En effet, les chiffres de l'audit ne seront délivrés que le 16 avril, ce qui rend ce report nécessaire, garantissant ainsi des échanges de qualité. Il est important de noter que l'horaire (10 h) et la salle (B204) restent inchangés.

Par ailleurs, afin d'avancer de manière fluide, il serait grandement apprécié que vous puissiez valider l'ordre du jour, en pièce jointe, avant vendredi. En outre, si vous souhaitez ajouter un point pour adresser un sujet particulier, cela fait totalement du sens de me le faire savoir.

Je vous remercie par avance pour votre compréhension. N'hésitez pas à revenir vers moi pour toute question.

Cordialement,
Julien
<!-- before:end -->

## Après

<!-- after:start -->
Objet : Comité de pilotage reporté au 21 avril, ordre du jour à valider

Bonjour Claire,

Le comité de pilotage du 14 avril est reporté au 21. Nous n'aurons les chiffres de l'audit que le 16, et se réunir sans eux n'aurait pas grand intérêt. L'heure et la salle ne changent pas : 10 h, en B204.

Pouvez-vous valider l'ordre du jour ci-joint avant vendredi ? S'il manque un point, dites-le-moi et je l'ajoute.

Merci,
Julien
<!-- after:end -->

## Commentaire

- **La nouvelle d'abord,** dans l'objet et la première phrase.
- **La demande** devient une question directe avec une échéance.
- **Calques et formules retirés :** *vous trouve bien*, *en termes de*, *délivrés*, *adresser un sujet*, *fait du sens*, *n'hésitez pas à*.
- **Gardé :** les trois dates, l'heure, la salle, la pièce jointe, le vendredi. *Vous* du début à la fin.

## Audit

`python3 scripts/style_audit.py examples/fr-before-after-email.md --section both --genre email --lang auto --fr-typo france`

| Metric | before | after |
|---|---|---|
| words | 168 | 81 |
| sentences | 9 | 5 |
| mean sentence length | 17.3 | 12.8 |
| sentence-length CV | 0.39 | 0.34 |
| min-max length | 8-26 | 9-21 |
| paragraph CV | 0.47 | 0.41 |
| transition openers | 3 | 0 |
| trailing participles | 1 | 0 |
| triads | 0 | 1 |
| nominalizations /100w | 3.0 | 0.0 |
| inflated vocabulary | 1 | 0 |
| MATTR-50 | 0.858 | 0.859 |
| phrase/typography hits | 7 | 0 |
| signals | 3 | 0 |

Remaining signals in after: none

Signaux stylistiques, et non verdict de détection. Sous 8 phrases, les signaux de rythme sont désactivés.
