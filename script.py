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


    # ==========================================================
    # ASIA-PACÍFICO
    # ==========================================================
    "https://www.channelnewsasia.com/api/v1/rss-outbound-feed?_format=xml",
    "https://www.japantimes.co.jp/feed/",
    "https://feeds.bbci.co.uk/news/world/asia/rss.xml",
    "https://www.aljazeera.com/xml/rss/all.xml",
    "https://www.theguardian.com/world/asia/rss",
    "https://www.abc.net.au/news/feed/45910/rss.xml",

    # ==========================================================
    # ASIA: ECONOMÍA Y TECNOLOGÍA
    # ==========================================================
    "https://asia.nikkei.com/rss/feed/nar",
    "https://www.scmp.com/rss/318208/feed/",
    "https://www.scmp.com/rss/36/feed/",
    "https://www.bangkokpost.com/rss/data/business.xml",
    "https://www.bangkokpost.com/rss/data/tech.xml",
    "https://www.thehindu.com/business/feeder/default.rss",
    "https://www.thehindu.com/sci-tech/technology/feeder/default.rss",
    "https://economictimes.indiatimes.com/industry/rssfeeds/13352306.cms",
    "https://economictimes.indiatimes.com/tech/rssfeeds/13357270.cms",
    "https://www.business-standard.com/rss/technology-108.rss",
    "https://www.business-standard.com/rss/economy-102.rss",

    # ==========================================================
    # ECONOMÍA Y MERCADOS INTERNACIONALES
    # ==========================================================
    "https://www.theguardian.com/business/rss",
    "https://feeds.bbci.co.uk/news/business/rss.xml",
    "https://www.economist.com/business/rss.xml",
    "https://www.economist.com/finance-and-economics/rss.xml",
    "https://feeds.bloomberg.com/economics/news.rss",
    "https://feeds.bloomberg.com/industries/news.rss",
    "https://www.federalreserve.gov/feeds/press_all.xml",
    "https://www.federalreserve.gov/feeds/press_monetary.xml",
    "https://www.ecb.europa.eu/rss/press.html",
    "https://www.wto.org/library/rss/latest_news_e.xml",
    "https://ec.europa.eu/eurostat/api/dissemination/catalogue/rss/en/statistics-update.rss",

    # ==========================================================
    # TECNOLOGÍA E INFORMÁTICA
    # ==========================================================
    "https://feeds.arstechnica.com/arstechnica/technology-lab",
    "https://feeds.arstechnica.com/arstechnica/index",
    "https://www.technologyreview.com/feed/",
    "https://spectrum.ieee.org/feeds/feed.rss",
    "https://www.theguardian.com/technology/rss",
    "https://www.wired.com/feed/rss",
    "https://rss.slashdot.org/Slashdot/slashdotMain",
    "https://www.theregister.com/headlines.atom",
    "https://openai.com/news/rss.xml",
    "https://www.artificialintelligence-news.com/feed/",
    "https://www.marktechpost.com/feed/",
    "https://machinelearningmastery.com/blog/feed/",
    "https://www.engadget.com/rss.xml",
    "https://www.theverge.com/rss/index.xml",
    "https://feeds.feedburner.com/TechCrunch/",

    # ==========================================================
    # CIENCIA, INGENIERÍA E INDUSTRIA
    # ==========================================================
    "https://phys.org/rss-feed/",
    "https://www.sciencedaily.com/rss/all.xml",
    "https://www.sciencedaily.com/rss/top/science.xml",
    "https://www.sciencedaily.com/rss/top/technology.xml",
    "https://www.sciencedaily.com/rss/top/environment.xml",
    "https://www.jpl.nasa.gov/feeds/news/",

    # ==========================================================
    # INFORMACIÓN INTERNACIONAL GENERAL
    # ==========================================================
    "https://rss.dw.com/xml/rss-en-all",
    "https://www.euronews.com/rss",
    "https://www.france24.com/en/rss",
]


