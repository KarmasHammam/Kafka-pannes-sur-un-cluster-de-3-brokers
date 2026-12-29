"""Recadre les captures (vraies fenetres de terminal) pour le rapport. Aucune retouche du contenu."""
import pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "rapport" / "img"; OUT.mkdir(exist_ok=True)
L = 23  # hauteur d'une ligne de terminal, en pixels
# nom : (capture, premiere ligne, derniere ligne, largeur)
VUES = {
    "e1": ("essai1/01_cluster_sain_describe.png", 9, 17, 1640),
    "e3": ("essai1/03_panne1_describe.png", 0, 12, 1640),
    "e4a": ("essai1/06_panne2_describe.png", 0, 12, 1640),
    "e4b": ("essai1/05_panne2_flux.png", 0, 23, 1830),
    "e5": ("essai1/08_retour_verifier.png", 0, 19, 1640),
    "e6a": ("10_trois_consommateurs.png", 0, 16, 1200),
    "e6b": ("11_deux_consommateurs.png", 0, 8, 1200),
    "e6c": ("12_huit_consommateurs.png", 0, 10, 1300),
}
def main():
    for nom, (src, a, b, w) in VUES.items():
        im = Image.open(ROOT / "captures" / src).convert("RGB")
        im.crop((12, 61 + a * L, w, min(61 + b * L + 3, im.height - 12))).save(OUT / f"{nom}.png")
if __name__ == "__main__":
    main()
