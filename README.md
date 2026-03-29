# 🧠 COGNIDATA — LLM Powered Data Analyst

> Enterprise-grade multi-agent AI analytics platform built with Streamlit, OpenAI GPT-4, and scikit-learn.
> Natural language queries · 150+ chart types · AutoML · Real-time visualization · Full auth system · Self-healing engine

---

## 🚀 Quick Start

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

**Default admin:** `admin@example.com` / `admin123`

---

## 📋 Complete Feature List

### 🔐 Authentication & Security

| Feature | Details |
|---|---|
| Email/Password login | PBKDF2-SHA256 hashed passwords with `hmac.compare_digest` |
| Google OAuth | Full OAuth2 PKCE flow via custom `httpx` token exchange |
| GitHub OAuth | Full OAuth2 flow with email fallback from `/user/emails` |
| Two-Factor Auth (2FA) | TOTP via `pyotp` — QR code setup + 6-digit verification |
| Session persistence | Browser cookie via `extra-streamlit-components` — survives refresh |
| Session TTL | 7-day cookie, 5-minute in-memory validation cache |
| User registration | Email + password with duplicate detection |
| Admin role | Separate admin controls, admin-only pages |
| JWT-style sessions | HMAC-SHA256 signed tokens stored in SQLite |
| Logout | Revokes DB session + clears browser cookie |
| Failed login alerts | SMTP email notification to admin on failed attempts |
| New user alerts | Email notification when new user registers |
| Login notifications | Email alert on every login (configurable) |

---

### 🤖 AI Agents (6 Agents)

| Agent | File | Capability |
|---|---|---|
| Controller Agent | `ai_agent/controller_agent.py` | Routes questions to correct agent (data/insight/anomaly/ml/visualization) |
| Data Agent | `ai_agent/data_agent.py` | Generates + executes Pandas code from natural language |
| Pandas Agent | `ai_agent/pandas_agent.py` | GPT-4 powered code generation with fallback models |
| Visualization Agent | `ai_agent/visualization_agent.py` | Auto-selects chart type and creates Plotly figures |
| Insight Agent | `ai_agent/insight_agent.py` | LLM-generated business insights from data |
| ML Agent | `ai_agent/ml_agent.py` | Anomaly detection, forecasting |
| Debug Agent | `ai_agent/debug_agent.py` | Syntax scanning, missing package detection, auto-install |
| Self-Healer | `ai_agent/self_healer.py` | Rule-based code fixer with confidence scoring + safe patching |

---

### 📊 Dashboard (5 Tabs)

| Tab | Features |
|---|---|
| 🏠 Power BI View | KPI cards, world map, top rankings bar chart, trend area chart, category donut |
| 📈 Overview | Auto-generated charts (histogram, scatter, correlation, pie), 5 KPI metrics |
| 🔍 Filter & Explore | Column filter (range/equals/contains), apply/reset, data preview, stats table |
| 📊 Chart Builder | 9 chart types, color-by, trendline, title editor, generate on demand |
| 🧩 Custom Dashboard | Drag-and-drop widget builder, save/load layouts |
| 🩺 Data Doctor | Health score (0-100), missing values, duplicates, type issues, outliers, auto-fix |

---

### 📤 Upload Dataset

- CSV, Excel (.xlsx/.xls), JSON support
- Auto-detects column types (numeric, categorical, datetime, text)
- Dataset persists across browser refresh (pickle to temp file per user)
- Preview: table view, statistics, column info
- One-click data cleaning (dedup + fill missing)
- Memory usage display

---

### 💬 AI Chat

- `st.chat_input` — natural language interface
- Auto-routes to correct agent (data/insight/anomaly/ml/visualization)
- Shows generated Pandas code in expander
- Renders results as dataframe + auto-chart
- Example questions panel
- Cached responses (10 min TTL) — same question = instant reply

---

### 🧠 AI Analyst (LLM-Driven AutoML)