TOPIC_KEYWORDS = {

    # ==========================================================
    # 1. ECONOMÍA Y MACROECONOMÍA
    # ==========================================================
    "economics": [
        "econom", "macroeconom", "microeconom",
        "gross domestic product", "gdp", "gdp growth",
        "economic growth", "economic slowdown",
        "economic outlook", "economic forecast",
        "recession", "stagflation", "productivity",
        "consumer spending", "household spending",
        "purchasing power", "cost of living",
        "consumer confidence", "business confidence",
        "labor market", "unemployment", "employment",
        "wage growth", "income inequality",
        "inflation", "deflation", "disinflation",
        "producer prices", "consumer prices",
        "interest rate", "central bank",
        "monetary policy", "fiscal policy",
        "government spending", "public debt",
        "sovereign debt", "budget deficit",
        "government bonds", "treasury bonds",
        "taxation", "tax reform"
    ],

    # ==========================================================
    # 2. MERCADOS FINANCIEROS E INVERSIÓN
    # ==========================================================
    "finance": [
        "stock market", "equity market", "stock exchange",
        "share price", "stock price", "equities",
        "bond market", "fixed income", "yield",
        "dividend", "market capitalization",
        "initial public offering", "ipo",
        "merger", "acquisition", "takeover",
        "venture capital", "private equity",
        "hedge fund", "asset management",
        "investment fund", "etf", "index fund",
        "portfolio", "capital allocation",
        "corporate earnings", "quarterly earnings",
        "revenue growth", "net profit", "operating margin",
        "banking sector", "commercial bank",
        "credit market", "liquidity",
        "foreign exchange", "forex",
        "currency depreciation", "currency appreciation",
        "capital flows", "financial stability",
        "bankruptcy", "insolvency"
    ],

    # ==========================================================
    # 3. COMERCIO INTERNACIONAL Y GEOPOLÍTICA ECONÓMICA
    # ==========================================================
    "international_trade": [
        "international trade", "global trade",
        "trade agreement", "trade war",
        "trade deficit", "trade surplus",
        "tariff", "customs duty", "export",
        "import", "protectionism",
        "free trade", "supply chain",
        "global supply chain", "logistics",
        "shipping industry", "maritime trade",
        "foreign direct investment", "fdi",
        "industrial policy", "economic sanctions",
        "trade restrictions", "trade barriers",
        "nearshoring", "reshoring", "offshoring",
        "trade route", "container shipping",
        "port infrastructure"
    ],

    # ==========================================================
    # 4. EMPRESAS, INDUSTRIA Y NEGOCIOS
    # ==========================================================
    "business_industry": [
        "manufacturing", "industrial production",
        "industrial output", "factory",
        "industrial automation", "industrial strategy",
        "industrial investment", "industrial expansion",
        "capital expenditure", "capex",
        "operating costs", "corporate strategy",
        "market share", "business expansion",
        "business acquisition", "corporate restructuring",
        "supply chain management", "raw materials",
        "commodity prices", "steel production",
        "aluminium production", "automotive industry",
        "automotive manufacturing", "electric vehicle",
        "battery manufacturing", "semiconductor industry",
        "construction industry", "chemical industry",
        "aerospace industry", "heavy industry",
        "textile industry", "pharmaceutical industry"
    ],

    # ==========================================================
    # 5. TECNOLOGÍA E INFORMÁTICA
    # ==========================================================
    "technology": [
        "technology", "technological innovation",
        "software", "hardware", "computer science",
        "operating system", "open source",
        "cloud computing", "edge computing",
        "data center", "data centre",
        "artificial intelligence", "machine learning",
        "deep learning", "generative ai",
        "large language model", "llm",
        "neural network", "computer vision",
        "natural language processing",
        "semiconductor", "microprocessor",
        "gpu", "cpu", "chip manufacturing",
        "quantum computing", "high performance computing",
        "supercomputer", "distributed computing",
        "database", "cybersecurity", "ransomware",
        "malware", "zero-day vulnerability",
        "network infrastructure", "5g", "6g",
        "telecommunications", "internet of things",
        "iot", "blockchain", "robotics",
        "industrial software", "automation technology",
        "software development", "programming language"
    ],

    # ==========================================================
    # 6. ENERGÍA Y RECURSOS NATURALES
    # ==========================================================
    "energy": [
        "energy market", "energy production",
        "energy consumption", "energy transition",
        "electricity generation", "electricity grid",
        "power grid", "renewable energy",
        "solar energy", "solar power",
        "wind energy", "offshore wind",
        "onshore wind", "hydroelectric power",
        "nuclear energy", "nuclear power",
        "nuclear reactor", "fusion energy",
        "fossil fuels", "natural gas",
        "liquefied natural gas", "lng",
        "crude oil", "oil production",
        "oil prices", "petroleum",
        "geothermal energy", "hydrogen energy",
        "green hydrogen", "energy storage",
        "battery storage", "lithium",
        "critical minerals", "rare earth elements",
        "energy efficiency", "carbon capture",
        "carbon emissions", "decarbonization"
    ],

    # ==========================================================
    # 7. INGENIERÍA Y CONSTRUCCIÓN
    # ==========================================================
    "engineering": [
        "engineering", "mechanical engineering",
        "electrical engineering", "civil engineering",
        "structural engineering", "chemical engineering",
        "industrial engineering", "materials engineering",
        "aerospace engineering", "automotive engineering",
        "manufacturing engineering", "process engineering",
        "infrastructure", "infrastructure project",
        "construction", "bridge construction",
        "tunnel construction", "megaproject",
        "urban planning", "architecture",
        "building design", "smart buildings",
        "structural design", "concrete technology",
        "advanced materials", "composite materials",
        "nanomaterials", "metallurgy",
        "3d printing", "additive manufacturing",
        "precision manufacturing", "industrial design",
        "engineering research", "prototype"
    ],

    # ==========================================================
    # 8. TRANSPORTE Y AEROESPACIAL
    # ==========================================================
    "transport_aerospace": [
        "transportation", "railway", "high-speed rail",
        "rail infrastructure", "freight transport",
        "aviation", "aircraft manufacturing",
        "commercial aircraft", "air traffic",
        "airport infrastructure", "electric aircraft",
        "autonomous vehicles", "self-driving car",
        "maritime transport", "shipbuilding",
        "highway infrastructure", "electric mobility",
        "aerospace", "space exploration",
        "satellite technology", "space industry",
        "rocket launch", "spacecraft",
        "reusable rocket", "orbital launch",
        "space station", "space economy"
    ],

    # ==========================================================
    # 9. CIENCIA E INVESTIGACIÓN
    # ==========================================================
    "science": [
        "scientific research", "scientific discovery",
        "research breakthrough", "peer-reviewed study",
        "physics", "quantum physics",
        "chemistry", "biotechnology",
        "biomaterials", "genetics",
        "molecular biology", "nanotechnology",
        "materials science", "applied science",
        "thermodynamics", "electromagnetism",
        "climate science", "geology",
        "oceanography", "astronomy",
        "astrophysics", "planetary science",
        "scientific experiment", "laboratory research",
        "medical technology", "agricultural technology",
        "food technology", "water desalination"
    ],

    # ==========================================================
    # 10. ARQUITECTURA Y DESARROLLO URBANO
    # ==========================================================
    "architecture_urbanism": [
        "architecture", "architectural design",
        "urban development", "urban planning",
        "sustainable architecture", "green building",
        "housing development", "smart city",
        "urban infrastructure", "public transport",
        "building materials", "energy efficient buildings",
        "modular construction", "prefabricated buildings",
        "urban mobility", "city planning",
        "land use", "residential construction",
        "commercial real estate", "real estate market"
    ]
}


