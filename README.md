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

- Le code à compléter est marqué `TODO Partie N` (cherchez-le dans votre éditeur).
- La correction de chaque partie sera publiée après la séance sur les tags `solution-partie-1`, `solution-partie-2` et `solution-partie-3`.

## Vérifier son travail

```
python manage.py test expenses.tests.test_partie1
python manage.py test expenses.tests.test_partie2
python manage.py test expenses.tests.test_partie3
python manage.py test expenses.tests.test_bonus     # virements minimisés et N+1
```
