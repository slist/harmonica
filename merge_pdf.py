"""Fusion des PDFs LilyPond avec page d'index et signets cliquables."""

import os
import re

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

from generate_index import parse_ly_metadata, title_sort_key

DOSSIER        = "output"
PARTITIONS_DIR = "partitions"
GAMMES_DIR     = "gammes"
GAMMES_DOSSIER = os.path.join(DOSSIER, "gammes")
SUFFIXES = ("_diatonique", "_chromatique", "_partition")


def base_de_pdf(pdf: str) -> str:
    """Extrait le nom de base d'un PDF (sans extension, suffixe ni numéro de page)."""
    nom = os.path.splitext(pdf)[0]
    for suffixe in SUFFIXES:
        nom = nom.removesuffix(suffixe)
    return re.sub(r'-\d+$', '', nom)


def construire_table_titres(src_dir: str) -> dict[str, str]:
    """Mappe le nom de base d'un fichier .ly vers le titre extrait des métadonnées."""
    table: dict[str, str] = {}
    if not os.path.isdir(src_dir):
        return table
    for fname in os.listdir(src_dir):
        if not fname.endswith(".ly"):
            continue
        base = fname[:-3]
        meta = parse_ly_metadata(os.path.join(src_dir, fname))
        table[base] = meta.get("title") or base
    return table


def titre_de_pdf(pdf: str, titres: dict[str, str]) -> str:
    base = base_de_pdf(pdf)
    return titres.get(base, base)


def creer_page_index(
    titre: str,
    liste_pdfs: list[str],
    fichier_sortie: str,
    titres: dict[str, str],
) -> list[tuple[int, tuple[float, float, float, float]]]:
    """Crée une page PDF élégante contenant la liste des fichiers.

    Retourne, pour chaque entrée de `liste_pdfs`, (index de page de l'index, rectangle de
    la ligne) afin d'y poser les liens cliquables une fois la fusion faite."""
    c = canvas.Canvas(fichier_sortie, pagesize=A4)
    largeur, hauteur = A4

    c.setFillColor(HexColor("#e0e0e0"))
    c.rect(0, hauteur - 80, largeur, 80, fill=1, stroke=0)
    c.setFillColor(HexColor("#000000"))

    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(largeur / 2, hauteur - 55, titre)

    c.setStrokeColor(HexColor("#999999"))
    c.setLineWidth(0.5)
    c.line(2 * cm, hauteur - 90, largeur - 2 * cm, hauteur - 90)

    c.setFont("Helvetica", 12)
    y = hauteur - 120
    page_index = 0
    zones: list[tuple[int, tuple[float, float, float, float]]] = []

    for numero, pdf in enumerate(liste_pdfs, start=1):
        texte = f"{numero:>2}. {titre_de_pdf(pdf, titres)}"
        c.drawString(2 * cm, y, texte)
        zones.append((page_index, (2 * cm, y - 4, largeur - 2 * cm, y + 12)))
        y -= 16
        if y < 80:
            c.showPage()
            page_index += 1
            c.setFont("Helvetica", 12)
            y = hauteur - 80

    c.save()
    return zones


def fusionner_avec_index(
    liste_pdfs: list[str],
    sortie: str,
    titre_index: str,
    titres: dict[str, str],
    base_dir: str = DOSSIER,
) -> None:
    """Fusionne une liste de PDFs en ajoutant une page d'index et des signets."""
    writer = PdfWriter()
    page_offset = 0

    index_pdf = os.path.join(base_dir, "temp_index.pdf")
    zones = creer_page_index(titre_index, liste_pdfs, index_pdf, titres)
    writer.append(index_pdf)
    page_offset += len(PdfReader(index_pdf).pages)
    cibles: dict[str, int] = {}  # PDF -> numéro (0-based) de sa première page dans le PDF fusionné

    for pdf in liste_pdfs:
        chemin_pdf = os.path.join(base_dir, pdf)
        try:
            reader = PdfReader(chemin_pdf)
            num_pages = len(reader.pages)
        except Exception as e:  # noqa: BLE001 — skip any unreadable PDF, keep merging the rest
            print(f"⚠️ Impossible de lire {pdf} : {e}")
            continue

        print(f"Ajout de {chemin_pdf} ({num_pages} pages)")
        writer.append(chemin_pdf)
        writer.add_outline_item(titre_de_pdf(pdf, titres), page_offset)
        cibles[pdf] = page_offset
        page_offset += num_pages

    # Liens cliquables de la page d'index vers le début de chaque partition
    for pdf, (page_index, rect) in zip(liste_pdfs, zones):
        if pdf in cibles:
            writer.add_annotation(
                page_number=page_index,
                annotation=Link(rect=rect, target_page_index=cibles[pdf], border=[0, 0, 0]),
            )

    try:
        writer.write(sortie)
    finally:
        os.remove(index_pdf)

    print(f"✅ PDF généré avec page d'index : {sortie}")


