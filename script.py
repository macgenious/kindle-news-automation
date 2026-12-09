import feedparser
import requests
import trafilatura
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether
import re
import time
import random

# Reemplazado por fuentes asiáticas en inglés
RSS_URLS = [
    "https://asia.nikkei.com/rss/feed/nar",
    "https://www.scmp.com/rss/91/feed/",
    "https://www.channelnewsasia.com/api/v1/rss-outbound-feed?_format=xml",
    "https://www.japantimes.co.jp/feed/",
]

# Encabezados más completos, reducen la probabilidad de ser identificado como bot
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,es;q=0.8",
    "Referer": "https://www.google.com/",
}

BOILERPLATE = [
    r"Advertisement",
    r"\d+-MIN READ\d*-MIN(\s*Listen)?",
    r"With your current subscription plan.*",
    r"©\s*\w+",
    r"\(Photo by[^)]*\)",
    r"\(Source photos? by[^)]*\)",
]

def clean_body(text):
    for pat in BOILERPLATE:
        text = re.sub(pat, "", text, flags=re.I)
    return re.sub(r"\s+", " ", text).strip()


all_entries = []
for url in RSS_URLS:
    print(f"Obteniendo RSS: {url}")
    try:
        feed = feedparser.parse(url)
        if not feed.entries:
            print("  ⚠️ No se obtuvieron noticias, se omite esta fuente")
            continue
        valid_count = 0
        for entry in feed.entries[:5]:  # Cada fuente toma 5 noticias válidas, total aproximadamente 20
            if valid_count >= 5:
                break
            title = entry.get("title", "Sin título")
            link = entry.get("link", "")
            rss_summary = entry.get("summary", "")

            full_text = ""
            if link:
                try:
                    print(f"  Extrayendo cuerpo: {title[:50]}...")
                    resp = requests.get(link, headers=HEADERS, timeout=12)
                    resp.raise_for_status()
                    extracted = clean_body(trafilatura.extract(resp.text))
                    if extracted:
                        extracted = extracted.strip()
                    if extracted and 600 <= len(extracted) <= 1200:
                        full_text = extracted
                        print(f"    ✅ Obtenidos {len(full_text)} caracteres")
                    else:
                        print(f"    ⚠️ Extracción insuficiente ({len(extracted or '')} chars), probando RSS")
                except Exception as e:
                    print(f"    ❌ Extracción fallida: {e}")

            if not full_text:
                clean = re.sub(r'<[^>]+>', '', rss_summary).strip()
                if clean and len(clean) >= 600 and len(clean) <= 1200:
                    full_text = clean
                    print(f"    ✅ Usando resumen RSS ({len(clean)} chars)")
                else:
                    print(f"    ⏭️ Sin cuerpo válido ({len(clean)} chars), se omite: {title[:50]}...")
                    continue  # No se añade a all_entries, se pasa a la siguiente

            all_entries.append({"title": title, "body": full_text})
            valid_count += 1
            time.sleep(random.uniform(0.5, 1.0))  # Intervalo aleatorio, reduce el riesgo de bloqueo
    except Exception as e:
        print(f"  ❌ Error al procesar la fuente: {e}")

all_entries = all_entries[:15]
print(f"\nTotal de noticias a escribir en el PDF: {len(all_entries)}")

if not all_entries:
    print("No se obtuvo ninguna noticia. Verifica la red o la URL del RSS.")
    exit()

# Generación del PDF (igual que antes)
doc = SimpleDocTemplate("noticias_asia.pdf", pagesize=A4,
                        leftMargin=2*cm, rightMargin=2*cm,
                        topMargin=2*cm, bottomMargin=2*cm)

styles = getSampleStyleSheet()
title_style = ParagraphStyle('NewsTitle', parent=styles['Heading3'],
                             fontName='Helvetica-Bold', fontSize=12, leading=16, spaceAfter=4)
body_style = ParagraphStyle('NewsBody', parent=styles['Normal'],
                            fontName='Helvetica', fontSize=9.5, leading=13, spaceAfter=10)

story = []
for i, news in enumerate(all_entries, start=1):
    title_p = Paragraph(f"{i}. {news['title']}", title_style)
    safe_body = news["body"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    body_p = Paragraph(safe_body, body_style)
    # Clave: envolver con KeepTogether, evitar que una noticia se divida entre páginas
    story.append(KeepTogether([title_p, body_p, Spacer(1, 0.4*cm)]))

doc.build(story)
print("PDF generado: noticias_asia.pdf")