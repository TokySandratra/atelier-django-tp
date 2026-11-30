# TP — Développer « Les bons comptes » avec Django

> Module : Infrastructures & Frameworks (Master 2 MIAGE)
> Durée : 2 heures · Application : *Les bons comptes*

## Objectifs et contexte

Pendant la présentation, vous avez vu l'architecture MTV, l'ORM, l'admin, les formulaires, les tests et la sécurité de Django. Maintenant, à vous de coder.

**Le contexte.** Une petite équipe Python doit livrer rapidement un MVP de *Les bons comptes* (un porte-monnaie commun entre amis). L'équipe support a besoin d'un **back-office**, et une **API** est prévue pour une future application mobile. C'est exactement le type de projet où Django est le plus rentable : tout au long du TP, les encadrés **« Pourquoi Django ? »** vous montrent ce que le framework vous fait gagner par rapport à d'autres.

**Ce qui est déjà fait :** la configuration du projet, la connexion, les porte-monnaies et leurs membres, les pages HTML de base, et une commande qui remplit la base de test.

**Votre mission : la gestion des dépenses.**

| Partie | Durée | Thème | Encadrant |
|---|---|---|---|
| 1 | 40 min | Modèle, migrations et admin | A |
| 2 | 40 min | Vues, templates, formulaires et authentification | B |
| 3 | 40 min | ORM (agrégations), API REST et défi « qui rembourse qui » | C |

Chaque partie se vérifie avec des **tests automatiques** fournis : quand ils passent, la partie est terminée.

---

## Mise en route (avant le TP si possible)

### Prérequis

- **Python 3.12 ou plus** (`python --version` ou `python3 --version`).
- **Git**.
- Un éditeur (VS Code, PyCharm…).

Rien d'autre à installer : la base de données est un fichier **SQLite** créé automatiquement.

### Installation

```bash
git clone <URL_DU_DEPOT> atelier-django-tp
cd atelier-django-tp
python -m venv .venv
```

Activez l'environnement virtuel :

- Linux / macOS : `source .venv/bin/activate`
- Windows (PowerShell) : `.venv\Scripts\Activate.ps1`

Puis :

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Ouvrez http://127.0.0.1:8000 et connectez-vous avec **`demo` / `motdepasse123`**. Vous voyez deux porte-monnaies (dont **Promo-MIAGE**), mais aucune dépense : c'est normal, c'est votre travail.

> Le message « Le modèle Expense n'est pas encore terminé » affiché par `seed` est normal à ce stade.

### Carte des fichiers

| Fichier | Rôle | Vous le modifiez ? |
|---|---|---|
| `expenses/models.py` | Le modèle `Expense` | Partie 1 |
| `expenses/admin.py` | Le back-office des dépenses | Partie 1 |
| `expenses/forms.py` | Le formulaire d'ajout | Partie 2 |
| `expenses/views.py` | Les vues : page d'un porte-monnaie, suppression | Partie 2 |
| `templates/wallets/detail.html` | Le HTML de la page d'un porte-monnaie | Partie 2 |
| `expenses/services.py` | Les calculs : total, soldes, virements | Partie 3 |
| `expenses/api.py` | L'API REST (Django REST Framework) | Partie 3 |
| `wallets/models.py`, `wallets/admin.py` | Porte-monnaies et membres : **des exemples à lire** | Non |
| `expenses/tests/` | Les tests qui valident chaque partie | Non |

Cherchez les commentaires `# TODO Partie X.Y` : ils indiquent exactement où écrire.

---

## Partie 1 — Modèle, migrations et admin (40 min)

### 1.1 Lire un modèle existant

Ouvrez `wallets/models.py`. Repérez :

- une classe = une table ; un attribut = une colonne ;
- `ForeignKey` (une relation vers une autre table) avec `on_delete` et `related_name` ;
- la classe `Meta` (tri par défaut) et la méthode `__str__` (le texte affiché pour un objet).

### 1.2 Écrire le modèle `Expense`

Dans `expenses/models.py`, déclarez les champs de la dépense :

| Champ | Type | Détails |
|---|---|---|
| `wallet` | `ForeignKey` vers `"wallets.Wallet"` | Si le porte-monnaie est supprimé, ses dépenses aussi. On doit pouvoir écrire `wallet.expenses.all()`. |
| `description` | `CharField` | 200 caractères maximum |
| `amount` | `DecimalField` | 10 chiffres dont 2 après la virgule ; minimum 0,01 (`MinValueValidator`, déjà importé) |
| `paid_by` | `ForeignKey` vers `settings.AUTH_USER_MODEL` | On ne doit **pas** pouvoir supprimer un utilisateur qui a payé des dépenses. `related_name="paid_expenses"` |
| `created_at` | `DateTimeField` | Rempli automatiquement à la création |

