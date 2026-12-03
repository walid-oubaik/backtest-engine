# Compare les pertes (drawdown) de la stratégie et du buy and hold
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from data_loader import charger_prix
from returns import calculer_rendements
from strategy import calculer_positions
from backtest import simuler_portefeuille

dossier_projet = Path(__file__).parent.parent
dossier_figures = dossier_projet / "figures"
dossier_resultats = dossier_projet / "resultats"


def serie_pertes(valeur):
    """Renvoie, pour chaque jour, la baisse par rapport au plus haut atteint jusque-là."""
    return valeur / valeur.cummax() - 1


def periode_perte_maximale(valeur):
    """Renvoie les dates du sommet, du creux et du retour au sommet (None si jamais) de la pire perte."""
    date_creux = serie_pertes(valeur).idxmin()
    date_sommet = valeur[:date_creux].idxmax()
    apres_creux = valeur[date_creux:]
    retour = apres_creux[apres_creux >= valeur[date_sommet]]
    date_retour = retour.index[0] if len(retour) > 0 else None
    return date_sommet, date_creux, date_retour