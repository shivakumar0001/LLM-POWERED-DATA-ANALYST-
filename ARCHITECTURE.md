# AI Data Analyst Platform - Architecture

## 🧠 Multi-Agent AI System

This platform uses a collaborative multi-agent architecture where 5 specialized AI agents work together to provide comprehensive data analytics.

## System Flow

```
User Question
     │
     ▼
Controller Agent (Routes request)
     │
     ├─────────────────────────────────┐
     ▼                                 ▼
Data Agent                    Visualization Agent
(Generates Pandas code)       (Creates charts)
     │                                 │
     ▼                                 ▼
Code Executor                    Chart Renderer
     │                                 │
     └─────────────┬───────────────────┘
                   ▼
            Insight Agent
         (Generates insights)
                   │
                   ▼
            ML Agent (Optional)
         (Predictions/Anomalies)
                   │
                   ▼
            Final Response
```

## Agent Responsibilities

### 1. Controller Agent
**File:** `ai_agent/controller_agent.py`

**Purpose:** Intelligent request routing

**Capabilities:**
- Analyzes user questions
- Determines task type (data, visualization, ML, insight)
- Routes to appropriate specialized agent
- Manages workflow orchestration

**Example:**
```python
question = "What are total sales by country?"
task = decide_task(question)  # Returns: "data"
```

### 2. Data Agent
**File:** `ai_agent/data_agent.py`

**Purpose:** Data analysis and transformation

**Capabilities:**
- Generates Pandas code using GPT-4
- Executes code safely
- Handles grouping, filtering, aggregations
- Returns structured results

**Workflow:**
```
User Question → Generate Code → Validate → Execute → Return Result
```

### 3. Visualization Agent
**File:** `ai_agent/visualization_agent.py`

**Purpose:** Automatic chart generation

**Capabilities:**
- Auto-detects best chart type
- Creates Plotly visualizations
- Supports: bar, line, scatter, pie charts
- Tableau-style aesthetics

**Chart Selection Logic:**
- 2 columns → Bar chart
- Time series → Line chart
- 3+ numeric → Scatter plot
- Categories + values → Pie chart

### 4. ML Agent
**File:** `ai_agent/ml_agent.py`

**Purpose:** Machine learning operations

**Capabilities:**
- Forecasting (Random Forest)
- Anomaly detection (Isolation Forest)
- Predictive analytics
- AutoML pipeline

**Use Cases:**
- Sales forecasting
- Churn prediction
- Fraud detection
- Trend analysis

### 5. Insight Agent
**File:** `ai_agent/insight_agent.py`

**Purpose:** Business intelligence

**Capabilities:**
- Generates narrative insights
- Statistical analysis
- Trend identification
- Actionable recommendations

**Output Example:**
```
- Sales in USA contribute 45% of total revenue
- India shows fastest growth at 18% month-over-month
- Electronics category dominates with 72% of sales
```

## Data Pipeline

### Loading
**File:** `data_pipeline/loader.py`

Supports:
- CSV files
- Excel (xlsx, xls)
- JSON files

### Cleaning
**File:** `data_pipeline/cleaner.py`

Operations:
- Remove duplicates
- Fill missing values
- Type detection
- Feature engineering

## Dashboard System

### Chart Factory
**File:** `dashboards/chart_factory.py`

Creates:
- Bar charts
- Line charts
- Scatter plots
- Pie charts
- KPI cards

### Dashboard Builder
**File:** `dashboards/dashboard_builder.py`

Features:
- Multi-widget layouts
- Grid system
- Save/load layouts
- JSON configuration

## Security

### Code Execution Safety
**File:** `ai_agent/code_executor.py`

Protections:
- Sandboxed execution
- Restricted imports
- No file system access
- Validation checks

Blocked keywords:
- `import` (except pandas/numpy)
- `open`
- `exec`
- `eval`
- `__` (dunder methods)

## Technology Stack

### Core
- **Streamlit**: Web interface
- **Pandas**: Data manipulation
- **Plotly**: Visualizations
- **OpenAI GPT-4**: Code generation

### ML
- **scikit-learn**: Machine learning
- **XGBoost**: Advanced ML
- **Isolation Forest**: Anomaly detection

### Data
- **SQLAlchemy**: Database ORM
- **Dask**: Large dataset processing

## Deployment

### Local Development
```bash
streamlit run app.py
```

### Production (Streamlit Cloud)
1. Push to GitHub
2. Connect repository
3. Deploy from dashboard

### Docker (Optional)
```dockerfile
FROM python:3.9
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD streamlit run app.py
```

## Performance Optimization

### Caching
- Use `@st.cache_data` for data loading
- Cache AI responses
- Memoize expensive computations

### Scalability
- Dask for large datasets
- Async processing
- Database indexing

## Future Enhancements

1. **Real-time Analytics**
   - Kafka integration
   - Streaming data support

2. **Advanced ML**
   - Deep learning models
   - Time series forecasting
   - NLP for text data

3. **Collaboration**
   - Multi-user support
   - Shared dashboards
   - Comments and annotations

4. **Export**
   - PDF reports
   - PowerPoint presentations
   - Scheduled reports