Ajoutez une classe `Meta` qui trie les dépenses **de la plus récente à la plus ancienne**, et une méthode `__str__` qui renvoie la description.

> **Pistes.**
> - Les valeurs possibles de `on_delete` : `CASCADE`, `PROTECT`, `SET_NULL`… Laquelle pour chaque relation ?
> - Pourquoi `DecimalField` et pas `FloatField` pour de l'argent ? Essayez `0.1 + 0.2` dans un terminal Python.
> - Pour la date automatique, cherchez `auto_now_add` dans la documentation.

### 1.3 Générer et appliquer la migration

```bash
python manage.py makemigrations
python manage.py migrate
```

Ouvrez le fichier créé dans `expenses/migrations/` : vous ne l'avez pas écrit, Django l'a **déduit de votre modèle**. Pour voir le SQL qu'il exécute :

```bash
python manage.py sqlmigrate expenses 0001
```

Remplissez maintenant la base avec les dépenses de démonstration :

```bash
python manage.py seed
```

> **Pourquoi Django ?** Le modèle est la **seule source de vérité** : la table, la validation et (partie 2) le formulaire en découlent. En Rails ou en Phoenix (Ecto), on écrit la migration à la main à côté du modèle ; avec Spring Boot, on maintient souvent les entités JPA et les scripts SQL séparément.

### 1.4 Le back-office en quelques lignes

Créez un compte administrateur :

```bash
python manage.py createsuperuser
```

Ouvrez http://127.0.0.1:8000/admin/ : les porte-monnaies sont déjà gérables, mais pas les dépenses. Dans `expenses/admin.py`, enregistrez `Expense` avec un `ModelAdmin` qui :

- affiche en colonnes la description, le montant, le payeur, le porte-monnaie et la date ;
- propose un **filtre** par porte-monnaie ;
- permet de **rechercher** par description.

> **Piste.** Inspirez-vous de `WalletAdmin` dans `wallets/admin.py` (`list_display`, `list_filter`, `search_fields`).

Rechargez l'admin : vous avez une interface complète (liste, recherche, filtres, ajout, modification, suppression) **sans avoir écrit une seule page**.

> **Pourquoi Django ?** Notre contexte demandait un back-office pour le support. Avec Django, il est **inclus** et généré depuis les modèles. Ailleurs, il faut une bibliothèque en plus (ActiveAdmin pour Rails, Filament pour Laravel) ou tout coder soi-même (NestJS, Gin, Spring Boot).

### ✅ Vérification

```bash
python manage.py test expenses.tests.test_partie1
```

Les 8 tests doivent passer (`OK`), et l'admin doit afficher les 15 dépenses de démonstration.

---

## Partie 2 — Vues, templates, formulaires et authentification (40 min)

Une page Django, c'est toujours **une URL → une vue → un template**. Les URLs sont déjà déclarées dans `expenses/urls.py` : à vous d'écrire les vues et le HTML.

### 2.1 Le formulaire

Dans `expenses/forms.py`, `ExpenseForm` est un `ModelForm` : il fabrique ses champs **à partir du modèle**. Indiquez seulement les champs que l'utilisateur remplit : la description, le montant et le payeur.

> **Pourquoi pas `wallet` ?** Le porte-monnaie est celui de la page : ce n'est pas à l'utilisateur de le choisir (sinon il pourrait ajouter une dépense dans le porte-monnaie de quelqu'un d'autre).

Vous n'écrivez aucune règle de validation : le montant minimum et la longueur de la description viennent du modèle.

### 2.2 La vue de la page d'un porte-monnaie

Ouvrez `expenses/views.py`, fonction `wallet_detail`. Observez ce qui est déjà là :

- `@login_required` : un visiteur non connecté est renvoyé vers la page de connexion ;
- `get_object_or_404(Wallet, pk=wallet_id, members=request.user)` : un utilisateur qui n'est pas membre reçoit une **404**, comme si le porte-monnaie n'existait pas.

Complétez la vue :

1. Récupérez les dépenses du porte-monnaie (grâce au `related_name` de la partie 1).
2. Créez le formulaire avec les données envoyées (`request.POST`, ou `None` si la page est simplement affichée). Proposez l'utilisateur connecté comme payeur par défaut (`initial`).
3. Limitez la liste des payeurs possibles aux **membres** du porte-monnaie : `form.fields["paid_by"].queryset = ...`
4. Si la requête est un `POST` et que le formulaire est valide :
   - créez la dépense **sans l'enregistrer tout de suite** (`form.save(commit=False)`) ;
   - rattachez-la au porte-monnaie, puis enregistrez-la ;
   - affichez un message de confirmation (`messages.success`) ;
   - **redirigez** vers la même page (`redirect("expenses:wallet", wallet_id=wallet.id)`).

