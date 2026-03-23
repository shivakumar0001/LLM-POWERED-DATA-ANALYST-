# 🚀 How to Start the Application

## You're Already in PowerShell with Virtual Environment Active!

Since you see `(.venv)` in your prompt, you're ready to go. Just run:

```powershell
streamlit run app.py
```

---

## Alternative Methods

### Method 1: Direct Streamlit (Recommended when venv is active)
```powershell
streamlit run app.py
```

### Method 2: Using Batch File (from PowerShell)
```powershell
.\start.bat
```

### Method 3: Using Smart Start (from PowerShell)
```powershell
.\smart_start.bat
```

### Method 4: Using Python Script
```powershell
python smart_start.py
```

---

## Common PowerShell Issues

### Issue: "start.bat is not recognized"
**Solution:** Use `.\start.bat` (with dot-slash prefix)

PowerShell requires `.\` for local scripts:
```powershell
# ❌ Wrong
start.bat

# ✅ Correct
.\start.bat
```

### Issue: "Execution Policy" Error
**Solution:** Run this once:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Quick Start Commands

### If Virtual Environment is Active (you see `.venv`)
```powershell
# Just run streamlit directly
streamlit run app.py
```

### If Virtual Environment is NOT Active
```powershell
# Activate it first
.\.venv\Scripts\Activate.ps1

# Then run streamlit
streamlit run app.py
```

---

## What Happens When You Start

1. ✅ Streamlit starts on port 8501 (or next available)
2. ✅ Browser opens automatically
3. ✅ You see the login page
4. ✅ Use default credentials:
   - Email: `admin@example.com`
   - Password: `admin123`

---

## Stopping the Application

Press `Ctrl+C` in the terminal where Streamlit is running.

---

## Troubleshooting

### Port Already in Use
```powershell
# Option 1: Use smart start (finds available port)
python smart_start.py

# Option 2: Specify a different port
streamlit run app.py --server.port 8502
```

### Module Not Found Errors
```powershell
# Reinstall dependencies
pip install -r requirements.txt
```

### Database Errors
```powershell
# Database auto-creates on first run
# If issues persist, delete and restart:
Remove-Item platform_data.db*
streamlit run app.py
```

---

## Pro Tips

1. **Keep Terminal Open** - Don't close the terminal while app is running
2. **Use Ctrl+C to Stop** - Clean shutdown
3. **Check Logs** - Terminal shows all errors and info
4. **Refresh Browser** - If UI doesn't update, refresh the page

---

## Your Current Status

✅ Virtual environment is active (you see `.venv`)
✅ You're in the project directory
✅ Ready to run!

**Just type:**
```powershell
streamlit run app.py
```

And you're good to go! 🎉
