# Backtest d'une stratégie de moyennes mobiles sur le CAC 40

[![Tests](https://github.com/walid-oubaik/backtest-engine/actions/workflows/tests.yml/badge.svg)](https://github.com/walid-oubaik/backtest-engine/actions/workflows/tests.yml)

Ce projet teste en Python, sur les données réelles du CAC 40 de 2010 à 2026, une stratégie de trading simple : le **croisement de deux moyennes mobiles**. Il la compare à la stratégie la plus simple qui soit, le **buy and hold** (acheter au début et ne plus rien faire).

**Résultat principal :** sur près de 17 ans, la stratégie transforme 1 000 € en **950 €**, alors que le buy and hold atteint **1 984 €**. Elle réduit la volatilité, mais pas la perte maximale, et le meilleur réglage trouvé sur le passé ne fonctionne plus sur les années suivantes (**surapprentissage**).

| | Stratégie 20/100 | Buy and hold |
|---|---|---|
| Valeur finale de 1 000 € | 950,05 € | 1 984,20 € |
| Rendement annuel | −0,30 % | 4,12 % |
| Volatilité annuelle | 12,27 % | 19,29 % |
| Ratio de Sharpe | −0,02 | 0,21 |
| Perte maximale | −35,58 % | −38,56 % |

*Période : 4 janvier 2010 → 30 septembre 2026, sans frais de transaction.*

<p align="center">
  <img src="figures/courbes_capital.png" width="49%" alt="Courbes de capital : stratégie contre buy and hold">
  <img src="figures/surapprentissage.png" width="49%" alt="Surapprentissage : Sharpe en apprentissage contre Sharpe en test">
</p>

*À gauche : 1 000 € investis selon la stratégie (950 €) et en buy and hold (1 984 €). À droite : le meilleur réglage sur 2010–2018 devient l'un des pires sur 2019–2026 (surapprentissage).*

---

## Sommaire

1. [Objectif](#objectif)
2. [Théorie](#théorie)
3. [Structure du projet](#structure-du-projet)
4. [Installation et utilisation](#installation-et-utilisation)
5. [Résultats, étape par étape](#résultats-étape-par-étape)
6. [Tests automatisés](#tests-automatisés)
7. [Limites](#limites)
8. [Conclusion et pistes d'amélioration](#conclusion-et-pistes-damélioration)

---

## Objectif

Répondre à une question simple : **une stratégie de moyennes mobiles aurait-elle fait mieux que le simple fait de garder le CAC 40 ?**

Pour y répondre honnêtement, le projet :

- simule la stratégie jour après jour **sans utiliser d'information du futur** ;
- mesure le rendement **et le risque** (volatilité, ratio de Sharpe, perte maximale) ;
- ajoute des **frais de transaction** ;
- vérifie si un réglage optimisé sur le passé fonctionne encore sur des **données qu'il n'a jamais vues** ;
- contrôle les calculs avec des **tests automatisés**.

La stratégie de croisement de moyennes mobiles et sa comparaison avec le buy and hold ont été étudiées dans un cours de finance quantitative de **Quantara**. Ce projet reprend cette idée et l'étend : frais de transaction, analyse des pertes maximales, séparation apprentissage/test, base de données SQL et tests automatisés.

---

## Théorie

### La stratégie

Une **moyenne mobile sur n jours** est la moyenne des n derniers prix de clôture :

$$MM_n(t) = \frac{1}{n} \sum_{k=0}^{n-1} P(t-k)$$

On en calcule deux : une **courte** (20 jours), qui suit les mouvements récents, et une **longue** (100 jours), qui représente la tendance de fond.

- Si la moyenne courte est **au-dessus** de la longue → tendance haussière → on est **investi** (position 1).
- Sinon → on est **en dehors du marché** (position 0).

### Le rendement journalier

$$r(t) = \frac{P(t) - P(t-1)}{P(t-1)}$$

### La simulation (sans biais d'anticipation)

La décision prise à la clôture du jour t−1 s'applique au rendement du jour t :

$$r_{strat}(t) = \text{position}(t-1) \times r(t) - \text{frais} \times |\text{position}(t-1) - \text{position}(t-2)|$$

$$V(t) = V(0) \times \prod_{s \le t} \big(1 + r_{strat}(s)\big), \quad V(0) = 1\,000 \text{ €}$$

Dans le code, ce décalage d'un jour est fait par `positions.shift(1)`. **Sans ce décalage, la stratégie « voit » le rendement du jour avant de décider** : la valeur finale passe alors de 950 € à 1 328 € (+40 %), un résultat faux. C'est le **biais d'anticipation** (look-ahead bias), l'erreur la plus classique en backtest.

### Les mesures de performance (252 jours de bourse par an)

| Mesure | Formule | Ce qu'elle dit |
|---|---|---|
| Rendement annuel | $(V_{fin} / V_{début})^{1/\text{années}} - 1$ | ce que l'on gagne en moyenne par an, intérêts composés compris |
| Volatilité annuelle | écart-type des rendements journaliers × $\sqrt{252}$ | à quel point la valeur varie : le **risque** |
| Ratio de Sharpe | rendement annuel / volatilité annuelle (version simplifiée, voir Limites) | ce que l'on gagne **par unité de risque** (taux sans risque pris égal à 0) |
| Perte maximale | $\min_t \big( V(t) / \max_{s \le t} V(s) - 1 \big)$ | la pire baisse entre un sommet et un creux qui le suit |

### Apprentissage et test

Pour éviter de se tromper soi-même, on sépare les données en deux :

- **apprentissage (2010–2018)** : on y choisit le meilleur réglage ;
- **test (2019–2026)** : on vérifie ce réglage sur des données qu'il n'a jamais vues.

Si un réglage n'est bon que sur la première période, c'est du **surapprentissage** : il s'est adapté au hasard du passé, pas à une vraie régularité du marché.

---

## Structure du projet

```
backtest-engine/
├── data/
│   └── cac40.csv              # prix du CAC 40 (^FCHI), 2010-2026
├── src/
│   ├── download_data.py       # télécharge les prix avec yfinance
│   ├── data_loader.py         # charge les prix de clôture (fonction charger_prix)
│   ├── graphiques.py          # graphique du prix
│   ├── returns.py             # rendements journaliers + histogramme
│   ├── strategy.py            # moyennes mobiles et positions (1 / 0)
│   ├── backtest.py            # simulation du portefeuille, courbes de capital
│   ├── metrics.py             # rendement, volatilité, Sharpe, perte maximale
│   ├── comparaison.py         # analyse détaillée des pertes maximales
│   ├── frais.py               # impact des frais de transaction
│   └── optimisation.py        # apprentissage/test et base SQLite
├── tests/
│   └── test_backtest.py       # 7 tests automatisés (pytest)
├── figures/                   # tous les graphiques produits
├── resultats/                 # tableaux CSV et base SQLite backtests.db
├── .github/workflows/tests.yml # relance les tests sur GitHub à chaque envoi
├── pytest.ini
└── requirements.txt
```

---

## Installation et utilisation

```bash
git clone https://github.com/walid-oubaik/backtest-engine.git
cd backtest-engine
python3 -m pip install -r requirements.txt
```

Les données sont déjà dans `data/cac40.csv`, ce qui permet de retrouver exactement les résultats ci-dessous. `src/download_data.py` sert seulement à les télécharger de nouveau.

Chaque fichier de `src/` se lance seul et affiche ses résultats, par exemple :

```bash
python3 src/backtest.py        # courbes de capital
python3 src/metrics.py         # tableau des mesures
python3 src/frais.py           # impact des frais
python3 src/optimisation.py    # apprentissage/test + SQL
python3 -m pytest -v           # les 7 tests
```

Bibliothèques utilisées : **pandas** (données), **NumPy** (calculs), **Matplotlib** (graphiques), **yfinance** (téléchargement), **sqlite3** (base de données, inclus dans Python) et **pytest** (tests).

---

## Résultats, étape par étape

### 1. Les données

**Objectif :** obtenir des prix fiables avant tout calcul.

**Méthode :** téléchargement de l'indice CAC 40 (^FCHI) avec yfinance, puis vérifications dans `data_loader.py`.

**Résultat :** 4 282 jours de bourse, du 4 janvier 2010 (4 013,97 points) au 30 septembre 2026 (7 964,51 points), **aucune valeur manquante**, dates dans l'ordre.

![Prix du CAC 40](figures/prix_cac40.png)

**Interprétation :** l'indice a presque doublé en 17 ans, avec de fortes baisses (2011, 2020, 2022). Le buy and hold part donc avec un avantage : un marché globalement haussier.

### 2. Les rendements journaliers

**Objectif :** passer des prix aux rendements, qui sont la vraie matière première d'un backtest.

**Méthode :** $r(t) = (P(t) - P(t-1)) / P(t-1)$ dans `returns.py`, vérifié contre la fonction `pct_change` de pandas (écart de l'ordre de $10^{-16}$).

**Résultat :** 4 281 rendements, moyenne **+0,023 % par jour**, écart-type **1,215 %**. Pire jour : **−12,28 %** le 12 mars 2020 (Covid). Meilleur jour : **+9,66 %** le 10 mai 2010 (plan de soutien à la zone euro).

![Histogramme des rendements](figures/histogramme_rendements.png)

**Interprétation :** la moyenne journalière est minuscule par rapport aux variations (environ 50 fois plus petite que l'écart-type). Au jour le jour, le marché est surtout du bruit. L'histogramme montre aussi quelques jours extrêmes, comme −12 % : savoir si ces jours sont plus fréquents que ne le prévoit une loi normale est une question que ce projet ne mesure pas, et qui fera l'objet d'un prochain projet.

### 3. La stratégie

**Objectif :** traduire la règle « moyenne 20 jours au-dessus de la moyenne 100 jours » en positions 1 / 0.

**Méthode :** `calculer_positions` dans `strategy.py`.

**Résultat :** la stratégie est investie **61,9 %** du temps et change **72 fois** de position en 17 ans (environ 4 fois par an).

![Moyennes mobiles 2019-2021](figures/moyennes_mobiles.png)

**Interprétation :** l'exemple du Covid montre la force et la faiblesse des moyennes mobiles. Le CAC 40 culmine à 6 111 points le 19 février 2020 et touche le fond à 3 755 points le 18 mars. La stratégie vend le 3 mars, à 5 393 points : elle évite une partie de la chute, mais elle a déjà perdu 12 % depuis le sommet. Elle ne rachète que le 19 juin, à 4 979 points, et rate ainsi les +33 % de rebond depuis le creux. **Une moyenne mobile réagit toujours en retard.**

### 4. La simulation du portefeuille

**Objectif :** suivre la valeur de 1 000 € investis selon la stratégie, comparée au buy and hold.

**Méthode :** `simuler_portefeuille` dans `backtest.py`, avec le décalage d'un jour (`shift(1)`) expliqué dans la partie Théorie.

**Résultat :** stratégie **950,05 €**, buy and hold **1 984,20 €**.

![Courbes de capital](figures/courbes_capital.png)

**Interprétation :** la stratégie fait moins bien que le buy and hold, et finit même légèrement en perte. Elle sort souvent du marché au mauvais moment et y revient après les rebonds : sur un marché haussier mais très agité, ces allers-retours coûtent plus qu'ils ne protègent.

### 5. Les mesures de performance

**Objectif :** comparer les deux portefeuilles en tenant compte du risque, pas seulement du gain.

**Méthode :** `metrics.py` (formules dans la partie Théorie). Tableau enregistré dans `resultats/mesures.csv`.

**Résultat :** voir le tableau en haut de page.

**Interprétation :** la stratégie est **moins volatile** (12,27 % contre 19,29 %), simplement parce qu'elle n'est investie que 62 % du temps. Mais son Sharpe est négatif (−0,02 contre 0,21) : elle prend moins de risque **et** gagne moins par unité de risque. Sa perte maximale (−35,58 %) est presque aussi grave que celle du buy and hold (−38,56 %) : la stratégie ne protège pas vraiment des grosses baisses.

### 6. Les pertes maximales en détail

**Objectif :** comprendre *quand* et *combien de temps* chaque portefeuille a perdu.

**Méthode :** `comparaison.py` : courbe des baisses depuis le dernier sommet, dates du sommet et du creux, date de retour au sommet. Tableau dans `resultats/pertes_maximales.csv`.

**Résultat :**

| | Sommet | Creux | Perte | Durée de la baisse | Retour au sommet |
|---|---|---|---|---|---|
| Stratégie 20/100 | 27/04/2015 | 25/09/2020 | −35,58 % | 1 978 jours | jamais |
| Buy and hold | 19/02/2020 | 18/03/2020 | −38,56 % | 28 jours | 06/04/2021 |

*(durées en jours calendaires)*

![Pertes depuis le dernier sommet](figures/pertes.png)

**Interprétation :** les deux pertes ont presque la même taille, mais pas du tout la même nature. Le buy and hold chute brutalement en un mois (Covid), puis récupère en un an. La stratégie, elle, s'enfonce lentement pendant plus de cinq ans, une suite de mauvaises entrées et sorties, et **n'a jamais retrouvé son sommet de 2015**. Pour un investisseur, cette lente érosion est souvent plus difficile à supporter qu'une chute rapide.

### 7. Les frais de transaction

**Objectif :** mesurer ce que coûtent les 72 achats et ventes.

**Méthode :** à chaque changement de position, on retire un pourcentage fixe du capital (`frais` dans `simuler_portefeuille`). Comparaison de quatre niveaux de frais dans `frais.py`. Tableau dans `resultats/impact_frais.csv`.

**Résultat :**

| Frais par transaction | Valeur finale | Rendement annuel | Sharpe | Perte maximale |
|---|---|---|---|---|
| 0 % | 950,05 € | −0,30 % | −0,02 | −35,58 % |
| 0,05 % | 916,47 € | −0,51 % | −0,04 | −36,28 % |
| 0,10 % | 884,05 € | −0,72 % | −0,06 | −36,98 % |
| 0,20 % | 822,58 € | −1,14 % | −0,09 | −38,35 % |

![Impact des frais](figures/impact_frais.png)

**Interprétation :** la volatilité ne change pas (12,27 %), mais chaque niveau de frais fait baisser le résultat. Contrôle de cohérence : 72 transactions à 0,1 % donnent $0{,}999^{72} \approx 0{,}93$, et en effet 950,05 € × 0,93 ≈ 884 €. Plus une stratégie fait d'allers-retours, plus les frais pèsent ; le buy and hold, lui, n'en paie presque pas.

### 8. Apprentissage, test et base SQL

**Objectif :** le réglage 20/100 a-t-il été mal choisi ? Peut-on trouver mieux, et ce « mieux » tient-il dans le temps ?

**Méthode :** `optimisation.py` teste **15 combinaisons** (moyenne courte de 10, 20, 30 ou 50 jours ; longue de 50, 100, 150 ou 200 jours ; frais de 0,1 %). Chaque résultat est enregistré dans une base **SQLite** (`resultats/backtests.db`), puis analysé avec des requêtes SQL (`SELECT … WHERE … ORDER BY`, et une jointure `JOIN` de la table avec elle-même pour mettre côte à côte les deux périodes). Tableau comparatif dans `resultats/optimisation.csv`.

**Résultat :**

| | Sharpe 2010–2018 (apprentissage) | Sharpe 2019–2026 (test) |
|---|---|---|
| Meilleur réglage en apprentissage : **50/100** | **0,16** (1er sur 15) | **−0,16** |
| Pire réglage en apprentissage : **20/50** | **−0,52** (15e sur 15) | **0,30** (le meilleur en test) |
| Buy and hold | | **0,37** |

![Surapprentissage](figures/surapprentissage.png)

*Chaque point est un réglage : horizontalement son Sharpe en apprentissage, verticalement son Sharpe en test.*

**Interprétation :** si les bons réglages du passé restaient bons, les points monteraient de gauche à droite. C'est l'inverse : la corrélation entre les deux Sharpe vaut **−0,60**. Le classement s'est presque renversé. Choisir le meilleur réglage sur le passé, c'est surtout choisir celui qui a eu de la chance : c'est le **surapprentissage**. Et sur la période de test, aucun réglage ne bat le buy and hold (Sharpe de 0,37).

Remarque sur les durées : les deux périodes n'ont pas la même longueur (2 298 jours, environ 9,1 ans, contre 1 984 jours, environ 7,9 ans), mais toutes les mesures sont **annualisées**, donc comparables.

---

## Tests automatisés

Le fichier `tests/test_backtest.py` contient **7 tests**. Chacun donne à une fonction un petit exemple calculé à la main et vérifie qu'elle trouve le même résultat :

| Test | Ce qu'il vérifie |
|---|---|
| `test_rendements` | 100 → 110 → 99 donne +10 % puis −10 % |
| `test_positions` | sur un prix toujours en hausse, la stratégie finit investie |
| `test_toujours_investi_egal_buy_and_hold` | toujours investi et sans frais = exactement le buy and hold |
| `test_pas_de_biais_d_anticipation` | la décision d'un jour ne s'applique qu'au lendemain (1 100 €, et non 1 210 €) |
| `test_frais` | un seul achat à 0,1 % sur un prix constant laisse 999 € |
| `test_perte_maximale` | 100 → 120 → 90 → 130 donne −25 % |
| `test_rendement_annuel` | un portefeuille qui double en 252 jours a un rendement annuel de 100 % |

```bash
python3 -m pytest -v
# 7 passed
```

À chaque envoi sur GitHub, **GitHub Actions** réinstalle le projet sur un serveur vierge et relance ces tests : c'est ce qu'indique le badge en haut de cette page.

---

## Limites

Ces résultats dépendent d'hypothèses simplificatrices, qu'il faut connaître avant d'en tirer une conclusion :

1. **Dividendes non inclus.** ^FCHI est un indice de prix : les dividendes versés par les entreprises n'y sont pas réinvestis. Le rendement réel d'un investisseur serait plus élevé, surtout pour le buy and hold, qui est toujours investi.
2. **Taux sans risque égal à 0.** Le ratio de Sharpe est calculé sans soustraire le taux sans risque, et l'argent placé hors du marché ne rapporte rien. C'est proche de la réalité de 2010 à 2021 (taux très bas), beaucoup moins à partir de 2022.
3. **Définition simplifiée du Sharpe.** Ici, le Sharpe divise le rendement annuel composé par la volatilité. La définition la plus courante divise plutôt la moyenne des rendements journaliers, multipliée par 252, par la volatilité. Les deux sont proches mais pas identiques : les valeurs de ce projet se comparent entre elles, pas forcément avec celles d'autres études.
4. **Frais simplifiés.** Un seul pourcentage fixe représente à la fois commission, écart entre prix d'achat et de vente (spread) et glissement de prix (slippage). Les frais de détention d'un ETF ou d'un produit à effet de levier (swap) ne sont pas modélisés.
5. **Buy and hold sans frais.** Il ne paie aucun frais d'achat initial, ce qui est négligeable (un seul achat en 17 ans).
6. **Exécution au cours de clôture.** On suppose que l'on peut acheter ou vendre exactement au prix de clôture du jour où le signal apparaît.
7. **Peu de données pour juger un Sharpe.** Sur 8 à 9 ans, l'incertitude sur un ratio de Sharpe proche de 0 est d'environ $1/\sqrt{\text{nombre d'années}}$ (approximation théorique, non calculée par le code : comme pour une moyenne, l'erreur diminue avec la racine de la quantité de données), soit **±0,33** en apprentissage et **±0,36** en test. Les écarts entre réglages (par exemple 0,16 contre −0,16) **ne sont donc pas statistiquement significatifs**.
8. **Un seul marché, une seule histoire.** Tous les résultats viennent d'un seul indice sur une seule période. Le surapprentissage observé est un exemple, pas une loi générale.
9.  **Période de démarrage.** La moyenne sur 100 jours n'existe qu'à partir du 25 mai 2010 : avant cette date, la stratégie reste forcément hors du marché, alors que le buy and hold est investi dès le 4 janvier. Le CAC 40 ayant baissé de 4 014 à 3 331 points (−17 %) pendant ces premiers mois, la comparaison avantage légèrement la stratégie ; la conclusion (le buy and hold fait mieux) n'en est que renforcée.

---

## Conclusion et pistes d'amélioration

Sur le CAC 40 entre 2010 et 2026, le croisement de moyennes mobiles **n'a pas battu le buy and hold** : moins de rendement, une perte maximale à peine plus faible, et des frais qui aggravent le résultat. Surtout, optimiser ses réglages sur le passé n'a rien apporté pour la suite. La leçon principale du projet est **méthodologique** : un backtest n'a de valeur que s'il évite le biais d'anticipation, compte les frais et se vérifie sur des données jamais vues.

Pistes pour aller plus loin :

- utiliser un indice **dividendes réinvestis** et un vrai **taux sans risque** ;
- tester **d'autres marchés** (S&P 500, DAX) ;
- mesurer si les écarts entre réglages sont **statistiquement significatifs** ;
- répéter la séparation apprentissage/test sur **plusieurs périodes successives**, plutôt qu'une seule.

---

*Projet réalisé par Walid Oubaik — données Yahoo Finance via yfinance.*