def is_relevant(text):
    if not text:
        return False
    low = text.lower()
    for category, keywords in TOPIC_KEYWORDS.items():
        for keyword in keywords:
            kw = keyword.lower()
            if kw in {"ai", "gpu", "cpu", "ipo", "lng", "fdi"}:
                if re.search(r"\b" + re.escape(kw) + r"\b", low):
                    return True
            elif kw in low:
                return True
    return False

def matching_topics(text):
    if not text:
        return []
    low = text.lower()
    found = []
    for category, keywords in TOPIC_KEYWORDS.items():
        for keyword in keywords:
            kw = keyword.lower()
            if kw in {"ai", "gpu", "cpu", "ipo", "lng", "fdi"}:
                if re.search(r"\b" + re.escape(kw) + r"\b", low):
                    found.append(category)
                    break
            elif kw in low:
                found.append(category)
                break
    return found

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
    if not text:
        return ""
    for pat in BOILERPLATE:
        text = re.sub(pat, "", text, flags=re.I)
    return re.sub(r"\s+", " ", text).strip()


fecha = datetime.now().strftime("%Y-%m-%d")
pdf_filename = f"noticias_{fecha}.pdf"
all_entries = []
seen_titles = set()
RSS_URLS = list(dict.fromkeys(RSS_URLS))
for url in RSS_URLS:
    if len(all_entries) >= 30:  # Limitar a 30 noticias en total
        break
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
                    if extracted and 300 <= len(extracted) <= 1500:
                        full_text = extracted
                        print(f"    ✅ Obtenidos {len(full_text)} caracteres")
                    else:
                        print(f"    ⚠️ Extracción insuficiente ({len(extracted or '')} chars), probando RSS")
                except Exception as e:
                    print(f"    ❌ Extracción fallida: {e}")

            if not full_text:
                clean = re.sub(r'<[^>]+>', '', rss_summary).strip()
                if clean and len(clean) >= 300 and len(clean) <= 1500:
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

            topics = matching_topics(title + " " + full_text)
            all_entries.append({
                "title": title,
                "body": full_text,
                "topics": topics,
                "link": link
            })
            valid_count += 1
            time.sleep(random.uniform(0.5, 1.0))  # Intervalo aleatorio, reduce el riesgo de bloqueo
    except Exception as e:
        print(f"  ❌ Error al procesar la fuente: {e}")

print(f"\nTotal de noticias a escribir en el PDF: {len(all_entries)}")

if not all_entries:
    print("No se obtuvo ninguna noticia. Verifica la red o la URL del RSS.")
    exit()

# Generación del PDF (igual que antes)
doc = SimpleDocTemplate(pdf_filename, pagesize=A4,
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

# --- send it by email ---
try:
    from send_email import send_latest_pdf
    send_latest_pdf()
except Exception as e:
    print(f"⚠️ No se pudo enviar el correo: {e}")