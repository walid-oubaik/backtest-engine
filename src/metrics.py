import numpy as np
from data_loader import charger_prix
from returns import calculer_rendements
from strategy import calculer_positions
from backtest import simuler_portefeuille

JOURS_PAR_AN = 252


def rendement_annuel(valeur):
    nb_annees = (len(valeur) - 1) / JOURS_PAR_AN
    return (valeur.iloc[-1] / valeur.iloc[0]) ** (1 / nb_annees) - 1


def volatilite_annuelle(valeur):
    rendements = valeur.pct_change().dropna()
    return rendements.std() * np.sqrt(JOURS_PAR_AN)


def ratio_sharpe(valeur):
    return rendement_annuel(valeur) / volatilite_annuelle(valeur)


def perte_maximale(valeur):
    sommet = valeur.cummax()
    baisse = valeur / sommet - 1
    return baisse.min()