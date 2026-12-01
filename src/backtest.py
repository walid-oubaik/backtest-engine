# Simule la valeur du portefeuille jour après jour : stratégie et buy and hold
from pathlib import Path
import matplotlib.pyplot as plt
from data_loader import charger_prix
from returns import calculer_rendements
from strategy import calculer_positions

dossier_figures = Path(__file__).parent.parent / "figures"


def simuler_portefeuille(rendements, positions, capital_initial=1000):
    """Renvoie la valeur du portefeuille chaque jour : la position décidée la veille s'applique au rendement du jour."""
    rendements_strategie = (positions.shift(1) * rendements).dropna()
    valeur = capital_initial * (1 + rendements_strategie).cumprod()
    return valeur