> **Piste.** Pourquoi rediriger après un POST réussi ? Essayez sans, ajoutez une dépense, puis appuyez sur F5 (motif *Post/Redirect/Get*).

### 2.3 Le template

Dans `templates/wallets/detail.html` :

1. Affichez les dépenses dans une liste : une ligne par dépense avec la description, le montant et le payeur. Si la liste est vide, affichez « Aucune dépense. ».
2. Affichez le formulaire en méthode POST.

> **Pistes.**
> - Boucle : `{% for expense in expenses %} … {% empty %} … {% endfor %}`.
> - Le formulaire se dessine avec `{{ form.as_p }}`.
> - Sans `{% csrf_token %}` dans le formulaire, Django refuse l'envoi avec une erreur **403**. Essayez pour voir !

Testez dans le navigateur : ajoutez « Café promo », 12,50 €. Essayez aussi un montant de **-5** : l'erreur s'affiche sous le champ, sans que vous ayez écrit de validation.

### 2.4 Supprimer une dépense (payeur uniquement)

Règle métier : **seul le membre qui a payé une dépense peut la supprimer.**

1. Dans la vue `expense_delete` :
   - retrouvez la dépense **parmi les porte-monnaies de l'utilisateur** (`get_object_or_404(Expense, pk=expense_id, wallet__members=request.user)`) ;
   - si la requête n'est pas un `POST`, ou si l'utilisateur n'est pas le payeur, renvoyez `HttpResponseForbidden(...)` (à importer depuis `django.http`) ;
   - sinon supprimez la dépense, affichez un message et redirigez vers la page du porte-monnaie.
2. Dans le template, ajoutez à chaque ligne un petit formulaire POST avec un bouton « Supprimer », affiché seulement si `expense.paid_by == user`.

> **Pourquoi un POST et pas un simple lien ?** Un lien (GET) peut être déclenché par un robot, un préchargement du navigateur ou une image piégée. Une action qui modifie des données passe toujours par un POST protégé par le jeton CSRF.

**Test à deux comptes :** ouvrez une fenêtre de navigation privée, connectez-vous avec `alice` / `motdepasse123` et vérifiez qu'Alice ne voit pas le bouton sur les dépenses de Démo.

> **Pourquoi Django ?** Authentification, sessions, protection CSRF, échappement HTML (essayez une description `<script>alert(1)</script>`) : tout est **actif par défaut**. Avec un framework minimaliste comme Gin ou Express, chacune de ces protections est à choisir, installer et configurer, avec le risque d'en oublier une.

### ✅ Vérification

```bash
python manage.py test expenses.tests.test_partie2
```

---

## Partie 3 — ORM, API REST et « qui rembourse qui » (40 min)

Les sections « Équilibre des comptes » et « Qui rembourse qui ? » de la page sont déjà prêtes : elles attendent les fonctions de `expenses/services.py`.

### 3.1 Agrégations : faire calculer la base de données

Complétez dans `expenses/services.py` :

1. `wallet_total(wallet)` : la somme des montants, **en une seule requête SQL**. S'il n'y a aucune dépense, renvoyez `Decimal("0.00")`.
2. `paid_by_member(wallet)` : un dictionnaire `{id_utilisateur: montant payé}`, lui aussi en une seule requête.

> **Pistes.**
> - `aggregate(total=Sum("amount"))` renvoie un dictionnaire, par exemple `{"total": Decimal("86.40")}`, ou `{"total": None}` si la liste est vide.
> - `values("paid_by").annotate(paid=Sum("amount"))` correspond à un `GROUP BY paid_by`.
> - Pour voir le SQL produit par un QuerySet : `print(queryset.query)` dans `python manage.py shell`.
> - SQLite calcule les sommes en nombres à virgule flottante : `0.10 + 0.20` peut revenir sous la forme `0.30000000000000004`. Arrondissez au centime avec `.quantize(Decimal("0.01"))`.

> **Pourquoi pas une boucle Python ?** Avec 100 000 dépenses, une boucle charge 100 000 objets en mémoire ; `Sum` renvoie un seul nombre calculé par la base.

### 3.2 Les soldes

Complétez `compute_balances(wallet)`. Pour chaque membre du porte-monnaie, elle renvoie un dictionnaire :

```python
{"user": membre, "paid": a_payé, "share": sa_part, "balance": solde}
```

- `share` = total ÷ nombre de membres, arrondi au centime (`.quantize(Decimal("0.01"))`) ;
- `balance` = `paid` − `share` (positif : il doit recevoir ; négatif : il doit donner) ;
- un membre qui n'a rien payé apparaît aussi, avec `paid = 0.00`.

> **Piste.** Réutilisez `wallet_total` et `paid_by_member` : `dict.get(clé, valeur_par_défaut)` vous sera utile.

