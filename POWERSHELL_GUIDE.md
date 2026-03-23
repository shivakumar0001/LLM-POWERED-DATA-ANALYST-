# 🔷 PowerShell User Guide

## Quick Start (You're Here!)

You're currently in PowerShell with the virtual environment active (you see `.venv`).

**Just run this command:**
```powershell
streamlit run app.py
```

That's it! The app will start and open in your browser. 🎉

---

## Understanding PowerShell Syntax

### The `.\` Prefix Rule

PowerShell requires `.\` for local scripts in the current directory:

```powershell
# ❌ WRONG - PowerShell won't find it
start.bat

# ✅ CORRECT - PowerShell will execute it
.\start.bat
```

**Why?** Security feature - PowerShell doesn't run scripts from current directory by default.

---

## All Ways to Start the Application

### Method 1: Direct Streamlit (Fastest)
**When to use:** Virtual environment is already active (you see `.venv`)

```powershell
streamlit run app.py
```

### Method 2: PowerShell Script (Recommended)
**When to use:** Fresh start, handles everything automatically

```powershell
.\start.ps1
```

### Method 3: Batch File
**When to use:** Compatible with both PowerShell and CMD

```powershell
.\start.bat
```

### Method 4: Smart Start
**When to use:** Port 8501 is busy, need auto port detection

```powershell
.\smart_start.bat
```

### Method 5: Python Script
**When to use:** Need programmatic control

```powershell
python smart_start.py
```

---

## Virtual Environment Management

### Check if Virtual Environment is Active
Look at your prompt:
```powershell
# Active - you see (.venv)
(.venv) PS C:\...\LLM_POWERED_DATA_ANALYST>

# Not active - no (.venv)
PS C:\...\LLM_POWERED_DATA_ANALYST>
```

### Activate Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```

### Deactivate Virtual Environment
```powershell
deactivate
```

---

## Common PowerShell Errors & Solutions

### Error 1: "start.bat is not recognized"
```
start.bat : The term 'start.bat' is not recognized...
```

**Solution:** Add `.\` prefix
```powershell
.\start.bat
```

### Error 2: "Execution Policy" Error
```
cannot be loaded because running scripts is disabled...
```

**Solution:** Change execution policy (one-time setup)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Error 3: "streamlit is not recognized"
```
streamlit : The term 'streamlit' is not recognized...
```

**Solution:** Activate virtual environment first
```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

### Error 4: Port Already in Use
```
Address already in use
```

**Solution:** Use smart start for auto port detection
```powershell
python smart_start.py
```

Or specify a different port:
```powershell
streamlit run app.py --server.port 8502
```

---

## PowerShell Tips & Tricks

### 1. Tab Completion
Type partial command and press `Tab`:
```powershell
.\st[Tab]  # Completes to .\start.bat or .\start.ps1
```

### 2. Command History
- Press `↑` to see previous commands
- Press `Ctrl+R` to search command history

### 3. Clear Screen
```powershell
cls
# or
Clear-Host
```

### 4. Stop Running Application
Press `Ctrl+C` in the terminal

### 5. Check Running Processes
```powershell
Get-Process | Where-Object {$_.ProcessName -like "*streamlit*"}
```

### 6. Kill Streamlit Processes
```powershell
Get-Process | Where-Object {$_.ProcessName -like "*streamlit*"} | Stop-Process -Force
```

---

## Recommended Workflow

### First Time Setup
```powershell
# 1. Navigate to project
cd C:\Users\souda\OneDrive\Desktop\LLM_POWERED_DATA_ANALYST

# 2. Create virtual environment (if not exists)
python -m venv .venv

# 3. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements.txt

# 5. Start application
streamlit run app.py
```

### Daily Use
```powershell
# 1. Navigate to project
cd C:\Users\souda\OneDrive\Desktop\LLM_POWERED_DATA_ANALYST

# 2. Start application (handles everything)
.\start.ps1
```

### Quick Start (if venv already active)
```powershell
# Just run streamlit
streamlit run app.py
```

---

## Troubleshooting Checklist

### Application Won't Start

1. **Check virtual environment**
   ```powershell
   # Should see (.venv) in prompt
   # If not, activate it:
   .\.venv\Scripts\Activate.ps1
   ```

2. **Check dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Check port availability**
   ```powershell
   # Use smart start for auto port detection
   python smart_start.py
   ```

4. **Check for errors**
   ```powershell
   # Run with verbose output
   streamlit run app.py --logger.level=debug
   ```

### Application Crashes

1. **Check terminal output** - Look for error messages
2. **Check database** - Delete `platform_data.db*` if corrupted
3. **Check .env file** - Ensure OPENAI_API_KEY is set
4. **Restart fresh** - Close terminal, open new one, try again

---

## PowerShell Aliases (Optional)

Add these to your PowerShell profile for quick access:

```powershell
# Open profile
notepad $PROFILE

# Add these lines:
function Start-DataAnalyst {
    Set-Location "C:\Users\souda\OneDrive\Desktop\LLM_POWERED_DATA_ANALYST"
    .\.venv\Scripts\Activate.ps1
    streamlit run app.py
}

Set-Alias -Name analyst -Value Start-DataAnalyst
```

Then you can start the app from anywhere:
```powershell
analyst
```

---

## Current Status

✅ You're in PowerShell
✅ Virtual environment is active (`.venv`)
✅ You're in the project directory
✅ Ready to run!

**Next step:**
```powershell
streamlit run app.py
```

---

## Need Help?

- **Quick Start:** See `QUICK_START.md`
- **Full Guide:** See `START_HERE.md`
- **Troubleshooting:** See `TROUBLESHOOTING.md`
- **This Guide:** See `POWERSHELL_GUIDE.md`

---

**Happy analyzing!** 📊🤖
