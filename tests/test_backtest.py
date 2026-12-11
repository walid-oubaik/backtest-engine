# Tests automatisés : vérifient les calculs sur de petits exemples dont on connaît la réponse
import pandas as pd
import pytest
from returns import calculer_rendements
from strategy import calculer_positions
from backtest import simuler_portefeuille
from metrics import rendement_annuel, perte_maximale


def serie(valeurs):
    """Crée une série de prix datée (un jour de bourse par valeur) à partir d'une liste."""
    dates = pd.bdate_range("2024-01-01", periods=len(valeurs))
    return pd.Series(valeurs, index=dates, dtype=float)


def test_rendements():
    """De 100 à 110 : +10 %, puis de 110 à 99 : -10 %."""
    rendements = calculer_rendements(serie([100, 110, 99]))
    assert list(rendements) == pytest.approx([0.10, -0.10])


def test_positions():
    """Prix qui monte toujours : la moyenne courte finit au-dessus de la longue, donc position 1."""
    positions = calculer_positions(serie(range(1, 11)), court=2, long=4)
    assert list(positions.iloc[:3]) == [0, 0, 0]
    assert positions.iloc[-1] == 1


def test_toujours_investi_egal_buy_and_hold():
    """Toujours investi et sans frais : la stratégie doit donner exactement le buy and hold."""
    prix = serie([100, 110, 99, 120])
    rendements = calculer_rendements(prix)
    valeur = simuler_portefeuille(rendements, serie([1, 1, 1, 1]))
    assert valeur.iloc[-1] == pytest.approx(1000 * 120 / 100)


def test_pas_de_biais_d_anticipation():
    """La position décidée un jour ne s'applique qu'au rendement du lendemain."""
    prix = serie([100, 110, 121])
    rendements = calculer_rendements(prix)
    valeur = simuler_portefeuille(rendements, serie([0, 1, 1]))
    assert valeur.iloc[-1] == pytest.approx(1100)


def test_frais():
    """Prix constant et un seul achat : on perd exactement les frais, 0,1 % de 1000 €."""
    prix = serie([100, 100, 100, 100])
    rendements = calculer_rendements(prix)
    valeur = simuler_portefeuille(rendements, serie([0, 1, 1, 1]), frais=0.001)
    assert valeur.iloc[-1] == pytest.approx(999)


def test_perte_maximale():
    """Sommet à 120, creux à 90 : la pire baisse vaut (90 - 120) / 120 = -25 %."""
    assert perte_maximale(serie([100, 120, 90, 130])) == pytest.approx(-0.25)


def test_rendement_annuel():
    """Un portefeuille qui double en exactement un an (252 jours) a un rendement annuel de 100 %."""
    valeur = serie([100 * 2 ** (jour / 252) for jour in range(253)])
    assert rendement_annuel(valeur) == pytest.approx(1.0)