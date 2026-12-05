# Mesure l'impact des frais de transaction sur la stratégie 20/100
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from data_loader import charger_prix
from returns import calculer_rendements
from strategy import calculer_positions
from backtest import simuler_portefeuille
from metrics import rendement_annuel, volatilite_annuelle, ratio_sharpe, perte_maximale

dossier_projet = Path(__file__).parent.parent
dossier_figures = dossier_projet / "figures"
dossier_resultats = dossier_projet / "resultats"

NIVEAUX_FRAIS = [0.0, 0.0005, 0.001, 0.002]
COULEURS = ["#9ec5f8", "#5a9cf0", "#2a6fdb", "#163f8a"]


# Exécution directe : tableau des mesures et courbes de capital pour plusieurs niveaux de frais
if __name__ == "__main__":
    prix = charger_prix()
    rendements = calculer_rendements(prix)
    positions = calculer_positions(prix)

    fig, ax = plt.subplots(figsize=(10, 5))
    lignes = []
    for frais, couleur in zip(NIVEAUX_FRAIS, COULEURS):
        valeur = simuler_portefeuille(rendements, positions, frais=frais)
        lignes.append({
            "Frais par transaction (%)": frais * 100,
            "Valeur finale (€)": round(valeur.iloc[-1], 2),
            "Rendement annuel (%)": round(rendement_annuel(valeur) * 100, 2),
            "Volatilité annuelle (%)": round(volatilite_annuelle(valeur) * 100, 2),
            "Ratio de Sharpe": round(ratio_sharpe(valeur), 2),
            "Perte maximale (%)": round(perte_maximale(valeur) * 100, 2),
        })
        ax.plot(valeur, color=couleur, linewidth=1.3, label=f"Frais {frais * 100:.2f} %")

    tableau = pd.DataFrame(lignes)
    print(tableau.to_string(index=False))
    dossier_resultats.mkdir(exist_ok=True)
    tableau.to_csv(dossier_resultats / "impact_frais.csv", index=False)

    ax.axhline(1000, color="#888888", linewidth=1, linestyle="--", label="Capital initial")
    ax.set_title("Stratégie 20/100 : effet des frais de transaction (2010-2026)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Valeur du portefeuille (€)")
    ax.legend()
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(dossier_figures / "impact_frais.png", dpi=150)
    plt.show()