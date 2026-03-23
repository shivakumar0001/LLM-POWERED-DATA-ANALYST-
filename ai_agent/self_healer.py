"""
Self-Healing Engine — real-time file watcher + AI-assisted safe auto-patcher.

Architecture:
  FileWatcher (watchdog)  →  ErrorDetector  →  FixGenerator  →  Verifier  →  SafePatcher
"""
import ast
import os
import sys
import re
import time
import difflib
import threading
import traceback
from typing import Optional

# ── Optional deps (graceful fallback) ─────────────────────────────────────────
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    _WATCHDOG_OK = True
except ImportError:
    _WATCHDOG_OK = False

try:
    import black
    _BLACK_OK = True
except ImportError:
    _BLACK_OK = False

try:
    import subprocess as _sp
    _FLAKE8_OK = bool(_sp.run(
        [sys.executable, "-m", "flake8", "--version"],
        capture_output=True
    ).returncode == 0)
except Exception:
    _FLAKE8_OK = False


# ── Exclude dirs (never watch / scan these) ───────────────────────────────────
_EXCLUDE = {".venv", "venv", "__pycache__", ".git", ".kiro", "node_modules"}


# ═══════════════════════════════════════════════════════════════════════════════
# 1. SYNTAX CHECKER
# ═══════════════════════════════════════════════════════════════════════════════

def check_syntax(source: str, filename: str = "<string>") -> Optional[str]:
    """Return 'Line N: msg' on syntax error, else None."""
    try:
        ast.parse(source)
        return None
    except SyntaxError as e:
        return f"Line {e.lineno}: {e.msg}"


# ═══════════════════════════════════════════════════════════════════════════════
# 2. FORMATTER  (black — optional)
# ═══════════════════════════════════════════════════════════════════════════════

def format_code(source: str) -> tuple[str, bool, str]:
    """
    Format source with black.
    Returns (formatted_source, changed: bool, message: str).
    """
    if not _BLACK_OK:
        return source, False, "black not installed — skipping format"
    try:
        formatted = black.format_str(source, mode=black.FileMode())
        changed = formatted != source
        return formatted, changed, "Formatted with black" if changed else "Already formatted"
    except Exception as e:
        return source, False, f"black error: {e}"


# ═══════════════════════════════════════════════════════════════════════════════
# 3. LINTER  (flake8 — optional)
# ═══════════════════════════════════════════════════════════════════════════════

def lint_file(filepath: str) -> list[str]:
    """Run flake8 on a file. Returns list of issue strings."""
    if not _FLAKE8_OK:
        return []
    try:
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "flake8", "--max-line-length=120",
             "--ignore=E501,W503,E302,E303,W291,W293", filepath],
            capture_output=True, text=True, timeout=15
        )
        lines = [l.strip() for l in result.stdout.splitlines() if l.strip()]
        return lines[:20]  # cap at 20 issues
    except Exception:
        return []


# ═══════════════════════════════════════════════════════════════════════════════
# 4. RULE-BASED FIX GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════

# Each rule: (pattern, replacement, description)
_RULES: list[tuple] = [
    # pandas inplace deprecation (2.x+)
    # Handles: .fillna(val, inplace=True)  AND  .fillna(inplace=True)
    (r'\.(fillna|dropna|drop_duplicates|sort_values|reset_index|rename|set_index|'
     r'reindex|ffill|bfill|interpolate|replace|clip|round|abs|cumsum|cumprod|'
     r'cummax|cummin)\(([^)]*?),\s*inplace\s*=\s*True\)',
     r'.\1(\2)',
     "Remove deprecated inplace=True"),
    # Also handle bare inplace=True with no other args: .dropna(inplace=True)
    (r'\.(fillna|dropna|drop_duplicates|sort_values|reset_index|rename|set_index|'
     r'reindex|ffill|bfill|interpolate|replace|clip|round|abs|cumsum|cumprod|'
     r'cummax|cummin)\(\s*inplace\s*=\s*True\s*\)',
     r'.\1()',
     "Remove deprecated inplace=True (no-arg form)"),
    # print without parens (Python 2 remnant)
    (r'^(\s*)print\s+(?![\(\)])(.*?)$',
     r'\1print(\2)',
     "Fix Python 2 print statement"),
    # bare except → except Exception
    (r'except\s*:\s*$',
     r'except Exception:',
     "Replace bare except with except Exception"),
    # == None → is None
    (r'==\s*None\b',
     r'is None',
     "Replace == None with is None"),
    # != None → is not None
    (r'!=\s*None\b',
     r'is not None',
     "Replace != None with is not None"),
    # common typo: improt → import
    (r'\bimprot\b',
     r'import',
     "Fix typo: improt → import"),
    # f-string missing f prefix: "{var}" → f"{var}"  (heuristic)
    # (too risky to auto-apply — skip)
]


