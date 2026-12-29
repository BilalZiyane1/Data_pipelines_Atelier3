# Atelier 3 — Pipeline de transformation

Ce projet transforme la couche propre de l'Atelier 2 en indicateurs
macroéconomiques publiés. Il lit `clean.duckdb` à travers les vues
`interface_observations` et `interface_batches`, puis écrit les résultats dans
`var/indicators.duckdb`.

Le pipeline est déclaré dans `models.toml` et `models/*.sql`. Il ordonne les
étapes selon leurs dépendances, applique leur matérialisation, propage les
changements de données ou de règles, contrôle les résultats, puis publie les
tables ensemble. Les lignes calculées conservent aussi leur version de code et
leurs lots sources pour le lignage.

## Prérequis et emplacement

Les trois ateliers doivent rester dans la disposition attendue par
`transform.toml` et `chaine.py` :

```text
data pipelines/
├── Atelier1/atelier1_fourni/atelier1/
├── Atelier2/atelier2_fourni/atelier2/
└── Atelier3/atelier3_fourni/atelier3/   # ce projet
```

L'Atelier 2 doit avoir une base `var/clean.duckdb` préparée et publier ses deux
vues d'interface. Le point de départ indiqué par le TP est de 32 lots publiés
et 1 647 observations ; ces nombres évoluent après de nouvelles ingestions.

Depuis le dossier de ce projet, activez l'environnement Python de l'Atelier 1
(Python, DuckDB et pandas sont partagés entre les ateliers) :

```bash
source ../../../Atelier1/atelier1_fourni/atelier1/.venv/bin/activate
```

Si les dépendances ne sont pas installées dans cet environnement :

```bash
python -m pip install -r ../../../Atelier1/atelier1_fourni/atelier1/requirements.txt
```

Les chemins des bases se trouvent dans `transform.toml`. Adaptez-les ainsi que
les chemins de `chaine.py` si vous déplacez les dossiers.

## Démarrer le serveur de sources

L'ingestion de l'Atelier 1 utilise son serveur local. Démarrez-le dans un
terminal séparé et laissez-le tourner :

```bash
cd ../../../Atelier1/atelier1_fourni/atelier1
source .venv/bin/activate
python serveur/serveur.py
```

## Exécuter le pipeline

Lancez les commandes depuis le dossier de l'Atelier 3.

### Mise à jour incrémentale

```bash
python transform.py
```

Le pipeline détecte les lots nouveaux ou modifiés de l'Atelier 2 et recalcule
les étapes concernées. Pour afficher les lots en attente et les modèles calculés
avec une ancienne version du code, sans lancer de calcul :

```bash
python transform.py --etat
```

### Recalcul complet

À utiliser notamment après l'ajout ou le retrait de colonnes dans les modèles :

```bash
python transform.py --full --date 2026-12-18
```

### Rejeu ciblé

Rejouer une période et le modèle indiqué avec ses dépendances en aval :

```bash
python transform.py --replay --model prix_annuels \
  --from 2025-01-01 --to 2025-12-31 --date 2026-12-18
```

Sans `--from` et `--to`, le rejeu porte sur toute la période connue. Un rejeu ne
marque pas les lots amont comme déjà traités.

## Interroger les données

`requete.py` exécute une requête SQL sur la base des indicateurs. Les résultats
publiés sont dans le schéma `publie`; l'Atelier 2 est attaché en lecture seule
sous le nom `amont`.

```bash
python requete.py "SELECT * FROM publie.change_mensuel WHERE devise = 'USD' ORDER BY mois"
python requete.py "SELECT batch_id, series_id, period, value, rule FROM amont.warnings WHERE series_id = 'FX_USD_MAD'"
```

Pour consulter l'origine d'un indicateur publié :

```bash
python lignage.py change_mensuel "devise = 'USD' AND mois = DATE '2026-12-01'"
```

## Vérifier les résultats

`verifier.py` compare les tables publiées avec un recalcul complet :

```bash
python verifier.py
```

Le résultat attendu est `Incrémental = recalcul complet`. Le script crée ou
remplace `var/temoin.duckdb` pour effectuer cette comparaison.

## Lancer les trois ateliers

Avec le serveur de sources démarré, cette commande enchaîne l'ingestion, la
préparation, la transformation et la vérification :

```bash
python chaine.py --from 2026-12-18 --to 2026-12-22
```

La chaîne lance `prepare.py` sans filtre de lot : elle prépare tous les lots
chargés et en attente dans l'Atelier 2. Pour laisser volontairement un lot en
attente, exécutez les étapes manuellement et sélectionnez les lots avec
`prepare.py --batch <identifiant>`.

## Fichiers principaux

| Chemin | Rôle |
| --- | --- |
| `transform.toml` | Chemins des bases d'entrée et de sortie |
| `contract.toml` | Schéma attendu pour les interfaces amont |
| `models.toml` | Dépendances et matérialisations des modèles |
| `models/*.sql` | Requêtes des étapes de transformation |
| `pipeline/` | Contrat, graphe, calcul, état, publication et lignage |
| `reference/` | Référentiels du panier et libellés |
| `var/indicators.duckdb` | Base locale de travail et de publication |
