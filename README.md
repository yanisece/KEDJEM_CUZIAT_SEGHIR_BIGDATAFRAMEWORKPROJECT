# Big Data Framework — Projet en binôme

Projet du cours **Big Data Framework — ECE, automne 2026**.

## Équipe

| Membre | GitHub |
| --- | --- |
| Yanis KEDJEM | [yanisece](https://github.com/yanisece) |
| Martin CUZIAT | [martin-cuz](https://github.com/martin-cuz) |

## État du projet

**Initialisation du dépôt.** Le sujet, les données et le périmètre restent à choisir. Aucun pipeline ni résultat n'est encore implémenté.

Référence pédagogique : [dépôt du cours](https://github.com/adaltas/ece-bigdata-2026-fall).
Les consignes spécifiques du projet final doivent être ajoutées ou référencées avant de figer les livrables.

## Sujets proposés — choix à confirmer

| Sujet | Question étudiée | Données publiques | Périmètre initial proposé |
| --- | --- | --- | --- |
| Mobilité : taxis de New York | Quelles zones et plages horaires concentrent les trajets, les revenus et les durées élevées ? | [NYC TLC — trajets et zones](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) | Taxis jaunes, un à trois mois |
| Immobilier en France | Comment évoluent les prix au m² et les volumes de ventes selon la commune et le type de bien ? | [DGFiP — demandes de valeurs foncières](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres) | Un département et une année, puis extension |
| Carburants en France | Comment varient les prix selon la station, le carburant, le territoire et la date ? | [Prix des carburants — Open Data](https://www.prix-carburants.gouv.fr/rubrique/opendata/) | Historique sur une période fixée |

Ces pistes permettent de réutiliser les notions du cours. Elles ne constituent pas des sujets approuvés par l'enseignant.

## Architecture envisagée

1. **Bronze** : conserver les fichiers sources et tracer la date d'ingestion.
2. **Silver** : typer, nettoyer, dédupliquer et contrôler la qualité des données.
3. **Gold** : produire les agrégations et indicateurs répondant aux questions métier.

Selon le sujet et les consignes : Python / SQL, stockage S3, Spark, Iceberg, Polaris et Trino. dbt ou Apache Hop pourront être retenus si utiles au périmètre.
La sélection des outils reste à confirmer ; cette liste ne décrit pas une implémentation existante.

## Informations à compléter

- [x] Créer le dépôt public et identifier le binôme.
- [x] Renseigner le compte GitHub de Martin.
- [ ] Référencer l'énoncé et les critères d'évaluation du projet.
- [ ] Choisir le sujet, les questions métier et les indicateurs.
- [ ] Fixer les sources, leur licence, la période et le volume des données.
- [ ] Documenter l'architecture et les outils effectivement utilisés.
- [ ] Répartir le travail entre les deux membres.
- [ ] Ajouter les commandes d'installation et d'exécution reproductibles.
- [ ] Ajouter les contrôles de qualité, résultats et limites.
- [ ] Vérifier le rendu et les modalités de remise demandées par l'enseignant.

## Travail en binôme

Le code sera développé sur des branches dédiées puis relu avant intégration dans `main`.
Les responsabilités et les contributions seront documentées au fur et à mesure.

## Exécution

Aucune commande de traitement n'est disponible à ce stade. Les prérequis et instructions seront ajoutés avec la première implémentation.

Les mots de passe, clés AWS/S3 et jetons doivent rester hors du dépôt.
