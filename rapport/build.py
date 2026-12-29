"""Genere rapport/Rapport_TP2_Kafka_KARMAS_BAZZA.pdf (Edge sans interface).  Usage : python rapport/build.py"""
import os, pathlib, subprocess, time
import recadrer
from pypdf import PdfReader
ICI = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PDF = ICI / "Rapport_TP2_Kafka_KARMAS_BAZZA.pdf"
recadrer.main()
PDF.unlink(missing_ok=True)
subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                f"--user-data-dir={pathlib.Path(os.environ['TEMP']) / 'edge_pdf_tp2'}",
                f"--print-to-pdf={PDF}", (ICI / "rapport.html").as_uri()], check=True, timeout=120)
for _ in range(60):
    if PDF.exists() and PDF.stat().st_size: break
    time.sleep(1)
time.sleep(1)
n = len(PdfReader(str(PDF)).pages)
print(PDF.name, n, "pages", PDF.stat().st_size // 1024, "Ko")
assert n <= 3, "le rapport depasse 3 pages"