def apply_rules(source: str) -> tuple[str, list[str]]:
    """
    Apply all safe regex rules to source.
    Returns (patched_source, list_of_applied_descriptions).
    """
    applied = []
    result = source
    for pattern, replacement, desc in _RULES:
        new, n = re.subn(pattern, replacement, result, flags=re.MULTILINE)
        if n > 0:
            result = new
            applied.append(f"{desc} ({n}×)")
    return result, applied


# ═══════════════════════════════════════════════════════════════════════════════
# 5. CONFIDENCE SCORER
# ═══════════════════════════════════════════════════════════════════════════════

def confidence_score(original: str, fixed: str, rules_applied: list[str]) -> float:
    """
    Heuristic confidence score 0.0–1.0.
    High confidence = small, targeted change from known rules.
    """
    if original == fixed:
        return 1.0  # no change needed

    orig_lines = original.splitlines()
    fixed_lines = fixed.splitlines()

    # Penalise if fixed code is dramatically longer/shorter
    ratio = len(fixed_lines) / max(len(orig_lines), 1)
    if ratio > 2.0 or ratio < 0.5:
        return 0.3

    # Count changed lines via SequenceMatcher (more accurate than unified_diff)
    matcher = difflib.SequenceMatcher(None, orig_lines, fixed_lines)
    changed = sum(
        max(i2 - i1, j2 - j1)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes()
        if tag != "equal"
    )
    # Cap pct at 1.0 so formatter-only changes on tiny files don't collapse score
    pct_changed = min(changed / max(len(orig_lines), 1), 1.0)

    # Base score: known rules = high confidence, formatter-only = medium, unknown = low
    if rules_applied:
        base = 0.90
    elif fixed_lines and orig_lines and len(fixed_lines) == len(orig_lines):
        base = 0.75  # formatter-only (same line count)
    else:
        base = 0.55

    # Penalise large diffs (max penalty 0.4)
    score = base - (pct_changed * 0.35)
    return round(max(0.1, min(1.0, score)), 2)


# ═══════════════════════════════════════════════════════════════════════════════
# 6. DIFF GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════

def unified_diff(original: str, fixed: str, filename: str = "file.py") -> str:
    """Return a unified diff string."""
    return "\n".join(difflib.unified_diff(
        original.splitlines(keepends=True),
        fixed.splitlines(keepends=True),
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}",
        lineterm=""
    ))


def side_by_side_diff(original: str, fixed: str) -> list[dict]:
    """
    Return list of {line_no, old, new, kind} for UI rendering.
    kind: 'equal' | 'replace' | 'insert' | 'delete'
    """
    matcher = difflib.SequenceMatcher(None, original.splitlines(), fixed.splitlines())
    rows = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        old_lines = original.splitlines()[i1:i2]
        new_lines = fixed.splitlines()[j1:j2]
        max_len = max(len(old_lines), len(new_lines), 1)
        for k in range(max_len):
            rows.append({
                "line_no": i1 + k + 1,
                "old": old_lines[k] if k < len(old_lines) else "",
                "new": new_lines[k] if k < len(new_lines) else "",
                "kind": tag,
            })
    return rows


# ═══════════════════════════════════════════════════════════════════════════════
# 7. SAFE PATCHER
# ═══════════════════════════════════════════════════════════════════════════════

def safe_patch(filepath: str, fixed_source: str,
               confidence: float, min_confidence: float = 0.7) -> dict:
    """
    Write fixed_source to filepath only if confidence >= min_confidence
    AND the fixed source passes syntax check.
    Returns action dict.
    """
    syntax_ok = check_syntax(fixed_source, filepath) is None
    if not syntax_ok:
        return {"patched": False, "reason": "Fixed code has syntax errors — aborted"}
    if confidence < min_confidence:
        return {"patched": False, "reason": f"Confidence {confidence:.0%} < threshold {min_confidence:.0%}"}
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(fixed_source)
        return {"patched": True, "reason": f"Patched (confidence {confidence:.0%})"}
    except Exception as e:
        return {"patched": False, "reason": f"Write error: {e}"}


# ═══════════════════════════════════════════════════════════════════════════════
# 8. HEAL  (main entry point for a single source string)
# ═══════════════════════════════════════════════════════════════════════════════