# --------- Partitions (chansons) ---------

titres_partitions = construire_table_titres(PARTITIONS_DIR)

# Partitions marquées hidden = "true" dans leur \header : exclues des PDF fusionnés
cachees = {
    f[:-3] for f in os.listdir(PARTITIONS_DIR)
    if f.endswith(".ly") and parse_ly_metadata(os.path.join(PARTITIONS_DIR, f))["hidden"]
}

fichiers = [f for f in os.listdir(DOSSIER) if base_de_pdf(f) not in cachees]


def est_suzuki5(pdf: str) -> bool:
    """Les fichiers "<base>-suzuki.ly" sont arrangés pour l'harmonica Suzuki 5
    trous et sont regroupés dans leur propre PDF plutôt que dans les 3 PDF
    généraux (qui, pour ces morceaux, ne feraient que doublonner les mêmes
    partitions)."""
    return base_de_pdf(pdf).endswith("-suzuki")


partitions_diat = sorted(
    (f for f in fichiers if f.endswith("_diatonique.pdf") and not est_suzuki5(f)),
    key=lambda f: title_sort_key(titre_de_pdf(f, titres_partitions)),
)
partitions_chro = sorted(
    (f for f in fichiers if f.endswith("_chromatique.pdf") and not est_suzuki5(f)),
    key=lambda f: title_sort_key(titre_de_pdf(f, titres_partitions)),
)
partitions_seules = sorted(
    (f for f in fichiers if f.endswith("_partition.pdf") and not est_suzuki5(f)),
    key=lambda f: title_sort_key(titre_de_pdf(f, titres_partitions)),
)
partitions_suzuki5 = sorted(
    (f for f in fichiers if f.endswith("_diatonique.pdf") and est_suzuki5(f)),
    key=lambda f: title_sort_key(titre_de_pdf(f, titres_partitions)),
)

fusionner_avec_index(
    partitions_diat,
    os.path.join(DOSSIER, "all_diatonique.pdf"),
    "Index des partitions pour harmonica diatonique",
    titres_partitions,
)

fusionner_avec_index(
    partitions_chro,
    os.path.join(DOSSIER, "all_chromatique.pdf"),
    "Index des partitions pour harmonica chromatique",
    titres_partitions,
)

fusionner_avec_index(
    partitions_seules,
    os.path.join(DOSSIER, "all_partition.pdf"),
    "Index des partitions",
    titres_partitions,
)

fusionner_avec_index(
    partitions_suzuki5,
    os.path.join(DOSSIER, "all_suzuki5.pdf"),
    "Index des partitions pour harmonica Suzuki 5 trous",
    titres_partitions,
)

# --------- Gammes ---------

if os.path.isdir(GAMMES_DOSSIER):
    titres_gammes = construire_table_titres(GAMMES_DIR)
    gammes_fichiers = os.listdir(GAMMES_DOSSIER)

    gammes_diat = sorted(
        (f for f in gammes_fichiers if f.endswith("_diatonique.pdf")),
        key=lambda f: title_sort_key(titre_de_pdf(f, titres_gammes)),
    )
    gammes_chro = sorted(
        (f for f in gammes_fichiers if f.endswith("_chromatique.pdf")),
        key=lambda f: title_sort_key(titre_de_pdf(f, titres_gammes)),
    )

    if gammes_diat:
        fusionner_avec_index(
            gammes_diat,
            os.path.join(GAMMES_DOSSIER, "all_gammes_diatonique.pdf"),
            "Gammes pour harmonica diatonique",
            titres_gammes,
            base_dir=GAMMES_DOSSIER,
        )

    if gammes_chro:
        fusionner_avec_index(
            gammes_chro,
            os.path.join(GAMMES_DOSSIER, "all_gammes_chromatique.pdf"),
            "Gammes pour harmonica chromatique",
            titres_gammes,
            base_dir=GAMMES_DOSSIER,
        )

print("🎶 Fusion terminée avec succès !")
