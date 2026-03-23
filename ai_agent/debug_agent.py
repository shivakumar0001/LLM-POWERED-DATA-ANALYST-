"""
AI Debug Agent — monitors project files for syntax errors, missing imports,
and auto-installs missing packages via pip.
"""
import ast
import sys
import os
import subprocess
import importlib
import re
import glob
from typing import Optional


# ── Package name mapping (import name → pip install name) ─────────────────────
_IMPORT_TO_PIP = {
    "sklearn": "scikit-learn",
    "cv2": "opencv-python",
    "PIL": "Pillow",
    "bs4": "beautifulsoup4",
    "yaml": "pyyaml",
    "dotenv": "python-dotenv",
    "streamlit_oauth": "streamlit-oauth",
    "plotly": "plotly",
    "pandas": "pandas",
    "numpy": "numpy",
    "scipy": "scipy",
    "statsmodels": "statsmodels",
    "openai": "openai",
    "httpx": "httpx",
    "pyotp": "pyotp",
    "qrcode": "qrcode",
    "openpyxl": "openpyxl",
}

# Standard library modules — never try to pip install these
_STDLIB = set(sys.stdlib_module_names) if hasattr(sys, "stdlib_module_names") else {
    "os", "sys", "re", "ast", "io", "abc", "math", "json", "time", "uuid",
    "hmac", "hashlib", "threading", "subprocess", "importlib", "traceback",
    "logging", "pathlib", "glob", "shutil", "copy", "typing", "dataclasses",
    "functools", "itertools", "collections", "contextlib", "datetime",
    "string", "secrets", "smtplib", "email", "sqlite3", "platform",
    "inspect", "warnings", "weakref", "gc", "struct", "base64", "binascii",
    "urllib", "http", "socket", "ssl", "enum", "textwrap", "pprint",
}

# Project-local packages — never try to pip install these
_LOCAL_PACKAGES = {
    "ai_agent", "app_platform", "platform", "database", "config",
    "data_pipeline", "dashboards", "ml_engine", "monitoring", "assets",
    "ui", "_pages",
    # Individual modules within ai_agent
    "pandas_agent", "code_executor", "llm_engine", "debug_agent",
    "controller_agent", "data_agent", "insight_agent", "ml_agent",
    "model_resolver", "prompt_templates", "smart_automl", "smart_cleaner",
    "visualization_agent",
}


def _pip_name(import_name: str) -> str:
    """Map an import name to its pip package name."""
    root = import_name.split(".")[0]
    return _IMPORT_TO_PIP.get(root, root.replace("_", "-"))


def _is_installable(import_name: str) -> bool:
    root = import_name.split(".")[0]
    return root not in _STDLIB and root not in _LOCAL_PACKAGES


def check_syntax(source: str, filename: str = "<string>") -> Optional[str]:
    """Return error string if syntax error, else None."""
    try:
        ast.parse(source)
        return None
    except SyntaxError as e:
        return f"Line {e.lineno}: {e.msg}"


def extract_imports(source: str) -> list[str]:
    """Extract all top-level import names from source code."""
    imports = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        # Fall back to regex for broken files
        for m in re.finditer(r"^\s*(?:import|from)\s+([\w.]+)", source, re.MULTILINE):
            imports.append(m.group(1))
        return imports

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
    return imports


def check_missing_imports(imports: list[str]) -> list[str]:
    """Return list of import names that cannot be resolved."""
    missing = []
    seen = set()
    for imp in imports:
        root = imp.split(".")[0]
        if root in seen or not _is_installable(root):
            continue
        seen.add(root)
        try:
            importlib.import_module(root)
        except ImportError:
            missing.append(root)
        except Exception:
            pass  # Module exists but has runtime issues — not a missing package
    return missing


def install_package(pip_name: str) -> tuple[bool, str]:
    """Install a package via pip. Returns (success, output)."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", pip_name, "--quiet"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            return True, f"Installed {pip_name}"
        return False, result.stderr.strip()[:300]
    except subprocess.TimeoutExpired:
        return False, f"Timeout installing {pip_name}"
    except Exception as e:
        return False, str(e)


def update_requirements(pip_name: str, req_path: str = "requirements.txt"):
    """Add pip_name to requirements.txt if not already present."""
    try:
        if os.path.exists(req_path):
            content = open(req_path).read()
            base = pip_name.split(">=")[0].split("==")[0].split("[")[0].lower()
            if base not in content.lower():
                with open(req_path, "a") as f:
                    f.write(f"\n{pip_name}")
        else:
            with open(req_path, "w") as f:
                f.write(pip_name + "\n")
    except Exception:
        pass


def scan_file(filepath: str) -> dict:
    """
    Scan a single Python file.
    Returns dict with keys: filepath, syntax_error, missing_imports, imports
    """
    result = {"filepath": filepath, "syntax_error": None, "missing_imports": [], "imports": []}
    try:
        source = open(filepath, encoding="utf-8", errors="replace").read()
    except Exception as e:
        result["syntax_error"] = f"Cannot read file: {e}"
        return result

    result["syntax_error"] = check_syntax(source, filepath)
    result["imports"] = extract_imports(source)
    if result["syntax_error"] is None:
        result["missing_imports"] = check_missing_imports(result["imports"])
    return result


def scan_project(root: str = ".") -> list[dict]:
    """
    Scan all Python files in the project (excluding .venv, __pycache__, .git).
    Returns list of scan results.
    """
    exclude_dirs = {".venv", "venv", "__pycache__", ".git", ".kiro", "node_modules"}
    results = []
    for dirpath, dirnames, filenames in os.walk(root):
        # Prune excluded dirs in-place
        dirnames[:] = [d for d in dirnames if d not in exclude_dirs]
        for fname in filenames:
            if fname.endswith(".py"):
                results.append(scan_file(os.path.join(dirpath, fname)))
    return results


def auto_fix_missing(missing_imports: list[str]) -> list[dict]:
    """
    Auto-install all missing packages.
    Returns list of {import_name, pip_name, success, message}.
    """
    actions = []
    for imp in missing_imports:
        pip_name = _pip_name(imp)
        ok, msg = install_package(pip_name)
        if ok:
            update_requirements(pip_name)
        actions.append({"import_name": imp, "pip_name": pip_name, "success": ok, "message": msg})
    return actions
