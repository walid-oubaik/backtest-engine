# Simule la valeur du portefeuille jour après jour : stratégie et buy and hold
from pathlib import Path
import matplotlib.pyplot as plt
from data_loader import charger_prix
from returns import calculer_rendements
from strategy import calculer_positions

dossier_figures = Path(__file__).parent.parent / "figures"


def simuler_portefeuille(rendements, positions, capital_initial=1000, frais=0.0):
    """Renvoie la valeur du portefeuille chaque jour : la position décidée la veille s'applique au rendement du jour.
    frais : coût de chaque achat ou vente, en fraction du capital (0.001 = 0,1 %)."""
    positions_appliquees = positions.shift(1)
    changements = positions_appliquees.diff().abs().fillna(0)
    rendements_strategie = (positions_appliquees * rendements - frais * changements).dropna()
    valeur = capital_initial * (1 + rendements_strategie).cumprod()
    return valeur


# Exécution directe : simulation et courbes de capital
if __name__ == "__main__":
    prix = charger_prix()
    rendements = calculer_rendements(prix)
    positions = calculer_positions(prix)

    valeur_strategie = simuler_portefeuille(rendements, positions)
    valeur_buy_hold = 1000 * (1 + rendements).cumprod()

    print("Valeur finale stratégie (€) :", round(valeur_strategie.iloc[-1], 2))
    print("Valeur finale buy and hold (€) :", round(valeur_buy_hold.iloc[-1], 2))

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(valeur_buy_hold, color="#888888", linewidth=1.2, label="Buy and hold")
    ax.plot(valeur_strategie, color="#2a6fdb", linewidth=1.5, label="Stratégie 20/100")
    ax.set_title("Évolution de 1 000 € investis sur le CAC 40 (2010-2026)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Valeur du portefeuille (€)")
    ax.legend()
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(dossier_figures / "courbes_capital.png", dpi=150)
    plt.show()