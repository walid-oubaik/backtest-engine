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
# Exécution directe : graphique des pertes et périodes de perte maximale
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
        sommet, creux, retour = periode_perte_maximale(valeur)
        lignes.append({
            "Portefeuille": nom,
            "Sommet": sommet.date(),
            "Creux": creux.date(),
            "Perte maximale (%)": round(serie_pertes(valeur).min() * 100, 2),
            "Durée de la baisse (jours)": (creux - sommet).days,
            "Retour au sommet": retour.date() if retour is not None else "jamais",
        })

    tableau = pd.DataFrame(lignes)
    print(tableau.to_string(index=False))
    dossier_resultats.mkdir(exist_ok=True)
    tableau.to_csv(dossier_resultats / "pertes_maximales.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 5))
    couleurs = {"Stratégie 20/100": "#2a6fdb", "Buy and hold": "#888888"}
    for nom, valeur in portefeuilles.items():
        pertes = serie_pertes(valeur) * 100
        ax.plot(pertes, color=couleurs[nom], linewidth=1.2, label=nom)
        ax.fill_between(pertes.index, pertes, 0, color=couleurs[nom], alpha=0.15)
    ax.set_title("Baisse par rapport au plus haut précédent (2010-2026)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Baisse (%)")
    ax.legend(loc="lower left")
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(dossier_figures / "pertes.png", dpi=150)
    plt.show()
