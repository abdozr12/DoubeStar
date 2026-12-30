# FR essai / article de fond : avant / après

Mode : réécriture. Genre : `essay`. La commune et ses chiffres sont fictifs ; ils servent de faits sources.

## Avant

<!-- before:start -->
# Réduire Le Gaspillage Alimentaire: Un Levier Incontournable Pour L'Avenir

Dans un monde en constante évolution, la lutte contre le gaspillage alimentaire est au cœur de tous les enjeux. Force est de constater que les cantines scolaires jouent un rôle crucial dans cette transition. La commune de Saint-Aubin-des-Prés, qui met en avant ses actions de sensibilisation, en est un exemple inspirant, témoignant de l'importance d'une approche collective.

Tout d'abord, il est essentiel de souligner les résultats obtenus. Depuis septembre, les restes des 340 élèves sont pesés chaque jour. Les déchets sont ainsi passés de 118 grammes par plateau en septembre à 74 grammes en juin, soulignant ainsi l'efficacité de la démarche. De plus, plusieurs mesures ont été mises en place, permettant d'optimiser le service en termes de quantités.

Par ailleurs, la corbeille de pain a été déplacée en bout de ligne, après le plat, ce qui représente à lui seul 19 grammes de gain. En outre, deux tailles d'assiette sont proposées, petite faim et grande faim, offrant une expérience plus fluide. Enfin, l'appel du matin est transmis à la cuisine avant la cuisson, garantissant une meilleure anticipation.

Cependant, malgré ces avantages, des défis demeurent. L'achat de la balance et la formation des agents ont coûté 4 200 euros. De plus, les légumes restent l'aliment le plus jeté. Il est donc crucial d'adresser ce problème et de supporter les équipes sur une base quotidienne.

En conclusion, la réduction du gaspillage n'est pas seulement une question de budget, c'est un véritable projet de société. En adoptant une approche basée sur la collaboration, l'innovation et la pédagogie, nous pouvons façonner l'avenir de nos enfants. "Chaque geste compte", et cela fait du sens pour tous.
<!-- before:end -->

## Après

<!-- after:start -->
# Ce que pèse un plateau

À la cantine de Saint-Aubin-des-Prés, on pèse les restes tous les jours depuis septembre. Au début, chaque plateau laissait 118 grammes à la poubelle ; en juin, 74. Pour 340 élèves, cela fait quinze kilos de moins par service.

La commune parle volontiers de sensibilisation. Or près de la moitié de la baisse vient du pain. On a déplacé la corbeille en bout de ligne, après le plat, et cela a suffi pour gagner 19 grammes par plateau. S'y ajoutent deux tailles d'assiette, petite faim ou grande faim, et l'appel du matin, que la cuisine reçoit désormais avant de lancer la cuisson.

Tout cela a un coût. Il a fallu 4 200 euros pour acheter la balance et former les agents, sans compter le temps qu'on passe chaque jour à peser. Quant aux légumes, ils restent ce que les enfants jettent le plus, et ce n'est pas une corbeille mieux placée qui les leur fera manger.

La sensibilisation a peut-être sa part dans l'affaire ; les mesures qu'on peut décrire, elles, relèvent surtout du mobilier et des horaires. C'est plutôt une bonne nouvelle. On déplace une corbeille plus vite qu'on ne change des habitudes.
<!-- after:end -->

## Commentaire

- **Plan.** Le balisage *Tout d'abord / Par ailleurs / Cependant / En conclusion* disparaît ; le texte suit une idée, le pain compte pour près de la moitié du gain.
- **Position.** La commune parle de sensibilisation ; le texte observe que les mesures décrites sont surtout matérielles, avec une réserve (« peut-être »).
- **Calques retirés :** *en termes de*, *adresser ce problème*, *supporter les équipes*, *sur une base quotidienne*, *basée sur*, *fait du sens*.
- **Chiffres dérivés.** 118 − 74 = 44 g ; 44 g × 340 élèves ≈ 15 kg ; 19 / 44 ≈ 43 %.
- **Repéré à la passe 4.** Une première version parlait d'« affiches », absentes de la source, et attribuait le reste du gain aux deux autres mesures, ce que rien n'établit. Les deux ont été corrigés.

## Audit

`python3 scripts/style_audit.py examples/fr-before-after-essay.md --section both --genre essay --lang auto --fr-typo france`

| Metric | before | after |
|---|---|---|
| words | 285 | 201 |
| sentences | 17 | 13 |
| mean sentence length | 16.8 | 15.5 |
| sentence-length CV | 0.33 | 0.5 |
| min-max length | 7-26 | 5-27 |
| paragraph CV | 0.1 | 0.23 |
| transition openers | 8 | 0 |
| trailing participles | 5 | 0 |
| triads | 2 | 2 |
| nominalizations /100w | 6.0 | 1.5 |
| inflated vocabulary | 8 | 0 |
| MATTR-50 | 0.825 | 0.868 |
| phrase/typography hits | 23 | 0 |
| signals | 6 | 1 |

Remaining signals in after: uniform_paragraphs - paragraph-length CV 0.23

Signaux stylistiques, et non verdict de détection. Sous 8 phrases, les signaux de rythme sont désactivés.
