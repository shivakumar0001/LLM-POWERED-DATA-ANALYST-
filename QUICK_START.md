# 🚀 Quick Start Guide

## Start the Application

### For PowerShell Users (Recommended)

**If virtual environment is already active** (you see `.venv` in prompt):
```powershell
streamlit run app.py
```

**If virtual environment is NOT active**:
```powershell
# Option 1: Use PowerShell script
.\start.ps1

# Option 2: Manual activation
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

### For Command Prompt Users

**Option 1: Simple Start**
```cmd
.\start.bat
```

**Option 2: Smart Start (Auto Port Detection)**
```cmd
.\smart_start.bat
```

**Option 3: Manual**
```cmd
.venv\Scripts\activate
streamlit run app.py
```

### Important PowerShell Note
PowerShell requires `.\` prefix for local scripts:
- ✅ Correct: `.\start.bat` or `.\start.ps1`
- ❌ Wrong: `start.bat`

---

## First Time Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key:
     ```
     OPENAI_API_KEY=your_key_here
     ```

3. **Optional: Configure OAuth**
   Add to `.env` for Google/GitHub login:
   ```
   GOOGLE_CLIENT_ID=your_google_client_id
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   GITHUB_CLIENT_ID=your_github_client_id
   GITHUB_CLIENT_SECRET=your_github_client_secret
   ```

---

## Default Login Credentials

### Admin Account
- Email: `admin@example.com`
- Password: `admin123`

### Test User
- Email: `user@example.com`
- Password: `user123`

---

## Features Available

✅ **Authentication**
- Email/Password login
- OAuth (Google, GitHub)
- 2FA support
- User registration

✅ **AI Agents (6 Total)**
- Data Agent - Data analysis
- Visualization Agent - Chart creation
- Insight Agent - Pattern detection
- ML Agent - Anomaly detection
- Controller Agent - Task routing
- Debug Agent - Error diagnosis

✅ **Analytics**
- Data upload (CSV, Excel, JSON)
- 150+ chart types
- Advanced analytics
- Real-time visualization
- AutoML pipeline

✅ **Management**
- Admin panel
- User management
- Activity tracking
- Report generation

---

## Troubleshooting

### Port Already in Use
```bash
# Use smart start for automatic port detection
smart_start.bat
```

### Missing Dependencies
```bash
pip install -r requirements.txt
```

### Database Issues
```bash
# Database auto-creates on first run
# If issues persist, delete platform_data.db and restart
```

---

## Documentation

- 📖 **START_HERE.md** - Comprehensive guide
- 🏗️ **ARCHITECTURE.md** - System design
- 🔧 **BUILD_GUIDE.md** - Detailed setup
- 🚀 **DEPLOYMENT.md** - Production deployment
- 🔍 **TROUBLESHOOTING.md** - Common issues
- 🧹 **CLEANUP_SUMMARY.md** - Recent cleanup details

---

## Support

For issues or questions:
1. Check **TROUBLESHOOTING.md**
2. Review **START_HERE.md**
3. Check application logs in terminal

---

**Ready to go!** 🎉

Run `start.bat` and start analyzing data with AI!
