# Calcule les mesures de performance et de risque à partir de la valeur d'un portefeuille
from pathlib import Path
import numpy as np
import pandas as pd
from data_loader import charger_prix
from returns import calculer_rendements
from strategy import calculer_positions
from backtest import simuler_portefeuille

JOURS_PAR_AN = 252


def rendement_annuel(valeur):
    """Renvoie le rendement moyen par an, en tenant compte de la composition des gains."""
    nb_annees = (len(valeur) - 1) / JOURS_PAR_AN
    return (valeur.iloc[-1] / valeur.iloc[0]) ** (1 / nb_annees) - 1


def volatilite_annuelle(valeur):
    """Renvoie l'écart-type des rendements journaliers du portefeuille, ramené à un an."""
    rendements = valeur.pct_change().dropna()
    return rendements.std() * np.sqrt(JOURS_PAR_AN)


def ratio_sharpe(valeur):
    """Renvoie le rendement annuel par unité de risque (taux sans risque supposé nul)."""
    return rendement_annuel(valeur) / volatilite_annuelle(valeur)


def perte_maximale(valeur):
    """Renvoie la pire baisse entre un sommet et un creux qui le suit (nombre négatif)."""
    sommet = valeur.cummax()
    baisse = valeur / sommet - 1
    return baisse.min()


# Exécution directe : tableau des mesures pour la stratégie et le buy and hold
if __name__ == "__main__":
    prix = charger_prix()
    rendements = calculer_rendements(prix)
    positions = calculer_positions(prix)

    portefeuilles = {
        "Stratégie 20/100": simuler_portefeuille(rendements, positions),
        "Buy and hold": 1000 * (1 + rendements).cumprod(),
    }

    lignes = []
    for nom, valeur in portefeuilles.items():
        lignes.append({
            "Portefeuille": nom,
            "Rendement annuel (%)": round(rendement_annuel(valeur) * 100, 2),
            "Volatilité annuelle (%)": round(volatilite_annuelle(valeur) * 100, 2),
            "Ratio de Sharpe": round(ratio_sharpe(valeur), 2),
            "Perte maximale (%)": round(perte_maximale(valeur) * 100, 2),
        })

    tableau = pd.DataFrame(lignes)
    print(tableau.to_string(index=False))

    dossier_resultats = Path(__file__).parent.parent / "resultats"
    dossier_resultats.mkdir(exist_ok=True)
    tableau.to_csv(dossier_resultats / "mesures.csv", index=False)