Rechargez la page de **Promo-MIAGE** : le tableau « Équilibre des comptes » se remplit.

### 3.3 Une API REST en quelques lignes

Une application mobile est prévue : exposons les dépenses en JSON avec **Django REST Framework**, dans `expenses/api.py`.

1. `ExpenseSerializer` : exposez les champs `id`, `wallet`, `description`, `amount`, `paid_by`, `created_at`. Le serializer fait à la fois la **conversion en JSON** et la **validation**, comme un ModelForm.
2. `ExpenseViewSet.get_queryset` : renvoyez seulement les dépenses des porte-monnaies **dont l'utilisateur est membre**.
3. `IsPayerOrReadOnly` : tout le monde peut lire (méthodes de `permissions.SAFE_METHODS`), mais seul le **payeur** peut modifier ou supprimer.

Ouvrez http://127.0.0.1:8000/api/expenses/ en étant connecté : DRF fournit une **API navigable**, avec un formulaire pour tester la création. Les URLs ont été générées par le *router* (`expenses/api_urls.py`).

> **Pour aller plus loin.** Un utilisateur peut-il créer une dépense dans le porte-monnaie de quelqu'un d'autre en envoyant un autre `wallet` ? Ajoutez une méthode `validate` dans le serializer pour l'en empêcher.

### 3.4 Défi : qui rembourse qui, avec le moins de virements ?

Complétez `minimize_transfers(balances)`. Elle reçoit la liste de la partie 3.2 et renvoie les virements à faire :

```python
[{"from": débiteur, "to": créancier, "amount": montant}, ...]
```

L'objectif : que tout le monde soit à l'équilibre, avec **le moins de virements possible**.

> **Pistes.**
> 1. Séparez les débiteurs (solde < 0) et les créanciers (solde > 0).
> 2. Si une dette est **exactement égale** à une créance, un seul virement règle deux personnes : traitez ces cas en premier.
> 3. Ensuite, faites payer le **plus gros débiteur** au **plus gros créancier**, du montant le plus petit des deux, et recommencez. On obtient au plus *n − 1* virements.
>
> (Trouver le minimum absolu est un problème NP-difficile : cette approche gloutonne est la solution utilisée en pratique.)

### 3.5 Bonus « Think HUGE » : le piège du N+1

Créez un porte-monnaie géant :

```bash
python manage.py seed --huge 20000
```

Ouvrez « Porte-monnaie géant » (connecté en `demo`) : la page est lente. Pour chaque dépense, le template lit `expense.paid_by`, et Django lance **une requête SQL par dépense** : c'est le problème **N+1**.

Corrigez-le dans `wallet_detail` avec `select_related("paid_by")` : les payeurs sont alors chargés dans la même requête (une jointure SQL). Sur notre projet, on passe de **1 001 requêtes (537 ms)** à **1 requête (49 ms)** pour 1 000 dépenses.

> **Et ensuite ?** Afficher 20 000 lignes reste inutile : la vraie solution est la pagination (`django.core.paginator.Paginator`), avec un index sur les colonnes filtrées.

### ✅ Vérification

```bash
python manage.py test expenses.tests.test_partie3
```

Le test `PerformanceTests` correspond au bonus 3.5 : il échoue tant que le N+1 n'est pas corrigé.

Puis tout le TP d'un coup :

```bash
python manage.py test expenses
```

---

## Bilan : choisir Django, ou pas ?

| Ce que vous avez fait | Ce que Django vous a donné | Ailleurs… |
|---|---|---|
| Déclarer un modèle | Table, migration, validation, formulaire | Rails / Phoenix : migration à écrire |
| 6 lignes d'admin | Un back-office complet | À installer ou à coder |
| Un ModelForm | Validation et messages d'erreur | Souvent dupliqué à la main |
| Rien | CSRF, XSS, injection SQL, mots de passe hachés | À assembler (Gin, Express) |
| ~30 lignes de DRF | Une API REST navigable, avec permissions | NestJS : comparable, mais sans admin |

**Choisissez Django** pour une application de gestion riche en données, qui doit sortir vite, avec un back-office, portée par une équipe Python, et qui pourra s'ouvrir à la data et à l'IA (pandas, scikit-learn dans la même application).

**Regardez ailleurs** si le **temps réel** est le cœur du produit (Phoenix et LiveView le font nativement ; Django demande Channels et Redis), pour des **microservices** très légers et très performants (Gin), ou si toute l'équipe est en **TypeScript** du front au back (NestJS).

---

*Bloqué ? La correction de chaque partie est sur la branche `solution`, avec les tags `solution-partie-1`, `solution-partie-2` et `solution-partie-3` (`git diff main solution-partie-1`). Essayez d'abord, on la fera ensemble.*
