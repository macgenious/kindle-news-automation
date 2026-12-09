# 📰 Automated News Digest

A Python pipeline that **collects articles from ~60 RSS feeds**, filters them by topic (economics, finance, technology, engineering, energy, etc.), extracts the full article body, and generates a **clean, print-ready PDF** that is **automatically emailed** to you every day.

---

## ✨ Features

- **Multi-source aggregation** — Pulls from a curated list of Asian, global, financial, tech and scientific RSS feeds.
- **Smart topic filtering** — Only keeps articles matching ~10 thematic categories via an extensive keyword dictionary.
- **Full-text extraction** — Uses `trafilatura` to scrape the full article body; falls back to the RSS summary.
- **Boilerplate cleanup** — Strips ads, "X-MIN READ", copyright lines, photo credits, etc.
- **De-duplication** — Avoids repeating the same headline across sources.
- **Polished PDF output** — Generated with `reportlab`, with each article kept on a single page.
- **Email delivery** — Sends the generated PDF via Gmail SMTP (SSL).
- **Polite scraping** — Randomized delays + realistic browser headers.

---

## 📁 Project structure

```
.
├── script.py            # Main pipeline
├── send_email.py        # Sends the most recent PDF via Gmail SMTP
├── requirements.txt     # Python dependencies
├── README.md
└── .env                 # Email credentials — NOT committed
```

---

## ⚙️ Requirements

- Python 3.9+
- A Gmail account with an App Password.

---

## 🚀 Installation

```bash
python -m venv news_env
source news_env/bin/activate
pip install -r requirements.txt
```

---

## 🔐 Configuration

Create a `.env` file:

```dotenv
MAIL_USERNAME=your.email@gmail.com
MAIL_APP_PASSWORD=your_16_char_app_password
MAIL_TO=recipient@example.com
```

---

## ▶️ Usage

```bash
python script.py
```

---

## 🛠️ Customization

Edit `RSS_URLS`, the `>= 30` cap, or the `300 <= len(...) <= 1500` constraints in `script.py`.

---

## ⚠️ Troubleshooting

| Symptom | Fix |
|---|---|
| `KeyError: 'MAIL_USERNAME'` | `.env` missing or not loaded. |
| `SMTPAuthenticationError` | Use a Gmail App Password, not your normal password. |
| `No se ha encontrado ningún PDF.` | Run `script.py` first. |