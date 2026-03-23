# AI Data Analyst Platform

Multi-agent AI analytics platform inspired by Tableau, Power BI, and Looker Studio.

## Features
- Natural language data analysis
- Automatic visualization generation
- Multi-agent AI system (5 specialized agents)
- AutoML capabilities
- Dashboard builder
- Anomaly detection
- Business insights generation

## Setup

1. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

4. Run the application:
```bash
streamlit run app.py
```

## Architecture

The platform uses 5 AI agents:
- **Controller Agent**: Routes requests to appropriate agents
- **Data Agent**: Generates and executes Pandas code
- **Visualization Agent**: Creates charts automatically
- **ML Agent**: Handles predictive analytics
- **Insight Agent**: Generates business insights
