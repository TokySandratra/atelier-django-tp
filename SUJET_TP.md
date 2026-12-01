# TP Django — Les bons comptes

## L'idée du TP

On vous donne une application **presque terminée** : connexion, porte-monnaies, membres et pages HTML existent déjà. Il manque **les dépenses**.

Vous n'aurez que quelques lignes à écrire par partie. Le but n'est pas d'apprendre la syntaxe par cœur (la [documentation de Django](https://docs.djangoproject.com/fr/stable/) est là pour ça), mais de **comprendre ce que fait Django pour vous**, et donc **pourquoi on le choisit**.

Chaque partie suit le même rythme :

- 🛠️ **Faire** : écrire le petit morceau qui manque (cherchez `TODO Partie N` dans le code) ;
- 🔍 **Observer** : regarder ce que Django a produit, casser quelque chose exprès, comparer ;
- 💡 **À retenir** : ce qu'il faut avoir compris.

| | Thème | Durée |
|---|---|---|
| Partie 1 | Le modèle : une classe Python devient une table et un back-office | 40 min |
| Partie 2 | Une page : URL, vue, formulaire, template | 40 min |
| Partie 3 | Faire travailler la base, et ouvrir une API | 40 min |

## Démarrage

Prérequis : Python 3.12 ou plus, et Git.

```bash
git clone https://github.com/TokySandratra/atelier-django-tp.git atelier-django-tp
cd atelier-django-tp
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Ouvrez http://127.0.0.1:8000 et connectez-vous avec **`demo` / `motdepasse123`**. Les porte-monnaies sont là, mais sans dépenses.

En bas de chaque page, un compteur indique **combien de requêtes SQL** la page a exécutées. Gardez-le à l'œil, il servira en partie 3.

---

## Partie 1 — Le modèle fait (presque) tout

**L'idée :** avec Django, on décrit ses données **une seule fois**, en Python. La table, la migration, la validation et même le back-office en découlent.

### 🛠️ Faire

1. Dans `expenses/models.py`, il manque deux champs à la dépense :
   - `amount` : un montant en euros, avec 2 décimales, au minimum 0,01 ;
   - `paid_by` : le membre qui a payé (un utilisateur).
2. Créez et appliquez la migration :
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py seed
   ```
3. Dans `expenses/admin.py`, rendez les dépenses gérables depuis l'admin. Affichez au moins le montant en colonne, un filtre par porte-monnaie et une recherche par description. Prenez exemple sur `wallets/admin.py`.
4. Créez un compte administrateur (`python manage.py createsuperuser`) et ouvrez http://127.0.0.1:8000/admin/.

> **Questions de choix (pas de syntaxe) :**
> - Pourquoi `DecimalField` et pas `FloatField` pour de l'argent ? (Tapez `0.1 + 0.2` dans Python.)
> - Si on supprime un utilisateur qui a payé des dépenses, que doit-il se passer ? Choisissez le bon `on_delete` : `CASCADE`, `PROTECT` ou `SET_NULL`.

### 🔍 Observer

- Ouvrez le fichier créé dans `expenses/migrations/`. **Vous ne l'avez pas écrit** : Django l'a déduit de votre classe.
- `python manage.py sqlmigrate expenses 0001` montre le SQL que Django a exécuté pour vous.
- Dans l'admin : liste, recherche, filtres, formulaire d'ajout, validation (essayez un montant de 0)… tout ça pour 5 lignes de configuration.

### 💡 À retenir

Le **modèle est la seule source de vérité** : on le modifie, puis `makemigrations` met la base à jour. Le back-office est **inclus**, alors qu'ailleurs il faut l'installer à part (Rails, Laravel) ou le coder (NestJS, Spring Boot).

✅ `python manage.py test expenses.tests.test_partie1`

---

## Partie 2 — Une page = une URL, une vue, un template

**L'idée :** suivre le trajet d'une requête. `expenses/urls.py` associe l'adresse `/wallets/<id>/` à la vue `wallet_detail`, qui prépare les données, puis le template `wallets/detail.html` les affiche.

### 🛠️ Faire

1. **Le formulaire** (`expenses/forms.py`) : indiquez les champs que l'utilisateur remplit. Ne mettez **pas** le porte-monnaie : c'est celui de la page.
2. **La vue** (`expenses/views.py`) : quand le formulaire est valide, rattachez la dépense au porte-monnaie, enregistrez-la, affichez un message, puis redirigez vers la page.
   > Astuce : `form.save(commit=False)` crée l'objet **sans** l'enregistrer, ce qui laisse le temps de compléter le champ `wallet`.
3. **Le template** (`templates/wallets/detail.html`) : affichez les dépenses avec une boucle `{% for %}` (et `{% empty %}` si la liste est vide). Pour la suppression, ajoutez dans chaque ligne :
   ```html
   {% if expense.paid_by == user %}
     <form method="post" action="{% url 'expenses:delete' expense.id %}">
       {% csrf_token %}<button class="btn btn-sm btn-outline-danger">Supprimer</button>
     </form>
   {% endif %}
   ```

Ajoutez une dépense pour tester.

