# Teste plusieurs combinaisons de moyennes mobiles : choix sur 2010-2018, validation sur 2019-2026
from pathlib import Path
import sqlite3
import pandas as pd
from data_loader import charger_prix
from returns import calculer_rendements
from strategy import calculer_positions
from backtest import simuler_portefeuille
from metrics import rendement_annuel, volatilite_annuelle, ratio_sharpe, perte_maximale

chemin_base = Path(__file__).parent.parent / "resultats" / "backtests.db"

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