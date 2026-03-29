"""
AI Debug Agent page — upgraded with:
  • Live file watcher (watchdog)
  • Diff viewer (before/after)
  • Confidence scoring
  • Paste-and-fix panel
  • Multi-file scan + safe auto-patch
"""
import streamlit as st
import os
import time


def _badge(text, color):
    return (f"<span style='background:{color}22;border:1px solid {color}55;"
            f"border-radius:20px;padding:.15rem .6rem;font-size:.72rem;"
            f"font-weight:700;color:{color}'>{text}</span>")


def _conf_color(score):
    if score >= 0.8: return "#10b981"
    if score >= 0.6: return "#f59e0b"
    return "#ef4444"


def _render_diff(diff_text):
    if not diff_text:
        st.info("No changes.")
        return
    lines = diff_text.splitlines()
    html_lines = []
    for line in lines:
        if line.startswith("+++") or line.startswith("---"):
            color, bg = "#94a3b8", "rgba(255,255,255,0.03)"
        elif line.startswith("+"):
            color, bg = "#6ee7b7", "rgba(16,185,129,0.08)"
        elif line.startswith("-"):
            color, bg = "#fca5a5", "rgba(239,68,68,0.08)"
        elif line.startswith("@@"):
            color, bg = "#93c5fd", "rgba(99,102,241,0.08)"
        else:
            color, bg = "rgba(241,245,249,0.6)", "transparent"
        esc = line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        html_lines.append(
            f"<div style='background:{bg};padding:.05rem .5rem;"
            f"font-family:monospace;font-size:.78rem;color:{color};white-space:pre'>{esc}</div>"
        )
    st.markdown(
        "<div style='background:rgba(0,0,0,0.3);border:1px solid rgba(255,255,255,0.08);"
        "border-radius:10px;padding:.4rem;max-height:400px;overflow-y:auto'>"
        + "".join(html_lines) + "</div>",
        unsafe_allow_html=True
    )



def _render_file_card(r, show_diff=False):
    rel = os.path.relpath(r.get("filename", "?"))
    has_err  = bool(r.get("syntax_before"))
    has_fix  = r.get("changed", False)
    has_lint = bool(r.get("lint_issues"))
    conf     = r.get("confidence", 1.0)
    patched  = r.get("patch", {}).get("patched", False)

    if r.get("error"):
        icon, border = "💥", "#ef4444"
    elif has_err and not has_fix:
        icon, border = "🔴", "#ef4444"
    elif has_fix:
        icon, border = "🟡", "#f59e0b"
    elif has_lint:
        icon, border = "🔵", "#6366f1"
    else:
        icon, border = "🟢", "#10b981"

    badges = ""
    if has_err:
        badges += _badge("SYNTAX ERR", "#ef4444") + " "
    if has_fix:
        badges += _badge(f"FIXABLE · {conf:.0%}", _conf_color(conf)) + " "
    if patched:
        badges += _badge("AUTO-PATCHED", "#10b981") + " "
    if has_lint:
        badges += _badge(f"{len(r['lint_issues'])} lint", "#6366f1") + " "

    with st.expander(f"{icon} {rel}", expanded=False):
        if badges:
            st.markdown(badges, unsafe_allow_html=True)

        if r.get("error"):
            st.error(r["error"])
            return

        c1, c2 = st.columns(2)
        c1.markdown(f"**Syntax before:** `{'✅ OK' if not has_err else r['syntax_before']}`")
        c2.markdown(f"**Syntax after fix:** `{'✅ OK' if not r.get('syntax_after') else r['syntax_after']}`")

        if r.get("rules_applied"):
            st.markdown("**Rules applied:**")
            for rule in r["rules_applied"]:
                st.markdown(f"- {rule}")

        if r.get("format_msg") and r.get("formatted"):
            st.markdown(f"🎨 {r['format_msg']}")

        if r.get("lint_issues"):
            with st.expander(f"🔵 {len(r['lint_issues'])} lint issues"):
                for issue in r["lint_issues"]:
                    st.markdown(f"`{issue}`")

        if has_fix and show_diff:
            st.markdown("**Diff (before → after):**")
            _render_diff(r.get("diff", ""))

        if has_fix and not patched:
            patch_reason = r.get("patch", {}).get("reason", "")
            if patch_reason:
                st.caption(f"Patch skipped: {patch_reason}")