### 🔍 Observer

Lisez ce qui était **déjà écrit** dans la vue, puis faites ces expériences :

| Expérience | Ce qu'on constate | Pourquoi |
|---|---|---|
| Envoyer un montant de 0 ou une description vide | Erreur sous le champ | Le formulaire reprend les règles **du modèle** : rien à réécrire |
| Retirer `{% csrf_token %}` du formulaire, puis envoyer | Erreur 403 | Protection CSRF active par défaut |
| Ajouter une dépense décrite `<script>alert(1)</script>` | Le texte s'affiche, rien ne s'exécute | Les templates échappent le HTML (XSS) |
| Ouvrir `/wallets/1/` déconnecté | Renvoi vers la connexion | `@login_required` |
| Se connecter en `alice` (fenêtre privée) | Pas de bouton « Supprimer » sur les dépenses de Démo | La vue `expense_delete` vérifie le payeur |
| Recharger avec F5 juste après un ajout | Pas de doublon | La redirection après le POST |

> Pourquoi `expense_delete` refuse-t-elle les requêtes GET ? Et pourquoi un non-membre reçoit-il une 404 plutôt qu'une 403 ?

### 💡 À retenir

Un **ModelForm** réutilise le modèle : champs, validation et messages d'erreur sont gratuits. **L'authentification et la sécurité** (CSRF, XSS, injections SQL) sont actives **par défaut**, sans rien installer : c'est moins de risques pour une petite équipe.

✅ `python manage.py test expenses.tests.test_partie2`

---

## Partie 3 — Faire travailler la base, et ouvrir une API

**L'idée :** ne pas rapatrier toutes les données en Python quand la base de données sait calculer. Puis exposer les mêmes données à une application mobile.

### 🛠️ Faire

1. **Les calculs** (`expenses/services.py`) : complétez `wallet_total` (la somme des montants) et `paid_by_member` (une somme par payeur). Chacune tient en **une ligne** grâce à `aggregate`, `values`, `annotate` et `Sum` ([doc des agrégations](https://docs.djangoproject.com/fr/stable/topics/db/aggregation/)). Le tableau « Équilibre des comptes » se remplit tout seul : `compute_balances` est déjà écrite et utilise vos deux fonctions.
2. **L'API** (`expenses/api.py`) : elle est presque complète. Corrigez les deux failles marquées `TODO` :
   - l'API renvoie aujourd'hui les dépenses de **tout le monde** ;
   - n'importe qui peut supprimer n'importe quelle dépense.

### 🔍 Observer

- Dans `python manage.py shell`, affichez le SQL d'une requête : `print(wallet.expenses.values("paid_by").annotate(paid=Sum("amount")).query)`. On voit un `GROUP BY` que vous n'avez pas écrit.
- Ouvrez http://127.0.0.1:8000/api/expenses/ : DRF génère une **API navigable**, avec un formulaire pour tester. Les URLs viennent du *router* (`expenses/api_urls.py`), et le *serializer* valide les données comme un ModelForm.
- **Le piège du N+1.** Lancez `python manage.py seed --huge 5000`, puis ouvrez « Porte-monnaie géant » et regardez le compteur en bas de page : **plus de 5 000 requêtes**. Pour chaque dépense, le template va chercher le payeur. Ajoutez `.select_related("paid_by")` à la requête des dépenses dans la vue, rechargez : le compteur retombe à une dizaine.

### 💡 À retenir

L'ORM écrit le SQL pour vous, mais il faut **savoir ce qu'il génère** : faire calculer la base, et surveiller le N+1. Avec **Django REST Framework**, l'API réutilise les mêmes modèles et la même logique que les pages : une seule application pour le web et le mobile.

✅ `python manage.py test expenses.tests.test_partie3`

### ⭐ Bonus : qui rembourse qui ?

Complétez `minimize_transfers` pour afficher les virements qui remettent tout le monde à l'équilibre, **avec le moins de virements possible**. Une piste : faire payer le plus gros débiteur au plus gros créancier, puis recommencer.

---

## Bilan : quand choisir Django ?

| Vous avez écrit… | Django vous a donné… |
|---|---|
| Deux champs | Une table, une migration, une validation, un formulaire |
| 5 lignes d'admin | Un back-office complet |
| Une boucle dans un template | Une page protégée contre CSRF et XSS |
| Deux lignes d'ORM | Des calculs faits en SQL par la base |
| Deux corrections dans l'API | Une API REST sécurisée, avec interface de test |

**Bon choix** pour une application de gestion riche en données, à livrer vite, avec un back-office, par une équipe Python, et qui pourra s'ouvrir à la data et à l'IA.

**Moins bon choix** si le **temps réel** est le cœur du produit (Phoenix), pour des microservices très légers et très performants (Go/Gin), ou pour une équipe 100 % TypeScript (NestJS).

---

*La correction de chaque partie sera publiée après la séance sur les tags `solution-partie-1`, `solution-partie-2` et `solution-partie-3` (`git fetch --tags`, puis `git diff main solution-partie-1`). Essayez d'abord : on la fera ensemble.*