def heal(source: str, filename: str = "<string>") -> dict:
    """
    Full healing pipeline for a source string.
    Returns rich result dict.
    """
    result = {
        "filename": filename,
        "original": source,
        "fixed": source,
        "syntax_before": check_syntax(source, filename),
        "syntax_after": None,
        "rules_applied": [],
        "formatted": False,
        "format_msg": "",
        "confidence": 1.0,
        "diff": "",
        "changed": False,
    }

    # Step 1 — rule-based fixes
    patched, rules = apply_rules(source)
    result["rules_applied"] = rules

    # Step 2 — format with black
    formatted, fmt_changed, fmt_msg = format_code(patched)
    result["formatted"] = fmt_changed
    result["format_msg"] = fmt_msg
    if fmt_changed:
        patched = formatted

    # Step 3 — verify syntax of fixed code
    result["syntax_after"] = check_syntax(patched, filename)

    # Step 4 — score
    result["confidence"] = confidence_score(source, patched, rules)

    # Step 5 — diff
    if patched != source:
        result["fixed"] = patched
        result["changed"] = True
        result["diff"] = unified_diff(source, patched, os.path.basename(filename))

    return result


# ═══════════════════════════════════════════════════════════════════════════════
# 9. MULTI-FILE SCANNER + HEALER
# ═══════════════════════════════════════════════════════════════════════════════

def scan_and_heal_project(root: str = ".", min_confidence: float = 0.7,
                          auto_patch: bool = False) -> list[dict]:
    """
    Scan every .py file, run heal(), optionally auto-patch.
    Returns list of result dicts (one per file).
    """
    results = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _EXCLUDE]
        for fname in filenames:
            if not fname.endswith(".py"):
                continue
            fpath = os.path.join(dirpath, fname)
            try:
                source = open(fpath, encoding="utf-8", errors="replace").read()
            except Exception as e:
                results.append({"filename": fpath, "error": str(e)})
                continue

            r = heal(source, fpath)
            r["lint_issues"] = lint_file(fpath)

            if auto_patch and r["changed"] and r["syntax_after"] is None:
                patch_result = safe_patch(fpath, r["fixed"], r["confidence"], min_confidence)
                r["patch"] = patch_result
            else:
                r["patch"] = {"patched": False, "reason": "auto_patch disabled or no change"}

            results.append(r)
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# 10. FILE WATCHER  (watchdog — optional)
# ═══════════════════════════════════════════════════════════════════════════════

class _WatcherState:
    """Shared state between watcher thread and Streamlit UI."""
    def __init__(self):
        self.events: list[dict] = []   # recent heal events
        self.running = False
        self._lock = threading.Lock()

    def push(self, event: dict):
        with self._lock:
            self.events.insert(0, event)
            self.events = self.events[:50]  # keep last 50

    def snapshot(self) -> list[dict]:
        with self._lock:
            return list(self.events)

    def clear(self):
        with self._lock:
            self.events.clear()


_watcher_state = _WatcherState()
_observer: Optional[object] = None


def get_watcher_state() -> _WatcherState:
    return _watcher_state


def is_watchdog_available() -> bool:
    return _WATCHDOG_OK


def start_watcher(root: str = ".", min_confidence: float = 0.7,
                  auto_patch: bool = False) -> bool:
    """Start background file watcher. Returns True if started."""
    global _observer
    if not _WATCHDOG_OK:
        return False
    if _watcher_state.running:
        return True  # already running

    class _Handler(FileSystemEventHandler):
        def on_modified(self, event):
            if event.is_directory:
                return
            path = event.src_path
            if not path.endswith(".py"):
                return
            # Skip excluded dirs
            parts = path.replace("\\", "/").split("/")
            if any(p in _EXCLUDE for p in parts):
                return
            try:
                source = open(path, encoding="utf-8", errors="replace").read()
                r = heal(source, path)
                r["timestamp"] = time.strftime("%H:%M:%S")
                r["lint_issues"] = lint_file(path)
                if auto_patch and r["changed"] and r["syntax_after"] is None:
                    r["patch"] = safe_patch(path, r["fixed"], r["confidence"], min_confidence)
                else:
                    r["patch"] = {"patched": False, "reason": "auto_patch off or no change"}
                _watcher_state.push(r)
            except Exception as e:
                _watcher_state.push({
                    "filename": path,
                    "timestamp": time.strftime("%H:%M:%S"),
                    "error": traceback.format_exc(limit=3),
                    "changed": False,
                })

    _observer = Observer()
    _observer.schedule(_Handler(), path=root, recursive=True)
    _observer.start()
    _watcher_state.running = True
    return True


def stop_watcher():
    global _observer
    if _observer and _watcher_state.running:
        try:
            _observer.stop()
            _observer.join(timeout=3)
        except Exception:
            pass
    _watcher_state.running = False
    _observer = None
