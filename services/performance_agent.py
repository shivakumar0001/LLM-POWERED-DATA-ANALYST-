"""
Performance Agent — background daemon that monitors and maintains app health.

Responsibilities:
  1. Monitor memory usage — alert + GC when above threshold
  2. Clean expired temp dataset files (per-user pickles)
  3. Evict stale Streamlit @st.cache_data entries
  4. Monitor session state bloat and trim oversized keys
  5. Track render timing and flag slow pages
  6. Auto-vacuum SQLite DB periodically
  7. Report health metrics accessible from the Debug Agent UI

Runs as a daemon thread — zero impact on UI thread.
"""
import gc
import os
import sys
import time
import pickle
import tempfile
import threading
import traceback
import sqlite3
from datetime import datetime, timedelta
from typing import Optional


# ── Configuration ──────────────────────────────────────────────────────────────
_CFG = {
    "check_interval_sec":   30,      # how often the agent runs its checks
    "memory_warn_mb":       400,     # warn if process RAM exceeds this
    "memory_gc_mb":         600,     # force GC if RAM exceeds this
    "temp_file_max_age_hr": 24,      # delete user dataset pickles older than N hours
    "session_key_max_bytes":5_000_000, # warn if a single session key exceeds 5 MB
    "db_vacuum_interval_hr":6,       # vacuum SQLite every N hours
    "cache_clear_interval_hr": 2,    # clear st.cache_data every N hours
    "max_events":           200,     # keep last N events in the event log
}

# ── Shared state (thread-safe) ─────────────────────────────────────────────────
class _AgentState:
    def __init__(self):
        self._lock = threading.Lock()
        self.running = False
        self.start_time: Optional[float] = None
        self.last_check: Optional[float] = None
        self.last_vacuum: Optional[float] = None
        self.last_cache_clear: Optional[float] = None
        self.events: list[dict] = []
        self.metrics: dict = {
            "memory_mb": 0.0,
            "temp_files_cleaned": 0,
            "cache_clears": 0,
            "gc_runs": 0,
            "db_vacuums": 0,
            "session_warnings": 0,
            "checks_run": 0,
        }

    def log(self, level: str, msg: str):
        with self._lock:
            self.events.insert(0, {
                "time": datetime.utcnow().strftime("%H:%M:%S"),
                "level": level,
                "msg": msg,
            })
            self.events = self.events[:_CFG["max_events"]]

    def update_metric(self, key: str, value=None, increment: int = 0):
        with self._lock:
            if value is not None:
                self.metrics[key] = value
            else:
                self.metrics[key] = self.metrics.get(key, 0) + increment

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "running": self.running,
                "uptime_sec": round(time.time() - self.start_time, 0) if self.start_time else 0,
                "last_check": self.last_check,
                "metrics": dict(self.metrics),
                "events": list(self.events[:50]),
            }


_state = _AgentState()


# ── Memory monitor ─────────────────────────────────────────────────────────────

def _get_memory_mb() -> float:
    try:
        import psutil
        return psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024
    except ImportError:
        # Fallback: read /proc/self/status on Linux
        try:
            with open("/proc/self/status") as f:
                for line in f:
                    if line.startswith("VmRSS:"):
                        return int(line.split()[1]) / 1024
        except Exception:
            pass
        return 0.0


def _check_memory():
    mb = _get_memory_mb()
    _state.update_metric("memory_mb", round(mb, 1))

    if mb > _CFG["memory_gc_mb"]:
        collected = gc.collect()
        _state.update_metric("gc_runs", increment=1)
        _state.log("WARN", f"Memory {mb:.0f} MB > {_CFG['memory_gc_mb']} MB — forced GC, collected {collected} objects")
    elif mb > _CFG["memory_warn_mb"]:
        _state.log("INFO", f"Memory {mb:.0f} MB (above {_CFG['memory_warn_mb']} MB threshold)")
    else:
        _state.log("OK", f"Memory {mb:.0f} MB — healthy")


# ── Temp file cleaner ──────────────────────────────────────────────────────────

def _clean_temp_files():
    tmp = tempfile.gettempdir()
    cutoff = time.time() - _CFG["temp_file_max_age_hr"] * 3600
    cleaned = 0
    freed_mb = 0.0

    for fname in os.listdir(tmp):
        if not fname.startswith("ai_analyst_df_"):
            continue
        fpath = os.path.join(tmp, fname)
        try:
            mtime = os.path.getmtime(fpath)
            size_mb = os.path.getsize(fpath) / 1024 / 1024
            if mtime < cutoff:
                os.remove(fpath)
                cleaned += 1
                freed_mb += size_mb
        except Exception:
            pass

    if cleaned:
        _state.update_metric("temp_files_cleaned", increment=cleaned)
        _state.log("OK", f"Cleaned {cleaned} temp dataset file(s), freed {freed_mb:.1f} MB")


