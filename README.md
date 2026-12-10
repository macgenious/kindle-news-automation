# 📰 Automated News PDF generator

A Python pipeline that **collects articles from ~60 RSS feeds**, filters them by topic (economics, finance, technology, engineering, energy, etc.), extracts the full article body, and generates a **clean, print-ready PDF** that is **automatically emailed** to you every day.

---
## 💡 Motivation

I love to read in kindle, but its usefullness is ruined by the bad quality of its OS and components so using the browser to find the original to read is not an option (the refresh rate and js errors). So I built this python script to send me every morning the most recent news in pdf.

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

**Option 1 — download the packaged release (recommended):**

1. Go to the [https://github.com/macgenious/kindle-news-automation/tags](https://github.com/macgenious/kindle-news-automation/archive/refs/tags/v1.0.0.zip) and download `kindle-news-automation-1.0.0.zip`.
2. Unzip it anywhere.
3. Copy `.env.example` to `.env` and fill in your credentials (see below).
4. Run `./run.sh` (macOS/Linux) or `run.bat` (Windows). The script creates a virtualenv, installs dependencies, and runs the pipeline.

**Option 2 — from source:**

```bash
git clone https://github.com/<you>/<repo>.git
cd <repo>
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

**⏰ Run it on a schedule (GitHub Actions)**

The repo includes a GitHub Actions workflow that runs the pipeline daily and emails the digest. To use it on your own fork:

1. Add MAIL_USERNAME, MAIL_APP_PASSWORD, and MAIL_TO as repository secrets (Settings → Secrets and variables → Actions).

2. Enable Actions for the repo if it's disabled.

3. The cron schedule is defined in .github/workflows/ — adjust the time to your timezone if needed.

You can also trigger it manually from the Actions tab ("Run workflow").

---

## 🛠️ Customization

Edit `RSS_URLS`, the `>= 30` cap, or the `300 <= len(...) <= 1500` constraints in `script.py`. As well as the
keywords filters or the boilerplate dictionary.

---

## ⚠️ Troubleshooting

| Symptom | Fix |
|---|---|
| `KeyError: 'MAIL_USERNAME'` | `.env` missing or not loaded. |
| `SMTPAuthenticationError` | Use a Gmail App Password, not your normal password. |
| `No se ha encontrado ningún PDF.` | Run `script.py` first. |