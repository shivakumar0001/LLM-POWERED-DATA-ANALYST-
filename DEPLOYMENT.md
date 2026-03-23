# Deployment Guide

## 🚀 Deployment Options

### Option 1: Streamlit Community Cloud (Recommended)

**Pros:**
- Free hosting
- Easy setup
- Automatic updates
- HTTPS included

**Steps:**

1. **Push to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/ai-data-analyst.git
git push -u origin main
```

2. **Deploy on Streamlit Cloud**
- Go to https://share.streamlit.io
- Click "New app"
- Connect GitHub repository
- Select `app.py` as main file
- Add secrets (OpenAI API key)
- Click "Deploy"

3. **Configure Secrets**
In Streamlit Cloud dashboard, add:
```toml
OPENAI_API_KEY = "sk-your-key-here"
```

### Option 2: Docker Deployment

**Create Dockerfile:**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

**Build and Run:**
```bash
docker build -t ai-data-analyst .
docker run -p 8501:8501 -e OPENAI_API_KEY=your-key ai-data-analyst
```

### Option 3: AWS EC2

**Steps:**

1. Launch EC2 instance (Ubuntu)
2. SSH into instance
3. Install dependencies:
```bash
sudo apt update
sudo apt install python3-pip
```

4. Clone repository:
```bash
git clone https://github.com/yourusername/ai-data-analyst.git
cd ai-data-analyst
```

5. Install requirements:
```bash
pip3 install -r requirements.txt
```

6. Run with nohup:
```bash
nohup streamlit run app.py --server.port 8501 &
```

### Option 4: Heroku

**Create Procfile:**
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

**Deploy:**
```bash
heroku create ai-data-analyst
git push heroku main
heroku config:set OPENAI_API_KEY=your-key
```

## 🔒 Security Best Practices

1. **Environment Variables**
   - Never commit API keys
   - Use `.env` for local
   - Use secrets manager for production

2. **Authentication**
   - Add user login (optional)
   - Restrict access to sensitive data

3. **Rate Limiting**
   - Limit API calls per user
   - Implement caching

## 📊 Monitoring

### Streamlit Cloud
- Built-in analytics
- Error tracking
- Usage metrics

### Custom Monitoring
```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

logger.info(f"User query: {question}")
```

## 🔄 CI/CD Pipeline

**GitHub Actions Example:**
```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Streamlit
        run: echo "Auto-deploy configured"
```

## 📈 Scaling

### For High Traffic:
1. Use load balancer
2. Multiple instances
3. Database caching
4. CDN for static assets

### Database:
- PostgreSQL for production
- Redis for caching
- S3 for file storage
