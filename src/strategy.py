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

# Exécution directe : vérification et visualisation de la stratégie
if __name__ == "__main__":
    prix = charger_prix()
    positions = calculer_positions(prix)

    print("Jours investis (%) :", round(positions.mean() * 100, 1))
    print("Nombre de changements de position :", int(positions.diff().abs().sum()))

    mm20 = moyenne_mobile(prix, 20)
    mm100 = moyenne_mobile(prix, 100)
    periode = slice("2019-01-01", "2021-12-31")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(prix[periode], color="#444444", linewidth=1, label="Prix de clôture")
    ax.plot(mm20[periode], color="#2a6fdb", linewidth=1.5, label="Moyenne 20 jours")
    ax.plot(mm100[periode], color="#e07b00", linewidth=1.5, label="Moyenne 100 jours")
    ax.set_title("CAC 40 : prix et moyennes mobiles (2019-2021)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Points")
    ax.legend()
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(dossier_figures / "moyennes_mobiles.png", dpi=150)
    plt.show()