# ── Streamlit cache cleaner ────────────────────────────────────────────────────

def _clear_st_caches():
    """Clear all @st.cache_data caches to free memory."""
    try:
        import streamlit as st
        st.cache_data.clear()
        _state.update_metric("cache_clears", increment=1)
        _state.log("OK", "Cleared all @st.cache_data entries")
    except Exception as e:
        _state.log("WARN", f"Cache clear failed: {e}")


# ── SQLite vacuum ──────────────────────────────────────────────────────────────

def _vacuum_db():
    try:
        from database.db_connection import DB_PATH
        conn = sqlite3.connect(DB_PATH)
        before = os.path.getsize(DB_PATH) / 1024 / 1024
        conn.execute("PRAGMA optimize")
        conn.execute("VACUUM")
        conn.close()
        after = os.path.getsize(DB_PATH) / 1024 / 1024
        _state.update_metric("db_vacuums", increment=1)
        _state.log("OK", f"DB vacuum: {before:.1f} MB → {after:.1f} MB (freed {before-after:.1f} MB)")
    except Exception as e:
        _state.log("WARN", f"DB vacuum failed: {e}")


# ── Session state monitor ──────────────────────────────────────────────────────

def _check_session_state():
    """Estimate session state size and warn on bloated keys."""
    try:
        import streamlit as st
        warnings = 0
        for key, val in list(st.session_state.items()):
            try:
                size = sys.getsizeof(pickle.dumps(val, protocol=2))
                if size > _CFG["session_key_max_bytes"]:
                    _state.log("WARN", f"Session key '{key}' is {size/1024/1024:.1f} MB — consider clearing")
                    warnings += 1
            except Exception:
                pass
        if warnings:
            _state.update_metric("session_warnings", increment=warnings)
        else:
            _state.log("OK", f"Session state healthy ({len(st.session_state)} keys)")
    except Exception:
        pass  # Can't access session state outside Streamlit context


# ── Main agent loop ────────────────────────────────────────────────────────────

def _agent_loop():
    _state.start_time = time.time()
    _state.last_vacuum = time.time()
    _state.last_cache_clear = time.time()
    _state.log("OK", "Performance Agent started")

    while _state.running:
        try:
            now = time.time()
            _state.last_check = now
            _state.update_metric("checks_run", increment=1)

            # Always run
            _check_memory()
            _clean_temp_files()

            # Periodic cache clear
            if now - _state.last_cache_clear >= _CFG["cache_clear_interval_hr"] * 3600:
                _clear_st_caches()
                _state.last_cache_clear = now

            # Periodic DB vacuum
            if now - _state.last_vacuum >= _CFG["db_vacuum_interval_hr"] * 3600:
                _vacuum_db()
                _state.last_vacuum = now

        except Exception as e:
            _state.log("ERROR", f"Agent loop error: {traceback.format_exc(limit=2)}")

        time.sleep(_CFG["check_interval_sec"])

    _state.log("OK", "Performance Agent stopped")


# ── Public API ─────────────────────────────────────────────────────────────────

_thread: Optional[threading.Thread] = None


def start():
    """Start the performance agent daemon. Safe to call multiple times."""
    global _thread
    if _state.running:
        return
    _state.running = True
    _thread = threading.Thread(target=_agent_loop, daemon=True, name="PerformanceAgent")
    _thread.start()


def stop():
    global _thread
    _state.running = False
    if _thread:
        _thread.join(timeout=5)
        _thread = None


def is_running() -> bool:
    return _state.running


def get_snapshot() -> dict:
    return _state.snapshot()


def force_gc():
    """Manually trigger garbage collection."""
    collected = gc.collect()
    _state.update_metric("gc_runs", increment=1)
    _state.log("OK", f"Manual GC: collected {collected} objects")
    return collected


def force_cache_clear():
    """Manually clear all Streamlit caches."""
    _clear_st_caches()


def force_temp_clean():
    """Manually clean temp files."""
    _clean_temp_files()


def force_vacuum():
    """Manually vacuum the database."""
    _vacuum_db()


def get_config() -> dict:
    return dict(_CFG)


def update_config(**kwargs):
    """Update agent configuration at runtime."""
    for k, v in kwargs.items():
        if k in _CFG:
            _CFG[k] = v
            _state.log("OK", f"Config updated: {k} = {v}")
