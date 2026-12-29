"""Genere les deux versions du rapport a partir de rapport.html (Edge sans interface).

Usage : python rapport/build.py
  Rapport_TP2_Kafka_KARMAS_BAZZA.pdf             page de garde + 3 pages
  Rapport_TP2_Kafka_KARMAS_BAZZA_sans_garde.pdf  3 pages
"""
import io, os, pathlib, re, subprocess, time
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
import recadrer

ICI = pathlib.Path(__file__).resolve().parent
TMP = pathlib.Path(os.environ["TEMP"])
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BLEU = (0.122, 0.22, 0.392)


def imprimer(source, pdf):
    page = ICI / "_tmp.html"                      # a cote de img/ pour les chemins relatifs
    page.write_text(source, encoding="utf-8")
    pdf.unlink(missing_ok=True)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                    f"--user-data-dir={TMP / 'edge_pdf_tp2'}", f"--print-to-pdf={pdf}", page.as_uri()],
                   check=True, timeout=120)
    for _ in range(60):
        if pdf.exists() and pdf.stat().st_size:
            break
        time.sleep(1)
    time.sleep(1)
    page.unlink()


def habiller(brut, final, garde):
    """En-tete, pied de page et numeros, sauf sur la page de garde."""
    w = PdfWriter(clone_from=str(brut)); W, H = A4
    corps = w.pages[1:] if garde else w.pages[:]
    assert len(corps) <= 3, f"contenu sur {len(corps)} pages"
    for i, page in enumerate(corps, 1):
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=A4)
        c.setStrokeColorRGB(*BLEU); c.setLineWidth(0.5)
        c.line(18 * mm, H - 15 * mm, W - 18 * mm, H - 15 * mm); c.line(18 * mm, 14 * mm, W - 18 * mm, 14 * mm)
        c.setFont("Times-Bold", 8.5); c.setFillColorRGB(*BLEU)
        c.drawString(18 * mm, H - 12.5 * mm, "TP 02 - Apache Kafka : pannes sur un cluster de 3 brokers")
        c.drawRightString(W - 18 * mm, 10 * mm, f"Page {i} sur {len(corps)}")
        c.setFont("Times-Italic", 8.5); c.setFillColorRGB(0.35, 0.35, 0.35)
        c.drawRightString(W - 18 * mm, H - 12.5 * mm, "Module Cluster Big Data, Pr. ZILI Hassan")
        c.drawString(18 * mm, 10 * mm, "KARMAS Hammam, BAZZA Mohamed Amine")
        c.save(); buf.seek(0)
        page.merge_page(PdfReader(buf).pages[0])
    w.add_metadata({"/Title": "TP 02 - Apache Kafka : pannes sur un cluster de 3 brokers",
                    "/Author": "KARMAS Hammam, BAZZA Mohamed Amine"})
    w.write(str(final))
    print(final.name, len(w.pages), "pages", final.stat().st_size // 1024, "Ko")


recadrer.main()
html = (ICI / "rapport.html").read_text(encoding="utf-8")
sans = lambda bloc, s: re.sub(f"<!--{bloc}-->.*?<!--/{bloc}-->", "", s, flags=re.S)
base = "Rapport_TP2_Kafka_KARMAS_BAZZA"
for garde, nom, source in ((True, base, sans("ENTETE", html)), (False, base + "_sans_garde", sans("GARDE", html))):
    brut = TMP / f"{nom}_brut.pdf"
    imprimer(source, brut)
    habiller(brut, ICI / f"{nom}.pdf", garde)