| Tab | Features |
|---|---|
| 🧹 Smart Data Cleaning | LLM recommends null strategy per column, encoding decisions, duplicate removal |
| 🎯 Classification | LLM selects model, trains, shows accuracy/F1/AUC, confusion matrix, ROC curve, feature importance |
| 📈 Regression | LLM selects model, R²/RMSE/MAE, predicted vs actual, residual plot, Q-Q plot |
| 🔵 Clustering | LLM recommends k via Elbow+Silhouette, 2D scatter, 3D view, cluster distribution pie |

**Models available:** LogisticRegression, RandomForest, GradientBoosting, SVM, GaussianNB, AdaBoost, LinearRegression, Ridge, Lasso, SVR, KMeans, DBSCAN, GaussianMixture, AgglomerativeClustering

---

### 🔬 Advanced Analytics (5 Tabs)

| Tab | Features |
|---|---|
| 📊 Multi-Chart Dashboard | Histogram, scatter with OLS trendline, box plot, top-10 bar chart |
| 🔍 Deep Dive Analysis | Numeric stats (mean/median/std/percentiles), categorical value counts, violin plot |
| 📈 Trend Analysis | Date parsing, line chart, configurable moving average, overall change % |
| 🎯 Comparison View | Groupby aggregation (mean/sum/count), dual bar charts, comparison table |
| 💡 Auto Insights | Missing data detection, variability analysis, correlation detection, category entropy |

---

### 📡 Live Visualization (11 Modes)

| Mode | Features |
|---|---|
| 🌐 Traffic Monitor | Real-time event timeline, world map, throughput streams, severity breakdown, HTTP status, event log |
| 📡 Live Stream | Line/Area/Bar/Candlestick with Bollinger Bands, anomaly z-score alerts, `@st.fragment` (no blink) |
| 🤖 Auto Dashboard | 2/3-col/mosaic layouts, theme selector, auto-refresh toggle |
| 🧠 AI Insights | Pattern detection (trend, outliers, skewness, correlation), linear forecast with 95% CI |
| 🚨 Anomaly Viz | Z-Score/IQR/Rolling Std/Isolation Forest, anomaly scatter + score bar |
| ⏪ Data Replay | Cinematic frame-by-frame animation, configurable speed/window |
| 💡 Chart Recommender | AI scores 8 chart types by data fit, renders top recommendation |
| 🌐 3D Analytics | 3D Scatter/Surface/Line/Mesh/Parallel Coordinates |
| 📖 Story Mode | 6-step guided narrative (overview → trend → distribution → correlation → top → summary) |
| 🌍 Geo Dashboard | Scatter Mapbox, US choropleth, lat/lon auto-detection |
| 📐 Statistical | Box/Violin/QQ/Pair/Density Heatmap/ECDF/Ridge/Sunburst/Waterfall/Radar |

---

### 🔮 AutoML Studio (4 Tabs)

| Tab | Models | Metrics |
|---|---|---|
| 🎯 Classification | Logistic Regression, Random Forest, Gradient Boosting, SVM, Naive Bayes, KNN | Accuracy, F1, AUC, Confusion Matrix, ROC Curve |
| 📈 Regression | Linear, Ridge, Lasso, Random Forest, Gradient Boosting, SVR | R², RMSE, MAE, Residual Plot |
| 🔵 Clustering | K-Means, DBSCAN, Agglomerative, Gaussian Mixture | Silhouette, Davies-Bouldin, Calinski-Harabasz |
| 🔍 Anomaly Detection | Isolation Forest | Anomaly rate, score distribution, anomalous records table |

All sklearn imports are **lazy-loaded** — only imported when a Train button is clicked.

---

### 📈 Reports (5 Tabs)

