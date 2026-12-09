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
from datetime import datetime

# Reemplazado por fuentes asiáticas en inglés
RSS_URLS = [
    # --- Fuentes asiáticas originales ---
    "https://www.channelnewsasia.com/api/v1/rss-outbound-feed?_format=xml",
    "https://www.japantimes.co.jp/feed/",

    # --- Asia / economía / tecnología ---
    "https://asia.nikkei.com/rss/feed/nar",                                  # Nikkei Asia (general, incluye business/tech)
    "https://www.scmp.com/rss/318208/feed/",                                 # SCMP Business
    "https://www.scmp.com/rss/36/feed/",                                     # SCMP Tech
    "https://www.bangkokpost.com/rss/data/business.xml",                     # Bangkok Post Business
    "https://www.bangkokpost.com/rss/data/tech.xml",                         # Bangkok Post Tech
    "https://www.thehindu.com/business/feeder/default.rss",                  # The Hindu Business
    "https://www.thehindu.com/sci-tech/technology/feeder/default.rss",       # The Hindu Tech
    "https://economictimes.indiatimes.com/industry/rssfeeds/13352306.cms",   # Economic Times Industry
    "https://economictimes.indiatimes.com/tech/rssfeeds/13357270.cms",       # Economic Times Tech
    "https://www.business-standard.com/rss/technology-108.rss",              # Business Standard Tech
    "https://www.business-standard.com/rss/economy-102.rss",                 # Business Standard Economy

    # --- Globales tecnológicas / económicas (gratuitas, sin auth) ---
    "https://feeds.arstechnica.com/arstechnica/technology-lab",              # Ars Technica Tech Lab
    "https://feeds.arstechnica.com/arstechnica/index",                       # Ars Technica (general)
    "https://www.technologyreview.com/feed/",                                # MIT Technology Review
    "https://spectrum.ieee.org/feeds/feed.rss",                              # IEEE Spectrum (ingeniería)
    "https://www.economist.com/business/rss.xml",                            # The Economist Business
    "https://www.economist.com/finance-and-economics/rss.xml",               # The Economist Finance
    "https://feeds.bbci.co.uk/news/business/rss.xml",                        # BBC Business
    "https://feeds.bbci.co.uk/news/technology/rss.xml",                      # BBC Technology
    "https://www.reutersagency.com/feed/?best-topics=tech&post_type=best",   # Reuters Tech (si responde)
    "https://www.engadget.com/rss.xml",                                      # Engadget
    "https://www.theverge.com/rss/index.xml",                                # The Verge
    "https://feeds.feedburner.com/TechCrunch/",                              # TechCrunch
]

# Palabras clave para filtrar por tema (economía, tecnología, ingeniería)
TOPIC_KEYWORDS = [
    # Economía / finanzas
    "econom", "financ", "market", "trade", "gdp", "inflation", "invest",
    "stock", "bond", "bank", "fiscal", "monetary", "tariff", "export",
    "import", "revenue", "profit", "merger", "acquisition", "ipo",
    "supply chain", "manufactur", "industry", "business",
    # Tecnología
    "tech", "software", "hardware", "ai ", "artificial intelligence",
    "semiconductor", "chip", "cloud", "cyber", "digital", "startup",
    "robot", "automation", "data", "algorithm", "platform", "app ",
    "internet", "5g", "quantum", "blockchain", "crypto",
    # Ingeniería
    "engineer", "engineering", "infrastructure", "construction",
    "energy", "renewable", "solar", "wind", "nuclear", "grid",
    "transport", "rail", "aviation", "aerospace", "defense",
    "material", "mechanical", "electrical", "civil", "structural",
]

def is_relevant(text):
    """Devuelve True si el texto contiene al menos una keyword temática."""
    low = text.lower()
    return any(kw in low for kw in TOPIC_KEYWORDS)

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


fecha = datetime.now().strftime("%Y-%m-%d")
pdf_filename = f"noticias_{fecha}.pdf"
all_entries = []
seen_titles = set()
for url in RSS_URLS:
    print(f"Obteniendo RSS: {url}")
    try:
        feed = feedparser.parse(url)
        if not feed.entries:
            print("  ⚠️ No se obtuvieron noticias, se omite esta fuente")
            continue
        valid_count = 0
        for entry in feed.entries[:3]:  # Cada fuente toma 5 noticias válidas, total aproximadamente 20
            if valid_count >= 3:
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

            # Filtro temático: solo economía, tecnología e ingeniería
            if not is_relevant(title) and not is_relevant(full_text or ""):
                print(f"    ⏭️ Tema no relevante, se omite: {title[:50]}...")
                continue

            # Evitar duplicados por título
            if title.lower() in seen_titles:
                continue
            seen_titles.add(title.lower())

            all_entries.append({"title": title, "body": full_text})
            valid_count += 1
            time.sleep(random.uniform(0.5, 1.0))  # Intervalo aleatorio, reduce el riesgo de bloqueo
    except Exception as e:
        print(f"  ❌ Error al procesar la fuente: {e}")

all_entries = all_entries[:20]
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
print(f"PDF generado: {pdf_filename}")