# Football Analytics — Big Data Framework

**From raw data to the analysis of attacking efficiency and playing styles.**

Three-person project for the Big Data Framework course — ECE, Fall 2026.

## Team

| Member | GitHub |
| --- | --- |
| Yanis KEDJEM | [yanisece](https://github.com/yanisece) |
| Martin CUZIAT | [martin-cuz](https://github.com/martin-cuz) |
| Illan SEGHIR | [illanSEGHIReduece](https://github.com/illanSEGHIReduece) |

## Objective and project status

Build a reproducible data pipeline to compare players' attacking performance and teams' playing styles using football event data.

**Selected topic: football. Current phase: project scoping.** The pipelines, tests and visualizations described below are planned and have not been implemented yet.

Reference: [course repository](https://github.com/adaltas/ece-bigdata-2026-fall).
The scope and deliverables still need to be checked against the final project assignment.

## Initial scope

- One competition and one season or tournament edition available in StatsBomb Open Data.
- Two areas of analysis: **attacking efficiency** and **passing styles**.
- Five analytical questions, three Gold tables and four visualizations.
- The competition and data volume will be documented after inspecting the available data.
- Match outcome prediction is a possible extension, outside the initial scope.

## Analytical questions

1. Which players and teams produce the most shots and goals?
2. Which players and teams have the highest shot conversion rates?
3. How do goals scored compare with the expected goals (xG) provided in shot events?
4. Which teams favor short passes, long passes or passes progressing toward the opposition goal?
5. How are shots and passes distributed across pitch areas and match time intervals?

Pass length thresholds, the definition of a forward pass and counting rules for shots, penalties and own goals will be documented before computing the metrics. Comparisons will report sample sizes and match counts to avoid misleading rankings based on small samples. Playing time will not be inferred solely from the number of events.

## Data source

[StatsBomb Open Data](https://github.com/hudl/open-data) provides JSON files for selected competitions and seasons:

- competitions and seasons;
- matches;
- lineups and players;
- match events, including passes, shots and other actions.

The project will use xG values supplied by StatsBomb; training an xG model is outside the initial scope. Data coverage and available fields will be verified during ingestion.

Before publishing any analysis, review the [terms and conditions](https://github.com/hudl/open-data#terms--conditions) and the repository license. Published results will credit StatsBomb and use its logo as required by the provider. Source data files will not be committed to Git.

## Planned architecture

**StatsBomb JSON → S3 Bronze → Spark / Iceberg Silver → SQL / Trino Gold → visualizations**

| Layer | Planned processing | Outputs |
| --- | --- | --- |
| Bronze | Download unchanged JSON files; record the source, match, ingestion date and source version | Raw files and ingestion manifest |
| Silver | Flatten JSON, assign column types, normalize references and check data quality | Match, team, player, player participation and event tables |
| Gold | Aggregate analytical metrics and check consistency with Silver | Metrics by player/match, team/match and team/competition |

### Proposed tools

- **Python and uv**: ingestion, configuration and dependency management.
- **S3**: file and table storage.
- **PySpark**: transformations and event normalization.
- **Apache Iceberg and Polaris**: analytical tables and catalog.
- **Trino / SQL**: Gold metric computation and querying.
- **Git / GitHub**: version control, reviews and collaboration.

Versions, prerequisites and visualization tools will be selected during implementation based on the available environment. dbt or Apache Hop will only be added if justified by the assignment or project requirements.

## Planned Gold tables

| Table | Grain | Example metrics |
| --- | --- | --- |
| `gold_player_match` | One player in one match | Shots, goals, xG, attempted and completed passes |
| `gold_team_match` | One team in one match | Shots, goals, xG, shot conversion, pass completion and pass length |
| `gold_team_competition` | One team in one competition and season | Matches played, totals and per-match averages |

Competition-wide player rankings will be computed by aggregating `gold_player_match`. Rates will be calculated from aggregated numerators and denominators, with division-by-zero handling.

## Planned data quality checks

- Unique match and event identifiers; repeatable ingestion without duplicates.
- Required keys and valid match / team / player relationships wherever those references apply.
- Distinguish missing fields, unknown values and fields that do not apply to a given event type.
- Validate coordinates and numeric values against the source documentation.
- Reconcile computed goals with match scores, documenting special cases.
- Consistent totals between Silver and Gold.
- Log rejected records and input / output record counts.

## Planned visualizations

1. Goalscorer rankings with match counts.
2. Goals versus xG by player or team.
3. Shot location map.
4. Comparison of team passing styles.

## Proposed division of work

| Member | Proposed responsibilities |
| --- | --- |
| Yanis | Ingestion, Bronze storage and Spark Silver transformations |
| Martin | Gold tables, SQL queries and metric validation |
| Illan | Visualizations, analytical reporting and end-to-end reproducibility checks |
| All three members | Architecture, data quality checks, reviews, documentation and presentation |

The division of work will be adjusted jointly. Development will use dedicated branches, with review before merging into `main`.

## Planned milestones and deliverables

- [x] Create the public repository and identify all three team members.
- [x] Select football as the topic and document the proposed scope.
- [ ] Reference the assignment and confirm the assessment criteria.
- [ ] Select the competition, check usage rights and inventory the data.
- [ ] Implement and validate Bronze.
- [ ] Build Silver and its data quality checks.
- [ ] Build the three Gold tables and analytical queries.
- [ ] Produce the four visualizations and interpret the results.
- [ ] Document commands, versions, limitations and contributions.
- [ ] Verify reproducibility and prepare the presentation.

The intended submission includes code, configuration without secrets, execution instructions, data quality checks and a report of the results. Final submission requirements will depend on the assignment.

## Running the project

No pipeline is available yet. Installation and execution commands will be added with the first implementation and verified before being presented as functional.

Passwords, S3/AWS keys and tokens must remain outside the repository. Large datasets and generated outputs are excluded from Git through `.gitignore`.