def run():
    st.markdown("<h2>🛠️ AI Debug Agent</h2>", unsafe_allow_html=True)
    st.markdown("""
    <div style='background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.2);
        border-radius:12px;padding:.9rem 1.2rem;margin-bottom:1rem;font-size:.88rem;
        color:rgba(241,245,249,0.75)'>
      🤖 Real-time self-healing system — watches files, detects errors, scores fixes,
      shows diffs, and safely auto-patches with confidence gating.
    </div>""", unsafe_allow_html=True)

    from ai_agent.debug_agent import scan_project, auto_fix_missing
    from ai_agent.self_healer import (
        heal, scan_and_heal_project,
        start_watcher, stop_watcher, get_watcher_state,
        is_watchdog_available, _BLACK_OK, _FLAKE8_OK,
    )

    # ── Capability badges ─────────────────────────────────────────────────────
    caps = []
    caps.append(_badge("watchdog " + ("✅" if is_watchdog_available() else "❌ pip install watchdog"), "#6366f1"))
    caps.append(_badge("black " + ("✅" if _BLACK_OK else "❌ pip install black"), "#8b5cf6"))
    caps.append(_badge("flake8 " + ("✅" if _FLAKE8_OK else "❌ pip install flake8"), "#06b6d4"))
    st.markdown(" ".join(caps) + "<br>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab_scan, tab_heal, tab_watch, tab_paste, tab_pkg, tab_perf = st.tabs([
        "🔍 Scan", "🩹 Heal Project", "👁️ Live Watcher", "📋 Paste & Fix", "📦 Packages", "⚡ Performance"
    ])

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 1 — SCAN  (original behaviour, unchanged)
    # ══════════════════════════════════════════════════════════════════════════
    with tab_scan:
        col_scan, col_fix, col_clear = st.columns([2, 2, 1])
        run_scan = col_scan.button("🔍 Scan Project", use_container_width=True, type="primary", key="t1_scan")
        run_fix  = col_fix.button("⚡ Scan & Auto-Fix Imports", use_container_width=True, key="t1_fix")
        if col_clear.button("🗑️ Clear", use_container_width=True, key="t1_clear"):
            st.session_state.pop("_debug_results", None)
            st.rerun()

        if run_scan or run_fix:
            with st.spinner("Scanning all Python files..."):
                results = scan_project(".")
            st.session_state["_debug_results"] = results
            st.session_state["_debug_autofix"] = run_fix

        results = st.session_state.get("_debug_results")
        if results is None:
            st.markdown("<div style='text-align:center;padding:3rem;color:rgba(241,245,249,0.3)'>Click Scan Project to analyse all files.</div>", unsafe_allow_html=True)
        else:
            total_files   = len(results)
            syntax_errors = [r for r in results if r["syntax_error"]]
            seen_miss = set(); missing_all = []
            for r in results:
                for imp in r["missing_imports"]:
                    if imp not in seen_miss:
                        seen_miss.add(imp); missing_all.append(imp)
            clean_files = total_files - len(syntax_errors) - len([r for r in results if r["missing_imports"]])

            c1,c2,c3,c4 = st.columns(4)
            for col,icon,label,val,color in [
                (c1,"📁","Files Scanned",total_files,"#6366f1"),
                (c2,"✅","Clean",clean_files,"#10b981"),
                (c3,"🔴","Syntax Errors",len(syntax_errors),"#ef4444"),
                (c4,"📦","Missing Pkgs",len(missing_all),"#f59e0b"),
            ]:
                col.markdown(f"""<div style='background:rgba(255,255,255,0.05);border-radius:14px;
                    padding:1rem;border-left:4px solid {color};text-align:center'>
                    <div style='font-size:1.8rem;font-weight:900;color:{color}'>{val}</div>
                    <div style='font-size:.7rem;color:rgba(241,245,249,0.45);text-transform:uppercase'>{icon} {label}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)

            if st.session_state.get("_debug_autofix") and missing_all:
                st.markdown("### ⚡ Auto-Installing Missing Packages")
                fix_results = auto_fix_missing(missing_all)
                st.session_state["_debug_autofix"] = False
                for fr in fix_results:
                    (st.success if fr["success"] else st.error)(
                        f"{'✅' if fr['success'] else '❌'} `{fr['pip_name']}`: {fr['message']}")
                if any(f["success"] for f in fix_results):
                    time.sleep(1)
                    st.session_state["_debug_results"] = scan_project(".")
                    st.rerun()
            elif st.session_state.get("_debug_autofix"):
                st.session_state["_debug_autofix"] = False
                st.success("✅ No missing packages — nothing to install.")

            if missing_all:
                st.markdown("### 📦 Missing Packages")
                st.warning(", ".join(f"`{m}`" for m in missing_all))
                if st.button("⚡ Install All", type="primary", key="t1_install"):
                    with st.spinner("Installing..."):
                        fix_results = auto_fix_missing(missing_all)
                    for fr in fix_results:
                        (st.success if fr["success"] else st.error)(f"{'✅' if fr['success'] else '❌'} `{fr['pip_name']}`")
                    st.session_state["_debug_results"] = scan_project(".")
                    st.rerun()

            terr, tall = st.tabs([f"🔴 Syntax Errors ({len(syntax_errors)})", f"📁 All Files ({total_files})"])
            with terr:
                if not syntax_errors:
                    st.success("✅ No syntax errors found")
                else:
                    for r in syntax_errors:
                        rel = os.path.relpath(r["filepath"])
                        st.markdown(f"""<div style='background:rgba(239,68,68,0.08);border-left:4px solid #ef4444;
                            border-radius:10px;padding:.8rem 1.1rem;margin:.4rem 0'>
                            <div style='font-weight:700;color:#fca5a5'>🔴 {rel}</div>
                            <div style='font-family:monospace;font-size:.82rem;color:rgba(241,245,249,0.7)'>{r["syntax_error"]}</div>
                            </div>""", unsafe_allow_html=True)
            with tall:
                search = st.text_input("🔍 Filter", placeholder="e.g. auth, agent...", label_visibility="collapsed", key="t1_search")
                filtered = [r for r in results if not search or search.lower() in r["filepath"].lower()]
                for r in filtered:
                    rel = os.path.relpath(r["filepath"])
                    has_err = bool(r["syntax_error"]); has_miss = bool(r["missing_imports"])
                    icon = "🔴" if has_err else ("🟡" if has_miss else "🟢")
                    border = "#ef4444" if has_err else ("#f59e0b" if has_miss else "#10b981")
                    detail = ""
                    if has_err: detail = f"<span style='color:#fca5a5;font-size:.78rem'>{r['syntax_error']}</span>"
                    elif has_miss: detail = "<span style='color:#fde68a;font-size:.78rem'>Missing: " + ", ".join(f"<code>{m}</code>" for m in r["missing_imports"]) + "</span>"
                    st.markdown(f"""<div style='background:rgba(255,255,255,0.03);border-left:3px solid {border};
                        border-radius:8px;padding:.5rem .9rem;margin:.2rem 0'>
                        <span style='font-size:.82rem;color:rgba(241,245,249,0.8)'>{icon} {rel}</span>
                        {"<br>" + detail if detail else ""}
                        </div>""", unsafe_allow_html=True)


    # ══════════════════════════════════════════════════════════════════════════
    # TAB 2 — HEAL PROJECT
    # ══════════════════════════════════════════════════════════════════════════
    with tab_heal:
        st.markdown("Scans every `.py` file, applies rule-based fixes + black formatting, shows diffs, and optionally auto-patches.")

        hc1, hc2, hc3 = st.columns(3)
        min_conf = hc1.slider("Min confidence to patch", 0.5, 1.0, 0.75, 0.05, key="h_conf")
        auto_patch = hc2.toggle("Auto-patch files", value=False, key="h_autopatch")
        show_diff  = hc3.toggle("Show diffs", value=True, key="h_diff")

        if st.button("🩹 Heal Entire Project", type="primary", use_container_width=True, key="h_run"):
            with st.spinner("Healing project..."):
                heal_results = scan_and_heal_project(".", min_confidence=min_conf, auto_patch=auto_patch)
            st.session_state["_heal_results"] = heal_results

        heal_results = st.session_state.get("_heal_results")
        if heal_results:
            changed  = [r for r in heal_results if r.get("changed")]
            patched  = [r for r in heal_results if r.get("patch", {}).get("patched")]
            errors   = [r for r in heal_results if r.get("syntax_before")]
            lint_cnt = sum(len(r.get("lint_issues", [])) for r in heal_results)

            c1,c2,c3,c4 = st.columns(4)
            for col,icon,label,val,color in [
                (c1,"📁","Files",len(heal_results),"#6366f1"),
                (c2,"🩹","Fixable",len(changed),"#f59e0b"),
                (c3,"✅","Patched",len(patched),"#10b981"),
                (c4,"🔵","Lint Issues",lint_cnt,"#06b6d4"),
            ]:
                col.markdown(f"""<div style='background:rgba(255,255,255,0.05);border-radius:14px;
                    padding:1rem;border-left:4px solid {color};text-align:center'>
                    <div style='font-size:1.8rem;font-weight:900;color:{color}'>{val}</div>
                    <div style='font-size:.7rem;color:rgba(241,245,249,0.45);text-transform:uppercase'>{icon} {label}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)

            filter_mode = st.selectbox("Show", ["All files", "Fixable only", "Patched only", "Errors only"], key="h_filter")
            search2 = st.text_input("🔍 Filter by filename", label_visibility="collapsed", placeholder="e.g. agent, auth...", key="h_search")

            display = heal_results
            if filter_mode == "Fixable only":   display = changed
            elif filter_mode == "Patched only": display = patched
            elif filter_mode == "Errors only":  display = errors
            if search2:
                display = [r for r in display if search2.lower() in r.get("filename","").lower()]

            for r in display:
                _render_file_card(r, show_diff=show_diff)


    # ══════════════════════════════════════════════════════════════════════════
    # TAB 3 — LIVE WATCHER
    # ══════════════════════════════════════════════════════════════════════════
    with tab_watch:
        ws = get_watcher_state()

        if not is_watchdog_available():
            st.warning("watchdog not installed. Run: `pip install watchdog`")
        else:
            wc1, wc2, wc3 = st.columns(3)
            w_conf     = wc1.slider("Min confidence", 0.5, 1.0, 0.75, 0.05, key="w_conf")
            w_autopatch = wc2.toggle("Auto-patch on save", value=False, key="w_patch")
            w_refresh  = wc3.slider("UI refresh (sec)", 2, 30, 5, key="w_refresh")

            col_start, col_stop, col_clr = st.columns(3)
            if col_start.button("▶ Start Watcher", use_container_width=True, type="primary", key="w_start"):
                started = start_watcher(".", min_confidence=w_conf, auto_patch=w_autopatch)
                if started:
                    st.success("👁️ Watcher started — edit any .py file to see live results.")
                else:
                    st.error("Failed to start watcher.")

            if col_stop.button("⏹ Stop Watcher", use_container_width=True, key="w_stop"):
                stop_watcher()
                st.info("Watcher stopped.")

            if col_clr.button("🗑️ Clear Events", use_container_width=True, key="w_clear"):
                ws.clear()
                st.rerun()

            # Status pill
            status_color = "#10b981" if ws.running else "#ef4444"
            status_text  = "RUNNING" if ws.running else "STOPPED"
            st.markdown(
                f"<div style='display:inline-flex;align-items:center;gap:.5rem;"
                f"background:{status_color}22;border:1px solid {status_color}55;"
                f"border-radius:20px;padding:.3rem .9rem;font-size:.8rem;font-weight:700;color:{status_color}'>"
                f"<div style='width:8px;height:8px;background:{status_color};border-radius:50%;"
                f"box-shadow:0 0 6px {status_color}'></div> {status_text}</div>",
                unsafe_allow_html=True
            )

            events = ws.snapshot()
            if not events:
                st.markdown("<div style='text-align:center;padding:2rem;color:rgba(241,245,249,0.3)'>No events yet — start the watcher and edit a file.</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"**{len(events)} recent event(s):**")
                for ev in events:
                    ts   = ev.get("timestamp", "")
                    rel  = os.path.relpath(ev.get("filename", "?"))
                    changed = ev.get("changed", False)
                    conf = ev.get("confidence", 1.0)
                    patched = ev.get("patch", {}).get("patched", False)

                    if ev.get("error"):
                        icon, border = "💥", "#ef4444"
                    elif patched:
                        icon, border = "✅", "#10b981"
                    elif changed:
                        icon, border = "🩹", "#f59e0b"
                    else:
                        icon, border = "🟢", "#6366f1"

                    with st.expander(f"{icon} [{ts}] {rel}", expanded=False):
                        if ev.get("error"):
                            st.error(ev["error"])
                            continue
                        c1, c2, c3 = st.columns(3)
                        c1.metric("Changed", "Yes" if changed else "No")
                        c2.metric("Confidence", f"{conf:.0%}")
                        c3.metric("Patched", "Yes" if patched else "No")
                        if ev.get("rules_applied"):
                            st.markdown("**Rules:** " + " · ".join(ev["rules_applied"]))
                        if ev.get("lint_issues"):
                            st.markdown("**Lint:** " + " | ".join(ev["lint_issues"][:5]))
                        if changed:
                            _render_diff(ev.get("diff", ""))

            if ws.running:
                time.sleep(w_refresh)
                st.rerun()


    # ══════════════════════════════════════════════════════════════════════════
    # TAB 4 — PASTE & FIX
    # ══════════════════════════════════════════════════════════════════════════
    with tab_paste:
        st.markdown("Paste any Python snippet — get instant syntax check, rule fixes, black formatting, and a diff.")

        sample = '''# Example with common issues
import pandas as pd

def clean(df):
    df.fillna(0, inplace=True)
    df.dropna(inplace=True)
    if df is None:
        pass
    if df == None:
        pass
    return df
'''
        code_input = st.text_area("Paste Python code:", value=sample, height=260, key="paste_code")

        pc1, pc2 = st.columns(2)
        run_heal = pc1.button("🩹 Heal Code", type="primary", use_container_width=True, key="paste_run")
        copy_hint = pc2.empty()

        if run_heal and code_input.strip():
            from ai_agent.self_healer import heal as _heal
            result = _heal(code_input, "pasted_code.py")

            # Metrics row
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Syntax Before", "✅ OK" if not result["syntax_before"] else "❌ Error")
            m2.metric("Syntax After",  "✅ OK" if not result["syntax_after"]  else "❌ Error")
            m3.metric("Confidence", f"{result['confidence']:.0%}")
            m4.metric("Changed", "Yes" if result["changed"] else "No")

            if result["rules_applied"]:
                st.markdown("**Rules applied:**")
                for r in result["rules_applied"]:
                    st.markdown(f"- {r}")

            if result.get("format_msg") and result.get("formatted"):
                st.markdown(f"🎨 {result['format_msg']}")

            if result["syntax_before"]:
                st.error(f"Syntax error in original: {result['syntax_before']}")
            if result["syntax_after"]:
                st.error(f"Syntax error in fixed code: {result['syntax_after']}")

            tab_fixed, tab_diff = st.tabs(["✅ Fixed Code", "📊 Diff"])
            with tab_fixed:
                st.code(result["fixed"], language="python")
                copy_hint.caption("Copy the fixed code above ↑")
            with tab_diff:
                _render_diff(result.get("diff", ""))

        elif run_heal:
            st.warning("Paste some code first.")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 5 — PACKAGES
    # ══════════════════════════════════════════════════════════════════════════
    with tab_pkg:
        st.markdown("Scan the project for missing imports and install them.")

        if st.button("🔍 Scan for Missing Packages", type="primary", use_container_width=True, key="pkg_scan"):
            with st.spinner("Scanning..."):
                pkg_results = scan_project(".")
            seen = set(); missing = []
            for r in pkg_results:
                for imp in r["missing_imports"]:
                    if imp not in seen:
                        seen.add(imp); missing.append(imp)
            st.session_state["_pkg_missing"] = missing

        missing = st.session_state.get("_pkg_missing")
        if missing is None:
            st.info("Click scan to check for missing packages.")
        elif not missing:
            st.success("✅ All imports are satisfied — nothing to install.")
        else:
            st.warning(f"Found **{len(missing)}** missing package(s):")
            for m in missing:
                st.markdown(f"- `{m}`")
            if st.button("⚡ Install All Missing", type="primary", use_container_width=True, key="pkg_install"):
                with st.spinner("Installing..."):
                    fix_results = auto_fix_missing(missing)
                for fr in fix_results:
                    (st.success if fr["success"] else st.error)(
                        f"{'✅' if fr['success'] else '❌'} `{fr['pip_name']}`: {fr['message']}")
                st.session_state.pop("_pkg_missing", None)
                st.rerun()

        st.markdown("---")
        st.markdown("**Install optional enhancers:**")
        ec1, ec2, ec3 = st.columns(3)
        for col, pkg, desc in [
            (ec1, "watchdog", "Live file watcher"),
            (ec2, "black",    "Code formatter"),
            (ec3, "flake8",   "Linter"),
        ]:
            if col.button(f"pip install {pkg}", use_container_width=True, key=f"inst_{pkg}"):
                import subprocess
                r = subprocess.run([__import__("sys").executable, "-m", "pip", "install", pkg, "--quiet"],
                                   capture_output=True, text=True)
                if r.returncode == 0:
                    st.success(f"✅ {pkg} installed — refresh the page.")
                else:
                    st.error(f"❌ {r.stderr[:200]}")

    # ══════════════════════════════════════════════════════════════════════════
    # TAB 6 — PERFORMANCE AGENT
    # ══════════════════════════════════════════════════════════════════════════
    with tab_perf:
        from services.performance_agent import (
            start as _pa_start, stop as _pa_stop, is_running as _pa_running,
            get_snapshot, force_gc, force_cache_clear, force_temp_clean,
            force_vacuum, get_config, update_config,
        )

        st.markdown("Real-time background agent that monitors memory, cache, temp files, and DB health.")

        # ── Status + controls ─────────────────────────────────────────────────
        _pa_status = _pa_running()
        _sc1, _sc2, _sc3, _sc4 = st.columns(4)

        if _sc1.button("▶ Start Agent" if not _pa_status else "⏹ Stop Agent",
                       use_container_width=True,
                       type="primary" if not _pa_status else "secondary",
                       key="pa_toggle"):
            if _pa_status:
                _pa_stop()
                st.info("Performance Agent stopped.")
            else:
                _pa_start()
                st.success("Performance Agent started.")
            st.rerun()

        if _sc2.button("🗑️ Force GC", use_container_width=True, key="pa_gc"):
            n = force_gc()
            st.success(f"GC collected {n} objects.")

        if _sc3.button("🧹 Clear Caches", use_container_width=True, key="pa_cache"):
            force_cache_clear()
            st.success("All @st.cache_data entries cleared.")

        if _sc4.button("💾 Vacuum DB", use_container_width=True, key="pa_vacuum"):
            force_vacuum()
            st.success("Database vacuumed.")

        st.divider()

        # ── Metrics ───────────────────────────────────────────────────────────
        snap = get_snapshot()
        m = snap["metrics"]

        st.markdown("#### 📊 Live Metrics")
        mc1, mc2, mc3, mc4, mc5 = st.columns(5)
        mc1.metric("Memory",         f"{m.get('memory_mb', 0):.0f} MB")
        mc2.metric("GC Runs",        m.get("gc_runs", 0))
        mc3.metric("Cache Clears",   m.get("cache_clears", 0))
        mc4.metric("Temp Cleaned",   m.get("temp_files_cleaned", 0))
        mc5.metric("DB Vacuums",     m.get("db_vacuums", 0))

        _uptime = snap.get("uptime_sec", 0)
        _checks = m.get("checks_run", 0)
        st.caption(f"Agent {'🟢 running' if snap['running'] else '🔴 stopped'} · "
                   f"Uptime: {int(_uptime//3600)}h {int((_uptime%3600)//60)}m · "
                   f"Checks run: {_checks}")

        st.divider()

        # ── Config ────────────────────────────────────────────────────────────
        st.markdown("#### ⚙️ Agent Configuration")
        cfg = get_config()
        cc1, cc2, cc3 = st.columns(3)
        new_interval = cc1.number_input("Check interval (sec)", 10, 300,
                                         cfg["check_interval_sec"], key="pa_interval")
        new_mem_warn = cc2.number_input("Memory warn (MB)", 100, 2000,
                                         cfg["memory_warn_mb"], key="pa_mem_warn")
        new_mem_gc   = cc3.number_input("Memory GC (MB)", 200, 4000,
                                         cfg["memory_gc_mb"], key="pa_mem_gc")
        if st.button("💾 Apply Config", key="pa_apply_cfg"):
            update_config(
                check_interval_sec=new_interval,
                memory_warn_mb=new_mem_warn,
                memory_gc_mb=new_mem_gc,
            )
            st.success("Config updated.")

        st.divider()

        # ── Event log ─────────────────────────────────────────────────────────
        st.markdown("#### 📋 Agent Event Log")
        events = snap.get("events", [])
        if not events:
            st.info("No events yet — start the agent to begin monitoring.")
        else:
            for ev in events[:30]:
                level = ev.get("level", "OK")
                color = {"OK": "#22c55e", "WARN": "#f59e0b", "ERROR": "#ef4444", "INFO": "#6366f1"}.get(level, "#9ca3af")
                st.markdown(
                    f"<div style='font-family:monospace;font-size:.78rem;padding:.2rem .5rem;"
                    f"border-left:3px solid {color};margin:.15rem 0;"
                    f"background:rgba(255,255,255,0.02);border-radius:0 4px 4px 0'>"
                    f"<span style='color:{color};font-weight:700'>[{ev['time']}] {level}</span>"
                    f" <span style='color:rgba(241,245,249,0.75)'>{ev['msg']}</span></div>",
                    unsafe_allow_html=True
                )

        # Auto-refresh when agent is running
        if _pa_status:
            import time as _t
            _t.sleep(5)
            st.rerun()
