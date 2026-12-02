# Calcule les mesures de performance et de risque à partir de la valeur d'un portefeuille
import numpy as np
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
