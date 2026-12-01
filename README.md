# Atelier Django — TP « Les bons comptes »

Dépôt du TP de l'atelier Django (Infrastructures & Frameworks, Master 2 MIAGE).
Le sujet complet est dans **[SUJET_TP.md](SUJET_TP.md)**.

## Démarrage rapide

Prérequis : Python 3.12 ou plus, et Git.

```
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Puis ouvrir http://127.0.0.1:8000 et se connecter avec `demo` / `motdepasse123`
(autres comptes : `alice`, `bob`, `carol`, même mot de passe).

## Organisation du dépôt

| Branche ou tag | Contenu |
| --- | --- |
| `main` | Version de départ, avec des `# TODO Partie X.Y` à compléter |
| `solution-partie-1` | Correction de la partie 1 (modèle, migrations, admin) |
| `solution-partie-2` | Correction des parties 1 et 2 (vues, templates, formulaires, auth) |
| `solution-partie-3` / `solution` | Correction complète (ORM, API REST, N+1 et bonus des virements) |

Voir la correction d'une partie : `git diff main solution-partie-1`.

## Vérifier son travail

```
python manage.py test expenses.tests.test_partie1
python manage.py test expenses.tests.test_partie2
python manage.py test expenses.tests.test_partie3
python manage.py test expenses.tests.test_bonus     # virements minimisés et N+1
```

## Pour les animateurs

- **Correction en direct** : partir de `main` et refaire la partie en live coding, ou faire `git checkout solution-partie-N` si le temps manque.
- **Repartir de zéro** : supprimer `db.sqlite3`, puis relancer `migrate` et `seed`.
- **Think HUGE** : `python manage.py seed --huge 5000` crée un porte-monnaie de 5 000 dépenses. Le compteur de requêtes SQL en bas de page (actif seulement en `DEBUG`) rend le N+1 visible.

### Message à envoyer avant la séance

> Bonjour à tous,
>
> Pour l'atelier Django, merci d'arriver avec un poste prêt :
>
> 1. Installez **Python 3.12 ou plus** (https://www.python.org/downloads/) et **Git**.
> 2. Clonez le dépôt : `git clone https://github.com/TokySandratra/atelier-django-tp.git atelier-django-tp`
> 3. Suivez la section « Démarrage rapide » du README jusqu'à `runserver`.
> 4. Vérifiez que vous pouvez vous connecter sur http://127.0.0.1:8000 avec `demo` / `motdepasse123`.
>
> Aucune base de données à installer (SQLite). En cas de souci, écrivez-nous avant la séance.
