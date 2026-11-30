# Football Analytics — Big Data Framework

**De la donnée brute à l'analyse de l'efficacité offensive et des styles de jeu.**

Projet en binôme du cours Big Data Framework — ECE, automne 2026.

## Équipe

| Membre | GitHub |
| --- | --- |
| Yanis KEDJEM | [yanisece](https://github.com/yanisece) |
| Martin CUZIAT | [martin-cuz](https://github.com/martin-cuz) |

## Objectif et état du projet

Construire un pipeline de données reproductible permettant de comparer les performances offensives des joueurs et les styles de jeu des équipes à partir d'événements de football.

**Sujet choisi : football. Phase actuelle : cadrage.** Les traitements, tests et visualisations décrits ci-dessous sont prévus et ne sont pas encore implémentés.

Référence : [dépôt du cours](https://github.com/adaltas/ece-bigdata-2026-fall).
La conformité du périmètre et des livrables reste à vérifier avec l'énoncé du projet final.

## Périmètre initial

- Une compétition et une saison ou édition disponibles dans les données ouvertes StatsBomb.
- Deux axes : **efficacité offensive** et **styles de passes**.
- Cinq questions métier, trois tables Gold et quatre visualisations.
- Le choix de la compétition et le volume traité seront documentés après inspection des données.
- La prédiction des résultats est une extension éventuelle, hors du périmètre initial.

## Questions métier

1. Quels joueurs et équipes produisent le plus de tirs et de buts ?
2. Quels joueurs et équipes présentent les meilleurs taux de conversion des tirs ?
3. Comment les buts marqués se comparent-ils aux expected goals (xG) fournis dans les événements de tirs ?
4. Quelles équipes privilégient les passes courtes, longues ou progressant vers le but adverse ?
5. Comment les tirs et les passes se répartissent-ils par zone du terrain et par tranche de match ?

Les seuils de longueur des passes, la définition d'une passe vers l'avant et les règles de comptage des tirs, penalties et buts contre son camp seront explicités avant les calculs. Les comparaisons préciseront les effectifs et le nombre de matchs pour éviter les classements trompeurs sur de petits échantillons. Les minutes jouées ne seront pas déduites du seul nombre d'événements.

## Source des données

[StatsBomb Open Data](https://github.com/hudl/open-data) fournit des fichiers JSON pour certaines compétitions et saisons :

- compétitions et saisons ;
- matchs ;
- compositions et joueurs ;
- événements par match : passes, tirs et autres actions.

Les xG sont ceux fournis par StatsBomb ; aucun modèle de xG ne sera entraîné dans le périmètre initial. La couverture et les champs réellement disponibles seront vérifiés à l'ingestion.

Avant publication des analyses, vérifier les [conditions d'utilisation](https://github.com/hudl/open-data#terms--conditions) et la licence du dépôt. Les résultats publiés citeront StatsBomb et utiliseront son logo conformément aux indications du fournisseur. Les fichiers sources ne seront pas ajoutés au dépôt Git.

## Architecture prévue

**JSON StatsBomb → Bronze S3 → Silver Spark / Iceberg → Gold SQL / Trino → visualisations**

| Couche | Traitements prévus | Sorties |
| --- | --- | --- |
| Bronze | Télécharger les JSON sans les modifier ; tracer la source, le match, la date d'ingestion et la version de la source | Fichiers bruts et manifeste d'ingestion |
| Silver | Déplier les JSON, typer les colonnes, normaliser les références et contrôler la qualité | Tables matchs, équipes, joueurs, participations et événements |
| Gold | Agréger les métriques métier et vérifier leur cohérence avec Silver | Indicateurs par joueur/match, équipe/match et équipe/compétition |

### Outils envisagés

- **Python et uv** : ingestion, configuration et gestion des dépendances.
- **S3** : stockage des fichiers et des tables.
- **PySpark** : transformations et normalisation des événements.
- **Apache Iceberg et Polaris** : tables analytiques et catalogue.
- **Trino / SQL** : calcul et interrogation des indicateurs Gold.
- **Git / GitHub** : versionnement, revue et collaboration.

Les versions, prérequis et outils de visualisation seront fixés pendant l'implémentation selon l'environnement disponible. dbt ou Apache Hop ne seront ajoutés que si les consignes ou le besoin le justifient.

## Tables Gold prévues

| Table | Granularité | Exemples d'indicateurs |
| --- | --- | --- |
| `gold_player_match` | Un joueur dans un match | Tirs, buts, xG, passes tentées et réussies |
| `gold_team_match` | Une équipe dans un match | Tirs, buts, xG, conversion, réussite et longueur des passes |
| `gold_team_competition` | Une équipe dans une compétition et une saison | Matchs joués, cumuls et moyennes par match |

Les classements de joueurs sur la compétition seront obtenus par agrégation de `gold_player_match`. Les taux seront calculés à partir des numérateurs et dénominateurs agrégés, avec gestion des divisions par zéro.

## Contrôles de qualité prévus

- Unicité des identifiants de match et d'événement ; ingestion répétable sans doublons.
- Présence des clés et intégrité des relations match / équipe / joueur lorsque ces références sont applicables.
- Distinction entre champ absent, valeur inconnue et champ non applicable au type d'événement.
- Validation des coordonnées et des valeurs numériques selon la documentation de la source.
- Rapprochement des buts calculés et des scores des matchs en explicitant les cas particuliers.
- Cohérence des totaux entre Silver et Gold.
- Journalisation des rejets et des volumes entrants / sortants.

## Visualisations prévues

1. Classement des buteurs avec leur nombre de matchs.
2. Comparaison des buts et xG par joueur ou équipe.
3. Carte des positions de tirs.
4. Comparaison des styles de passes des équipes.

## Organisation du binôme — proposition

| Membre | Responsabilités proposées |
| --- | --- |
| Yanis | Ingestion, stockage Bronze et transformations Spark Silver |
| Martin | Tables Gold, requêtes SQL et visualisations |
| Ensemble | Architecture, contrôles de qualité, revues, documentation et présentation |

La répartition sera ajustée entre les deux membres. Le travail se fera sur des branches dédiées avec revue avant intégration dans `main`.

## Étapes et livrables prévus

- [x] Créer le dépôt public et renseigner les deux membres.
- [x] Choisir le thème football et documenter le périmètre proposé.
- [ ] Référencer l'énoncé et confirmer les critères d'évaluation.
- [ ] Choisir la compétition, vérifier les droits d'utilisation et inventorier les données.
- [ ] Implémenter et vérifier Bronze.
- [ ] Construire Silver et les contrôles de qualité.
- [ ] Construire les trois tables Gold et les requêtes d'analyse.
- [ ] Produire les quatre visualisations et interpréter les résultats.
- [ ] Documenter les commandes, versions, limites et contributions.
- [ ] Vérifier la reproductibilité et préparer la présentation.

Le rendu visé comprend le code, la configuration sans secrets, les instructions d'exécution, les contrôles de qualité et un compte rendu des résultats. Les modalités définitives dépendront de l'énoncé.

## Exécution

Aucun pipeline n'est encore disponible. Les commandes d'installation et d'exécution seront ajoutées avec la première implémentation et vérifiées avant d'être présentées comme fonctionnelles.

Les mots de passe, clés S3/AWS et jetons restent hors du dépôt. Les données volumineuses et sorties générées sont exclues de Git par le fichier `.gitignore`.
