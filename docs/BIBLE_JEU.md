# BLACK CASE — Inventory Protocol — Bible du jeu

Version documentaire 1.0 · 13 décembre 2026.

> Cette bible consolide le concept et les règles décrits par les sources citées. Une fonction documentée n’est pas une nouvelle validation en jeu. Les pistes ajoutées pour la production sont signalées comme propositions ou critères.

## 1. Concept de référence

Le jeu transforme le rangement d’une mallette de survival horror en activité tactique complète. Le joueur dispose d’un espace limité et d’objets qui ont une forme, une orientation et un usage. Il déplace, tourne, charge et combine pour préparer un contrat réalisable, plutôt que pour remplir simplement chaque case. [S1]

Le dépôt provient d’une archive utilisateur rattachée à une conversation du projet. Ce document consolide le concept visible dans cette source et ses évolutions publiées ; les nouvelles règles proposées sont identifiées. Il conserve l’identité indépendante BLACK CASE et ne transforme pas le jeu en adaptation d’une franchise. [S2]

Les échanges retrouvés de septembre 2026 demandent une finition visuelle poussée, la correction des éléments mal placés et la poursuite du contenu. Ils mentionnent une livraison historique « Sovereign Protocol » plus étendue que les douze contrats actuellement documentés. Les protocoles, modes et visuels de cette archive doivent être comparés au dépôt avant restauration ; leurs volumes ne sont pas additionnés silencieusement au jeu courant. Les systèmes d’inventaire d’un autre projet, The Interview, restent hors de cette bible.

## 2. Expérience et piliers

**Optimiser sans perdre le sens des objets.** Une arme chargée, un soin disponible et une plante à combiner occupent chacun une place dans la décision.

**Comprendre avant de valider.** Rotation, collision, limites et objectifs doivent produire un résultat prévisible. Un refus de placement explique sa cause.

**Essayer sans être puni par l’interface.** L’annulation permet de comparer des organisations. La réinitialisation demande une confirmation.

**Accomplir un contrat.** La géométrie sert des contraintes progressives de campagne et une évaluation finale lisible.

## 3. Boucle principale

Le joueur lit un contrat, examine le contenu disponible dans le coffre, choisit les objets à emporter, teste une organisation dans la mallette, réalise les préparations utiles, vérifie les objectifs et termine le contrat. Le résultat alimente la progression de campagne et les records. Le contrat suivant introduit une contrainte ou une combinaison différente.

Les douze contrats sont le parcours pédagogique. Les contrats aléatoires utilisent une graine affichée, permettant de rejouer le même problème. Le bac à sable permet d’explorer les outils sans ajouter artificiellement une pression narrative. [S1]

## 4. Système spatial

Les deux grilles représentent la mallette active et le coffre. Chaque objet conserve son identité, sa position et sa rotation à 90°. Un placement n’est valide que si son emprise est dans la grille et ne chevauche pas un autre objet. Le transfert doit retirer l’objet de sa source et l’ajouter une seule fois à sa destination.

La lisibilité de l’emprise est prioritaire sur les effets de déplacement. Au clavier, le joueur doit pouvoir sélectionner, faire pivoter et déplacer d’une case. Au tactile, la taille et la précision des cibles ne doivent pas rendre un problème géométrique plus difficile que son équivalent souris.

## 5. Objets et préparations

| Famille d’action | Rôle |
|---|---|
| Charger une arme | Convertir des ressources compatibles en préparation utile |
| Consommer un soin | Répondre à un besoin sans conserver un objet fictif |
| Combiner les plantes | Transformer des objets selon une recette valide |
| Monter un accessoire | Préparer un équipement compatible |
| Transférer au coffre | Libérer la mallette sans supprimer l’objet |
| Rangement automatique | Fournir une aide bornée et vérifiable |

Les compatibilités et les recettes appartiennent aux règles du jeu. Une proposition de nouvel objet devra définir son emprise, son usage, ses compatibilités, son intérêt tactique et son effet sur la difficulté d’un contrat.

## 6. Campagne, score et rejouabilité

Le score versionné et le rang évaluent une solution avec les règles du contrat. Les critères doivent être visibles avant la validation et expliqués après. La progression ne régresse pas lorsque le joueur refait un contrat pour améliorer son résultat.

La campagne terminée reste un état durable. Un contrat généré ne doit pas être déclaré réalisable uniquement parce qu’il contient assez de cases : les formes, rotations et contraintes d’usage doivent aussi autoriser une solution.

**Proposition de progression pédagogique :** introduire d’abord rotation et transfert, puis gestion de plusieurs formes, préparations d’objets, objectifs simultanés et enfin optimisation. Cette séquence sert à relire les douze contrats existants, sans les renuméroter ni prétendre qu’un nouvel ordre a été implémenté.

## 7. Interface et retour joueur

L’écran privilégie le contrat, les deux espaces et l’objet sélectionné. Les commandes contextuelles évitent de mélanger rotation, utilisation et confirmation. Une fenêtre fermée restitue le focus au contrôle qui l’a ouverte.

Les sons procéduraux doivent distinguer placement réussi, refus, combinaison et fin de contrat. La couleur seule ne peut exprimer un chevauchement. Les variantes sonores et visuelles restent une présentation ; elles ne modifient ni le temps compté ni les compteurs d’action.

## 8. Sauvegarde et annulation

La reprise conserve positions, rotations, santé, temps, compteurs, sélection et historique d’annulation. Le joueur reprend le même puzzle. Une annulation restaure un état complet compatible avec les objets déjà transformés : elle ne peut créer un soin gratuit ni dupliquer les munitions.

Les records, la progression de campagne et l’état actif sont distincts. Un import ou une réinitialisation ne doit pas écraser une campagne sans décision explicite. Le mode hors ligne conserve ces règles.

## 9. Direction de production

La mallette doit conserver une matérialité sobre : silhouettes d’objets reconnaissables, contours nets, contrastes utiles et animations courtes. L’identité et les ressources sont originales. La bible ne prescrit pas de nouveaux personnages, d’intrigue ou de systèmes de combat absents du concept retrouvé.

| Priorité | Résultat attendu |
|---|---|
| P0 | Les douze contrats se terminent avec une solution valide |
| P0 | Annulation et reprise conservent exactement l’état |
| P1 | Les objectifs expliquent le score et les raisons de refus |
| P1 | Les trois périphériques permettent les mêmes opérations |
| P2 | Nouvelles familles d’objets après contrôle de leurs usages |

## 10. Critères d’acceptation

Une nouvelle mécanique doit être démontrée dans un contrat simple, combinée à une règle existante et testée avec sauvegarde puis annulation. Un nouveau contrat doit avoir une solution connue et produire un résultat stable avec sa graine. Les contrôles documentaires de cette bible ne remplacent pas ces essais de gameplay.

## Sources

- **[S1]** [README](https://github.com/darknigthmare/black-case-inventory-protocol/blob/main/README.md), règles et contenu publiés.
- **[S2]** [Provenance de la source](https://github.com/darknigthmare/black-case-inventory-protocol/blob/main/SOURCE_PROVENANCE.md), archive utilisateur et conversation du projet.
