# Teste plusieurs combinaisons de moyennes mobiles : choix sur 2010-2018, validation sur 2019-2026
from pathlib import Path
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
from data_loader import charger_prix
from returns import calculer_rendements
from strategy import calculer_positions
from backtest import simuler_portefeuille
from metrics import rendement_annuel, volatilite_annuelle, ratio_sharpe, perte_maximale

dossier_projet = Path(__file__).parent.parent
dossier_figures = dossier_projet / "figures"
chemin_base = dossier_projet / "resultats" / "backtests.db"

PERIODES = {
    "apprentissage": ("2010-01-01", "2018-12-31"),
    "test": ("2019-01-01", "2026-12-31"),
}
MOYENNES_COURTES = [10, 20, 30, 50]
MOYENNES_LONGUES = [50, 100, 150, 200]
FRAIS = 0.001


def mesurer(valeur):
    """Renvoie les quatre mesures d'un portefeuille, en pourcentage sauf le Sharpe."""
    return {
        "rendement": round(rendement_annuel(valeur) * 100, 2),
        "volatilite": round(volatilite_annuelle(valeur) * 100, 2),
        "sharpe": round(ratio_sharpe(valeur), 2),
        "perte_max": round(perte_maximale(valeur) * 100, 2),
    }


def creer_table(connexion):
    """Crée (ou recrée) la table des résultats dans la base SQLite."""
    connexion.execute("DROP TABLE IF EXISTS resultats")
    connexion.execute("""
        CREATE TABLE resultats (
            court INTEGER,
            long INTEGER,
            periode TEXT,
            rendement REAL,
            volatilite REAL,
            sharpe REAL,
            perte_max REAL
        )
    """)


# Exécution directe : test de toutes les combinaisons et requêtes SQL
if __name__ == "__main__":
    prix = charger_prix()
    rendements = calculer_rendements(prix)

    chemin_base.parent.mkdir(exist_ok=True)
    connexion = sqlite3.connect(chemin_base)
    creer_table(connexion)

    for court in MOYENNES_COURTES:
        for long in MOYENNES_LONGUES:
            if court >= long:
                continue
            positions = calculer_positions(prix, court, long)
            valeur = simuler_portefeuille(rendements, positions, frais=FRAIS)
            for periode, (debut, fin) in PERIODES.items():
                m = mesurer(valeur[debut:fin])
                connexion.execute(
                    "INSERT INTO resultats VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (court, long, periode, m["rendement"], m["volatilite"], m["sharpe"], m["perte_max"]),
                )
    connexion.commit()

    print("Les 5 meilleures combinaisons sur la période d'apprentissage (2010-2018) :")
    top = pd.read_sql_query("""
        SELECT court, long, rendement, volatilite, sharpe, perte_max
        FROM resultats
        WHERE periode = 'apprentissage'
        ORDER BY sharpe DESC
        LIMIT 5
    """, connexion)
    print(top.to_string(index=False))

    meilleure = top.iloc[0]
    court, long = int(meilleure["court"]), int(meilleure["long"])

    print(f"\nLa meilleure ({court}/{long}) sur la période de test (2019-2026) :")
    test = pd.read_sql_query(
        "SELECT court, long, periode, rendement, volatilite, sharpe, perte_max "
        "FROM resultats WHERE court = ? AND long = ? ORDER BY periode",
        connexion, params=(court, long),
    )
    print(test.to_string(index=False))

    valeur_buy_hold = 1000 * (1 + rendements).cumprod()
    debut, fin = PERIODES["test"]
    print("\nBuy and hold sur la période de test (2019-2026) :")
    print(pd.DataFrame([mesurer(valeur_buy_hold[debut:fin])]).to_string(index=False))

    comparaison = pd.read_sql_query("""
        SELECT a.court, a.long,
               a.sharpe AS sharpe_apprentissage,
               t.sharpe AS sharpe_test
        FROM resultats a
        JOIN resultats t ON a.court = t.court AND a.long = t.long
        WHERE a.periode = 'apprentissage' AND t.periode = 'test'
        ORDER BY a.sharpe DESC
    """, connexion)
    comparaison.to_csv(chemin_base.parent / "optimisation.csv", index=False)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(comparaison["sharpe_apprentissage"], comparaison["sharpe_test"], color="#2a6fdb", s=60)
    for _, ligne in comparaison.iterrows():
        ax.annotate(f"{int(ligne['court'])}/{int(ligne['long'])}",
                    (ligne["sharpe_apprentissage"], ligne["sharpe_test"]),
                    textcoords="offset points", xytext=(6, 4), fontsize=9)
    ax.axhline(0, color="#888888", linewidth=1)
    ax.axvline(0, color="#888888", linewidth=1)
    ax.set_title("Ratio de Sharpe : apprentissage (2010-2018) vs test (2019-2026)")
    ax.set_xlabel("Sharpe sur la période d'apprentissage")
    ax.set_ylabel("Sharpe sur la période de test")
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(dossier_figures / "surapprentissage.png", dpi=150)
    plt.show()

    connexion.close()