| Tab | Features |
|---|---|
| 📋 Overview | KPI row, column type pie, missing values bar, numeric summary, categorical summary |
| 🎨 Visual Report | Custom title, theme, palette, 5-chart layout (distribution, scatter, category, heatmap, trend) |
| 📥 Export Center | CSV, Excel (multi-sheet), JSON download; chart PNG export (kaleido) |
| 🔬 Data Profiling | Per-column profile: completeness bar, stats, mini chart (up to 20 cols) |
| 🕐 Scheduled Reports | Save report schedules (name, frequency, type, delivery) |

---

### 🛡️ Admin Panel

- User management (list, activate/deactivate, role change)
- Admin notification feed (login events, new users, failed logins)
- Activity log with user/action/timestamp
- Broadcast message to all users
- System stats (total users, active sessions, events today)
- Mark notifications as read

---

### 🛠️ Debug Agent (6 Tabs)

| Tab | Features |
|---|---|
| 🔍 Scan | Syntax scan all 84 .py files, missing package detection, auto-install |
| 🩹 Heal Project | Rule-based fixes (pandas inplace, bare except, == None), confidence scoring, diff viewer, safe auto-patch |
| 👁️ Live Watcher | watchdog file watcher, real-time heal events, auto-patch on save toggle |
| 📋 Paste & Fix | Paste any snippet → instant fix + diff + fixed code |
| 📦 Packages | Missing package scanner, one-click install for watchdog/black/flake8 |
| ⚡ Performance | Performance Agent controls, live metrics, config editor, event log |

---

### ⚡ Performance Agent (Background Daemon)

Runs automatically as a daemon thread from app startup:

| Check | Interval | Action |
|---|---|---|
| Memory monitor | 30s | Warn at 400 MB, force GC at 600 MB |
| Temp file cleaner | 30s | Delete `ai_analyst_df_*.pkl` older than 24h |
| Cache cleaner | 2h | Clear all `@st.cache_data` entries |
| DB vacuum | 6h | `PRAGMA optimize` + `VACUUM` SQLite |
| Session state monitor | 30s | Warn on keys > 5 MB |

Accessible via **Debug Agent → ⚡ Performance** (admin only).

---

### ⚙️ Settings Page

- OpenAI API key management
- Display mode (Light/Dark)
- Chart template preference
- Color palette selector
- Notification preferences
- Account settings

---

### 👤 Profile Page

- View/edit name, email
- Change password
- Enable/disable 2FA (QR code setup)
- View recent activity
- API key management

---

### 🏗️ Architecture

```
COGNIDATA
├── app.py                    # Main entry — auth gate, sidebar, routing
├── _pages/                   # Page modules (lazy-loaded)
│   ├── advanced_analytics.py
│   ├── ai_analyst.py
│   ├── automl.py
│   ├── debug_agent.py
│   ├── live_visualization.py
│   ├── reports.py
│   └── settings.py
├── ai_agent/                 # 6 AI agents + self-healer
│   ├── controller_agent.py
│   ├── data_agent.py
│   ├── pandas_agent.py
│   ├── visualization_agent.py
│   ├── insight_agent.py
│   ├── ml_agent.py
│   ├── debug_agent.py
│   ├── self_healer.py
│   ├── smart_automl.py
│   ├── smart_cleaner.py
│   ├── data_doctor.py
│   ├── llm_engine.py
│   ├── model_resolver.py
│   └── prompt_templates.py
├── app_platform/             # Auth, users, sessions, notifications
│   ├── auth/                 # login, register, oauth, jwt, totp, password
│   ├── user/                 # session_manager, user_service
│   ├── notifications/        # admin_notifier, notification_service
│   ├── security/             # api_keys
│   ├── tracking/             # activity_logger
│   ├── feedback/             # feedback_service
│   └── seed.py               # DB seeder (admin account)
├── services/                 # Cached service layer
│   ├── data_service.py       # DataService — cached load/clean/info
│   ├── ai_service.py         # AIService — cached LLM/ML calls
│   ├── stream_service.py     # StreamService — background live data
│   └── performance_agent.py  # PerformanceAgent — background monitor
├── dashboards/               # Chart factory + dashboard builder
├── data_pipeline/            # Loader + cleaner
├── database/                 # SQLite connection + migrations + indexes
├── ui/                       # Login, admin, profile pages
├── assets/                   # styles.css (v4 SaaS theme)
└── config/                   # settings.py
```

