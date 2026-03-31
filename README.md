# B-Watch — UCLA Class Assistant
<a href="https://github.com/Skylier07/b-watch"> <img alt="GitHub last commit (branch)" src="https://img.shields.io/github/last-commit/Skylier07/b-watch/main"> </a>

**B-Watch** is an AI-powered class enrollment and planning tool for UCLA. Describe the kind of GE or course you want and your priorities (easiness, workload, clarity, etc.), and get personalized class recommendations with reasoning.
**Built for Hack On The Hill 12 Hours Hackathon**

## Features

- **Natural-language search** — Tell the AI what type of GE you need, your major, and what matters to you (e.g. “easy workload”, “clear lectures”, “helpful professor”).
- **Criteria-based matching** — Weights for **easiness**, **clarity**, **workload**, and **helpfulness** (1–10) are inferred from your message and used to rank classes.
- **GE requirement detection** — Identifies which GE category you’re targeting (e.g. Literary & Cultural Analysis, Life Sciences, Historical Analysis, Social Analysis, etc.).
- **Top 10 recommendations** — Gemini selects 10 classes from the filtered catalog and explains why they fit you.
- **Bruinwalk integration** — Uses [Bruinwalk](https://www.bruinwalk.com) for professor/course ratings and availability where applicable.
- **MongoDB-backed catalog** — Class data and (optionally) user data stored in MongoDB.

## Tech stack

- **Backend:** Flask (Python)
- **AI:** Google Gemini (`google-genai`) for enrollment Q&A, class selection, and reasoning
- **Data:** MongoDB (PyMongo) for class catalog and user info
- **Scraping:** `requests` + BeautifulSoup for Bruinwalk
- **Frontend:** Jinja2 templates, minimal CSS/JS

## Prerequisites

- Python 3.10+
- MongoDB (local or Atlas)
- [Google AI Studio](https://aistudio.google.com/) API key (Gemini)

## Installation

1. **Clone the repo**

   ```bash
   git clone https://github.com/your-org/enrollment-tool.git
   cd enrollment-tool
   ```

2. **Create a virtual environment and install dependencies**

   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install flask pymongo google-genai requests beautifulsoup4
   ```

3. **Configuration**

   `config.py` is not committed (see `.gitignore`). Create it in the project root with:

   ```python
   # config.py (do not commit real keys)
   MONGO_URI = "mongodb+srv://user:password@host/?appName=..."
   GEMINI_API_KEY = "your-gemini-api-key"

   # Optional (e.g. for Google OAuth or Discord bot)
   # GOOGLE_CLIENT_ID = "..."
   # GOOGLE_CLIENT_SECRET = "..."
   # BOT_TOKEN = "..."
   ```

   - **MONGO_URI** — Connection string for your MongoDB. The app uses databases `class_planner` and collections `user`, `class`.
   - **GEMINI_API_KEY** — From [Google AI Studio](https://aistudio.google.com/apikey).

## Running the app

```bash
python app.py
```

The Flask app runs at **http://127.0.0.1:5005** (debug mode). Open the root URL, enter your preferences in the search box (e.g. “I need a Life Science GE, preferably easy and low workload”), and submit to see recommended classes and reasoning.

## Project structure

| Path | Description |
|------|-------------|
| `app.py` | Flask routes: index, `/result` (search → Gemini → recommendations) |
| `gemini.py` | Gemini client and enrollment chat (criteria + GE type extraction) |
| `rec.py` | Recommendation logic: `gemini_decision`, `gemini_reasoning` (top 10 + explanation) |
| `utility.py` | Reply parsing, criteria weights, Bruinwalk filtering, `get_detailed_class_objects` |
| `blearn.py` | Bruinwalk scraping (`get_bruinwalk`) for professor/course ratings |
| `db.py` | MongoDB helpers: `save_class`, `get_class`, user save/fetch |
| `reqs.py` | GE requirement mappings (e.g. which courses satisfy which GE) |
| `config.py` | Local config (URI, API keys) — **you create this, not in repo** |
| `template/` | `index.html`, `results.html`, `topnav.html` |
| `static/` | `styles.css`, `results.js`, etc. |

## Flow (high level)

1. **User input** — Free-text query (e.g. “Easy GE, low workload, good for pre-med”).
2. **Gemini** — Infers GE requirement, interest, and criteria weights (easiness, clarity, workload, helpfulness).
3. **Filtering** — Candidate classes for that GE are filtered by criteria and (where used) Bruinwalk data.
4. **Top classes** — List is sent to Gemini; it returns exactly 10 course codes.
5. **Reasoning** — Gemini explains in ~2 sentences why these fit the student.
6. **Display** — Results page shows the 10 classes and reasoning (with details from MongoDB when available).

## Optional components

- **Google OAuth** — Code is present but commented out in `app.py`; uncomment and set `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` in `config.py` to enable login.
- **Discord bot** — `bot.py` exists for Discord integration; requires `BOT_TOKEN` and `discord.py`.

## License

MIT License — see [LICENSE](LICENSE).
