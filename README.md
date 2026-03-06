# 📈 FinGuard – IPO Monitoring & Analysis Platform

FinGuard is a two‑tier IPO monitoring and analysis platform. It consists of:

* **Backend** – a FastAPI service that scrapes SEBI/Chittorgarh IPO data, merges records, stores them in an SQLite database and exposes a REST API. It also includes a scheduler for periodic updates and a simple notification system.
* **Frontend** – a React/Vite single‑page application providing an interactive dashboard, file upload UI, AI‑powered chat assistant and multiple report pages.

## Key UI Features 🖥️

The web interface (located in `FinGuard/finguard`) implements several user‑facing components:

1. **Document upload** – drag‑and‑drop or browse to upload prospectus files (PDF/Word).
2. **Processing feedback** – animation and status indicators while the system analyzes the document.
3. **AI chat panel** – conversational assistant pre‑loaded with IPO summaries, risk descriptions and comparison data. Quick‑action buttons let users trigger common queries.
4. **Navigation structure** – header/sidebar for:
   * Dashboard (overview of tracked IPOs)
   * IPO Analysis (detailed company data)
   * Audit Reports (scraping/audit history)
   * Settings and Support pages
   * Login/Signup modals and tooltips
   * Charts, tables and other visualizations (e.g. `GMPChart`, `IPOTable`)

The UI is built with React, TypeScript, Tailwind CSS and `lucide-react` icons. Routing uses `react-router-dom`.

## Backend Overview ⚙️

The Python backend lives in `FinGuard/backend` and provides:

* Scraper services (`sebi_scraper`, `chittorgarh_scraper`) with error logging.
* Data merger to reconcile information from different sources.
* FastAPI application with CORS enabled for the frontend origin.
* Database initialization and models (SQLAlchemy/aiosqlite).
* A scheduler for periodic scraping and notification service.
* Utility scripts (`run.py`, `migrate_db.py`, etc.) and a handful of informal tests under the same directory.

## 🧠 AI Integration
- Connected to **LLMs via LangChain + LangGraph**.
- Uses **RAG (Retrieval‑Augmented Generation)** to analyze IPO prospectus files:
  - Extracts precise data from uploaded documents.
  - Combines with company history and GMP trends.
  - Provides contextual answers on whether a company looks strong or risky.
- Scrapers also monitor **Grey Market Premium (GMP)** data to feed into the model.



### Running the Backend

```sh
# create a virtualenv, then
cd FinGuard/backend
python -m pip install -r requirements.txt
# start the app
uvicorn app.main:app --reload
```

* The API root is `http://localhost:8000/` and the chat endpoint is `/api/chat`.
* There are helper endpoints such as `/scrape-sebi` for manual scraping.
* Unit/integration test routines are contained in `backend/test_scraping.py`; run them with `python backend/test_scraping.py` or integrate into `pytest`.

## Frontend Development 🎨

```sh
cd FinGuard/finguard
npm install      # or yarn / pnpm
npm run dev       # start the development server (Vite)
npm run build     # compile TypeScript and bundle for production
```

Open `http://localhost:5173` in your browser to use the app, which will communicate with the backend on port 8000.


---
