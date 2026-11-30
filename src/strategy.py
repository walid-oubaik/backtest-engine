# Calcule les moyennes mobiles et la position de la stratégie (1 = investi, 0 = pas investi)
from pathlib import Path
import matplotlib.pyplot as plt
from data_loader import charger_prix

dossier_figures = Path(__file__).parent.parent / "figures"


def moyenne_mobile(prix, n):
    """Renvoie, pour chaque jour, la moyenne des n derniers prix de clôture."""
    return prix.rolling(n).mean()


def calculer_positions(prix, court=20, long=100):
    """Renvoie 1 les jours où la moyenne courte est au-dessus de la longue, 0 sinon."""
    mm_courte = moyenne_mobile(prix, court)
    mm_longue = moyenne_mobile(prix, long)
    positions = (mm_courte > mm_longue).astype(int)
    return positions