---

### 🗄️ Database

- **SQLite** with WAL mode, 16 MB page cache, 256 MB mmap, temp tables in RAM
- **9 tables:** users, sessions, user_activity, workspaces, workspace_users, api_keys, notifications, feedback, admin_notifications
- **14 indexes** for fast queries (composite indexes on user+date, user+read, email, oauth)
- Auto-migration on startup (adds columns to existing DBs)

---

### 🎨 UI / Design System

- **Theme:** Deep space dark (SaaS / Power BI style)
- **Fonts:** Inter (UI), Space Grotesk (headings), JetBrains Mono (code)
- **CSS:** 24 KB master stylesheet (`assets/styles.css` v4)
- **Sidebar:** Pure `st.button` nav (no external library), brand logo, user card
- **Animations:** Animated background orbs, scanline effect, dot grid, marquee banner
- **Login page:** Cinematic animated background, glassmorphism card (`blur(40px) saturate(180%)`)
- **Metrics:** Premium card style with top accent bar, hover lift
- **Live viz:** `@st.fragment(run_every=N)` — no full-page blink on refresh

---

### 📦 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit 1.55 |
| AI/LLM | OpenAI GPT-4 / GPT-3.5-turbo |
| ML | scikit-learn, scipy |
| Data | Pandas, NumPy |
| Charts | Plotly Express + Graph Objects, pydeck |
| Database | SQLite (WAL mode) |
| Auth | PBKDF2, HMAC-SHA256, TOTP (pyotp) |
| OAuth | httpx (custom token exchange) |
| Email | smtplib + Gmail SMTP |
| Background | threading (daemon threads) |
| Cache | `@st.cache_data` (TTL-based) |
| Session | extra-streamlit-components (cookies) |
| Self-healing | watchdog, black, flake8 |
| Monitoring | psutil |

---

### 🔧 Environment Variables

```env
OPENAI_API_KEY=sk-...              # Required for AI features
GOOGLE_CLIENT_ID=...               # Optional — Google OAuth
GOOGLE_CLIENT_SECRET=...
GITHUB_CLIENT_ID=...               # Optional — GitHub OAuth
GITHUB_CLIENT_SECRET=...
ADMIN_EMAIL=admin@example.com      # Seeded on first run
ADMIN_PASSWORD=admin123
SMTP_HOST=smtp.gmail.com           # Email alerts
SMTP_PORT=587
SMTP_USER=your@gmail.com
SMTP_PASSWORD=your_app_password    # Gmail App Password (not regular password)
ALERT_EMAIL_ENABLED=true
JWT_SECRET_KEY=...                 # Session signing key
```

---

### 🚀 Deployment

**Local (Windows):**
```bash
.venv\Scripts\streamlit run app.py
```

**Streamlit Cloud:**
```bash
git push origin main
# → share.streamlit.io → connect repo → add secrets → deploy
```

**Docker:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

---

### 🔗 Repository

**GitHub:** https://github.com/shivakumar0001/LLM-POWERED-DATA-ANALYST-.git

---

### 📊 Stats

- **84 Python files** — 0 syntax errors
- **6 AI agents** — controller, data, visualization, insight, ML, debug
- **11 visualization modes** — including live traffic monitor
- **40+ chart types** — across all pages
- **20+ ML models** — classification, regression, clustering, anomaly
- **25+ metrics** — accuracy, F1, AUC, R², RMSE, Silhouette, and more
- **14 DB indexes** — optimized query plans
- **Background daemon** — performance agent running 24/7
