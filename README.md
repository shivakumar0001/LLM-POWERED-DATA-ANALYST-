# COGNIDATA — LLM Powered Data Analyst

Enterprise multi-agent AI analytics platform — natural language queries, 150+ chart types, AutoML, real-time visualization, and full auth system.

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env — add your OPENAI_API_KEY

# 3. Run
.venv\Scripts\streamlit run app.py
```

App opens at **http://localhost:8501**

**Default admin login:** `admin@example.com` / `admin123`

---

## Features

| Module | What it does |
|---|---|
| 📊 Dashboard | Auto KPI cards, chart builder, filter & explore, Data Doctor |
| 📤 Upload | CSV / Excel / JSON — persists across refresh |
| 💬 AI Chat | Natural language → Pandas code → chart, auto-routed to 6 agents |
| 🧠 AI Analyst | LLM-driven cleaning, classification, regression, clustering |
| 🔬 Advanced Analytics | Distribution, trend, correlation, comparison, auto-insights |
| 📡 Live Visualization | 10 modes — streaming, 3D, geo, story, anomaly, forecast |
| 🔮 AutoML | Classification, regression, clustering, anomaly detection |
| 📈 Reports | Overview, visual builder, export (CSV/Excel/JSON), profiling |
| 🛡️ Admin Panel | User management, notifications, activity log |
| 🛠️ Debug Agent | Syntax scan, missing package install, self-healer |

---

## Architecture

```
User → Controller Agent → routes to:
  ├── Data Agent        (Pandas code generation + execution)
  ├── Visualization Agent (auto chart selection)
  ├── Insight Agent     (LLM business insights)
  ├── ML Agent          (anomaly detection, forecasting)
  └── Debug Agent       (self-healing, syntax repair)
```

**Stack:** Streamlit · Pandas · Plotly · OpenAI GPT-4 · SQLite · scikit-learn

---

## Project Structure

```
├── app.py                    # Main entry point
├── _pages/                   # Page modules (automl, reports, live_viz…)
├── ai_agent/                 # 6 AI agents + self-healer
├── app_platform/             # Auth, users, sessions, notifications
├── services/                 # DataService, AIService, StreamService (cached)
├── dashboards/               # ChartFactory, DashboardBuilder
├── data_pipeline/            # Loader, cleaner
├── database/                 # SQLite connection + migrations
├── ui/                       # Login, admin, profile pages
├── assets/                   # styles.css
├── config/                   # settings.py
└── sample_data/              # sales_data.csv
```

---

## Environment Variables

Copy `.env.example` → `.env` and fill in:

```env
OPENAI_API_KEY=sk-...           # Required for AI features
GOOGLE_CLIENT_ID=...            # Optional — Google OAuth
GOOGLE_CLIENT_SECRET=...
GITHUB_CLIENT_ID=...            # Optional — GitHub OAuth
GITHUB_CLIENT_SECRET=...
ADMIN_EMAIL=admin@example.com   # Seeded on first run
ADMIN_PASSWORD=admin123
SMTP_HOST=smtp.gmail.com        # Optional — email alerts
SMTP_USER=...
SMTP_PASSWORD=...
```

---

## OAuth Setup

**GitHub** — [github.com/settings/developers](https://github.com/settings/developers)
- Authorization callback URL: `http://localhost:8501`

**Google** — [console.cloud.google.com/apis/credentials](https://console.cloud.google.com/apis/credentials)
- Authorized redirect URI: `http://localhost:8501`

---

## Deployment

### Streamlit Cloud
```bash
git push origin main
# → share.streamlit.io → connect repo → add secrets → deploy
```

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Local (Windows PowerShell)
```powershell
# Always use .\ prefix for local scripts
.\.venv\Scripts\Activate.ps1
streamlit run app.py

# If port 8501 is busy
streamlit run app.py --server.port 8502
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Module not found` | `pip install -r requirements.txt` |
| `Port already in use` | `streamlit run app.py --server.port 8502` |
| `OpenAI API error` | Check `OPENAI_API_KEY` in `.env` |
| `start.bat not recognized` | Use `.\start.bat` in PowerShell |
| Redirected to login on refresh | Cookie-based session — should persist; clear browser cookies and retry |
| Dataset gone after refresh | Auto-restored from temp file per user ID |
| Google OAuth error | Verify redirect URI is `http://localhost:8501` in Google Console |
| GitHub OAuth error | Code is single-use — don't refresh mid-flow |

---

## Running Tests / Health Check

```bash
# Full syntax + functional audit (82 files)
.venv\Scripts\python -c "
import ast, os
exclude = {'.venv','__pycache__','.git','.kiro'}
errs = []
for d,ds,fs in os.walk('.'):
    ds[:] = [x for x in ds if x not in exclude]
    for f in fs:
        if f.endswith('.py'):
            try: ast.parse(open(os.path.join(d,f),encoding='utf-8').read())
            except SyntaxError as e: errs.append(f'{os.path.join(d,f)}: {e}')
print(f'Errors: {len(errs)}')
"
```

---

## Repository

**GitHub:** https://github.com/shivakumar0001/LLM-POWERED-DATA-ANALYST-.git
