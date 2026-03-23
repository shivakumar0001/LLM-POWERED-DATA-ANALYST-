import streamlit as st
import os
from datetime import datetime

# ── helpers ────────────────────────────────────────────────────────────────────

def _section(title, icon="⚙️"):
    st.markdown(f"""
    <div style='display:flex;align-items:center;gap:.6rem;margin:1.2rem 0 .6rem'>
      <span style='font-size:1.2rem'>{icon}</span>
      <span style='font-size:1rem;font-weight:700;color:rgba(241,245,249,0.9)'>{title}</span>
    </div>
    <div style='height:1px;background:linear-gradient(90deg,rgba(99,102,241,0.4),transparent);margin-bottom:.8rem'></div>
    """, unsafe_allow_html=True)

def _save_env_key(key: str, value: str):
    env_path = ".env"
    try:
        lines = []
        written = False
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        new_lines = []
        for line in lines:
            if line.startswith(key + "="):
                new_lines.append(f"{key}={value}\n")
                written = True
            else:
                new_lines.append(line)
        if not written:
            new_lines.append(f"{key}={value}\n")
        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
        return True
    except Exception:
        return False


# ── Tab 1: API & Models ────────────────────────────────────────────────────────

def _api_settings():
    st.markdown("### 🔑 API & Model Configuration")

    _section("OpenAI API Key", "🔑")
    current_key = st.session_state.get("openai_api_key", "")
    api_key = st.text_input("API Key", value=current_key, type="password",
                             placeholder="sk-...", label_visibility="collapsed")

    c1, c2 = st.columns(2)
    if c1.button("💾 Save Key", use_container_width=True, type="primary"):
        if api_key.strip():
            st.session_state.openai_api_key = api_key.strip()
            st.session_state.pop("resolved_model", None)
            st.session_state.pop("selected_model", None)
            _save_env_key("OPENAI_API_KEY", api_key.strip())
            st.success("✅ API key saved.")
        else:
            st.error("Enter a valid key.")

    if c2.button("🧪 Test Connection", use_container_width=True):
        key = st.session_state.get("openai_api_key", "")
        if not key:
            st.warning("Set your API key first.")
        else:
            with st.spinner("Testing..."):
                try:
                    from openai import OpenAI
                    client = OpenAI(api_key=key)
                    models = client.models.list()
                    st.success(f"✅ Connected — {len(list(models.data))} models available.")
                except Exception as e:
                    st.error(f"❌ Connection failed: {e}")

    if current_key:
        st.markdown("""<div style='background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.25);border-radius:8px;
            padding:.6rem 1rem;font-size:.82rem;color:#6ee7b7;margin-top:.4rem'>
            API key is configured</div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div style='background:rgba(245,158,11,0.1);border:1px solid rgba(245,158,11,0.25);border-radius:8px;
            padding:.6rem 1rem;font-size:.82rem;color:#fde68a;margin-top:.4rem'>
            No API key — AI Chat features disabled</div>""", unsafe_allow_html=True)

    _section("Model Selection", "🤖")
    col1, col2 = st.columns([3, 1])
    model_input = col1.text_input("Model name (blank = auto-detect)",
                                   value=st.session_state.get("selected_model", ""),
                                   placeholder="gpt-4o, gpt-4, gpt-3.5-turbo",
                                   label_visibility="collapsed")
    if col2.button("🔍 Detect", use_container_width=True):
        if st.session_state.get("openai_api_key"):
            try:
                from openai import OpenAI
                from ai_agent.model_resolver import resolve_model, get_available_models
                client = OpenAI(api_key=st.session_state.openai_api_key)
                st.session_state.pop("resolved_model", None)
                detected = resolve_model(client)
                st.session_state.selected_model = detected
                available = get_available_models(client)
                chat_models = sorted([m for m in available if "gpt" in m and "instruct" not in m])
                st.success(f"✅ Best model: **{detected}**")
                if chat_models:
                    st.caption(f"Available: {', '.join(chat_models[:6])}")
            except Exception as e:
                st.error(f"Detection failed: {e}")
        else:
            st.warning("Set API key first.")

    c3, c4 = st.columns(2)
    if c3.button("💾 Save Model", use_container_width=True):
        if model_input.strip():
            st.session_state.selected_model = model_input.strip()
            st.session_state.pop("resolved_model", None)
            st.success(f"✅ Model set to: {model_input.strip()}")
        else:
            st.session_state.pop("selected_model", None)
            st.session_state.pop("resolved_model", None)
            st.success("✅ Will auto-detect on next request.")

    if c4.button("🔄 Clear Cache", use_container_width=True):
        st.session_state.pop("resolved_model", None)
        st.session_state.pop("selected_model", None)
        st.success("Model cache cleared.")

    current_model = (st.session_state.get("selected_model")
                     or st.session_state.get("resolved_model") or "auto-detect")
    st.info(f"Active model: **{current_model}**")


# ── Tab 2: Appearance ──────────────────────────────────────────────────────────

def _appearance():
    st.markdown("### 🎨 Appearance & Theme")

    mode = st.session_state.get("display_mode", "Light")

    c1, c2 = st.columns(2)
    with c1:
        light_selected = mode == "Light"
        st.markdown(f"""
        <div style='border:{"3px solid #6366f1" if light_selected else "1px solid rgba(255,255,255,0.15)"};
            border-radius:16px;padding:1.5rem;text-align:center;
            background:{"rgba(99,102,241,0.15)" if light_selected else "rgba(255,255,255,0.05)"};
            backdrop-filter:blur(10px);margin-bottom:.5rem'>
          <div style='font-size:2.5rem'>☀️</div>
          <div style='font-weight:700;font-size:1rem;margin-top:.4rem;color:#f1f5f9'>Light Mode</div>
          <div style='font-size:.78rem;color:rgba(241,245,249,0.5);margin-top:.2rem'>
            Clean background, ideal for daytime use</div>
          {"<div style='font-size:.72rem;color:#6ee7b7;font-weight:700;margin-top:.4rem'>✓ Active</div>" if light_selected else ""}
        </div>""", unsafe_allow_html=True)
        if st.button("☀️ Use Light Mode", use_container_width=True,
                     type="primary" if light_selected else "secondary", key="btn_light"):
            st.session_state.display_mode = "Light"
            st.session_state.pop("css_injected", None)
            st.success("Light mode active.")
            st.rerun()

    with c2:
        dark_selected = mode == "Dark"
        st.markdown(f"""
        <div style='border:{"3px solid #6366f1" if dark_selected else "1px solid rgba(255,255,255,0.15)"};
            border-radius:16px;padding:1.5rem;text-align:center;
            background:{"rgba(99,102,241,0.15)" if dark_selected else "rgba(255,255,255,0.05)"};
            backdrop-filter:blur(10px);margin-bottom:.5rem'>
          <div style='font-size:2.5rem'>🌙</div>
          <div style='font-weight:700;font-size:1rem;margin-top:.4rem;color:#f1f5f9'>Dark Mode</div>
          <div style='font-size:.78rem;color:rgba(241,245,249,0.5);margin-top:.2rem'>
            Deeper dark, easier on the eyes at night</div>
          {"<div style='font-size:.72rem;color:#6ee7b7;font-weight:700;margin-top:.4rem'>✓ Active</div>" if dark_selected else ""}
        </div>""", unsafe_allow_html=True)
        if st.button("🌙 Use Dark Mode", use_container_width=True,
                     type="primary" if dark_selected else "secondary", key="btn_dark"):
            st.session_state.display_mode = "Dark"
            st.session_state.pop("css_injected", None)
            st.success("Dark mode active.")
            st.rerun()

    # Global CSS already handles dark theme — no extra injection needed


# ── Tab 3: Data Preferences ────────────────────────────────────────────────────

def _data_prefs():
    st.markdown("### 📊 Data & Display Preferences")

    _section("Table Display", "📋")
    c1, c2 = st.columns(2)
    max_rows = c1.slider("Max rows in tables", 10, 500, st.session_state.get("pref_max_rows", 50), 10)
    max_cols = c2.slider("Max columns to display", 5, 50, st.session_state.get("pref_max_cols", 20), 5)

    c3, c4 = st.columns(2)
    float_decimals = c3.slider("Decimal places", 0, 8, st.session_state.get("pref_decimals", 3))
    date_format = c4.selectbox("Date format",
                                ["YYYY-MM-DD", "DD/MM/YYYY", "MM/DD/YYYY", "DD MMM YYYY"],
                                index=["YYYY-MM-DD","DD/MM/YYYY","MM/DD/YYYY","DD MMM YYYY"]
                                .index(st.session_state.get("pref_date_fmt", "YYYY-MM-DD")))

    _section("Chart Defaults", "📈")
    c5, c6 = st.columns(2)
    default_chart = c5.selectbox("Default chart type",
                                  ["Bar", "Line", "Scatter", "Histogram", "Box"],
                                  index=["Bar","Line","Scatter","Histogram","Box"]
                                  .index(st.session_state.get("pref_chart", "Bar")))
    chart_height = c6.slider("Default chart height (px)", 250, 800,
                              st.session_state.get("pref_chart_height", 400), 50)

    default_template = st.selectbox("Default chart theme",
                                     ["plotly", "plotly_dark", "ggplot2", "seaborn", "simple_white"],
                                     index=["plotly","plotly_dark","ggplot2","seaborn","simple_white"]
                                     .index(st.session_state.get("pref_chart_template", "plotly")))

    _section("Data Processing", "⚙️")
    c7, c8 = st.columns(2)
    auto_clean = c7.checkbox("Auto-clean on upload", st.session_state.get("pref_auto_clean", False))
    auto_detect_types = c8.checkbox("Auto-detect column types", st.session_state.get("pref_auto_types", True))

    c9, c10 = st.columns(2)
    sample_size = c9.slider("Sample size for large datasets (rows)", 1000, 100000,
                             st.session_state.get("pref_sample_size", 10000), 1000)
    large_threshold = c10.slider("Large dataset threshold (rows)", 1000, 50000,
                                  st.session_state.get("pref_large_threshold", 5000), 500)

    if st.button("💾 Save Data Preferences", use_container_width=True, type="primary"):
        st.session_state.pref_max_rows = max_rows
        st.session_state.pref_max_cols = max_cols
        st.session_state.pref_decimals = float_decimals
        st.session_state.pref_date_fmt = date_format
        st.session_state.pref_chart = default_chart
        st.session_state.pref_chart_height = chart_height
        st.session_state.pref_chart_template = default_template
        st.session_state.pref_auto_clean = auto_clean
        st.session_state.pref_auto_types = auto_detect_types
        st.session_state.pref_sample_size = sample_size
        st.session_state.pref_large_threshold = large_threshold
        st.success("✅ Data preferences saved.")


# ── Tab 4: Notifications ───────────────────────────────────────────────────────

def _notifications():
    st.markdown("### 🔔 Notification Preferences")

    _section("In-App Notifications", "🔔")
    c1, c2 = st.columns(2)
    notif_upload = c1.checkbox("Dataset upload complete", st.session_state.get("notif_upload", True))
    notif_ai = c2.checkbox("AI analysis complete", st.session_state.get("notif_ai", True))
    c3, c4 = st.columns(2)
    notif_export = c3.checkbox("Export ready", st.session_state.get("notif_export", True))
    notif_error = c4.checkbox("Error alerts", st.session_state.get("notif_error", True))
    c5, c6 = st.columns(2)
    notif_automl = c5.checkbox("AutoML training complete", st.session_state.get("notif_automl", True))
    notif_report = c6.checkbox("Scheduled report generated", st.session_state.get("notif_report", False))

    _section("Email / SMTP Configuration", "📧")
    st.markdown("""<div style='background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.2);
        border-radius:10px;padding:.8rem 1rem;font-size:.82rem;color:rgba(241,245,249,0.7);margin-bottom:.8rem'>
        Configure SMTP to receive email alerts when users login, register, or logout.</div>""",
        unsafe_allow_html=True)

    import os
    from dotenv import load_dotenv
    load_dotenv(override=True)

    c1, c2 = st.columns(2)
    smtp_host = c1.text_input("SMTP Host", value=os.getenv("SMTP_HOST","smtp.gmail.com"), placeholder="smtp.gmail.com")
    smtp_port = c2.text_input("SMTP Port", value=os.getenv("SMTP_PORT","587"), placeholder="587")
    c3, c4 = st.columns(2)
    smtp_user = c3.text_input("SMTP Username (sender email)", value=os.getenv("SMTP_USER",""), placeholder="you@gmail.com")
    smtp_pass = c4.text_input("SMTP Password / App Password", value=os.getenv("SMTP_PASSWORD",""), type="password", placeholder="Gmail App Password")
    admin_email = st.text_input("Admin Email (receives alerts)", value=os.getenv("ADMIN_EMAIL",""), placeholder="admin@yourdomain.com")
    enabled = st.checkbox("Enable email alerts", value=os.getenv("ALERT_EMAIL_ENABLED","false").lower()=="true")

    c_save, c_test = st.columns(2)
    if c_save.button("💾 Save SMTP Settings", use_container_width=True, type="primary"):
        _save_env_key("SMTP_HOST", smtp_host)
        _save_env_key("SMTP_PORT", smtp_port)
        _save_env_key("SMTP_USER", smtp_user)
        _save_env_key("SMTP_PASSWORD", smtp_pass)
        _save_env_key("ADMIN_EMAIL", admin_email)
        _save_env_key("ALERT_EMAIL_ENABLED", "true" if enabled else "false")
        st.success("✅ SMTP settings saved. Restart app to apply.")

    if c_test.button("🧪 Send Test Email", use_container_width=True):
        if not all([smtp_user, smtp_pass, admin_email]):
            st.error("Fill in SMTP credentials first.")
        else:
            with st.spinner("Sending test email..."):
                try:
                    import smtplib
                    from email.mime.text import MIMEText
                    msg = MIMEText("This is a test email from AI Data Analyst Platform.", "plain")
                    msg["Subject"] = "[Test] SMTP Configuration Working"
                    msg["From"] = smtp_user
                    msg["To"] = admin_email
                    with smtplib.SMTP(smtp_host, int(smtp_port), timeout=10) as server:
                        server.ehlo(); server.starttls(); server.ehlo()
                        server.login(smtp_user, smtp_pass)
                        server.sendmail(smtp_user, admin_email, msg.as_string())
                    st.success(f"✅ Test email sent to {admin_email}!")
                except Exception as e:
                    st.error(f"❌ Failed: {e}")

    _section("Notification Sound", "🔊")
    sound = st.selectbox("Sound on notification",
                          ["None", "Subtle chime", "Pop", "Success bell"],
                          index=["None","Subtle chime","Pop","Success bell"]
                          .index(st.session_state.get("notif_sound", "None")))

    # Preview sound button
    sound_urls = {
        "Subtle chime": "https://www.soundjay.com/buttons/sounds/button-09.mp3",
        "Pop":          "https://www.soundjay.com/buttons/sounds/button-10.mp3",
        "Success bell": "https://www.soundjay.com/buttons/sounds/button-30.mp3",
    }
    if sound != "None" and st.button(f"▶ Preview '{sound}'", use_container_width=False):
        url = sound_urls.get(sound, "")
        if url:
            st.markdown(f"""<audio autoplay><source src="{url}" type="audio/mpeg"></audio>""",
                        unsafe_allow_html=True)

    if st.button("💾 Save Notification Settings", use_container_width=True, type="primary"):
        st.session_state.notif_upload = notif_upload
        st.session_state.notif_ai = notif_ai
        st.session_state.notif_export = notif_export
        st.session_state.notif_error = notif_error
        st.session_state.notif_automl = notif_automl
        st.session_state.notif_report = notif_report
        st.session_state.notif_sound = sound
        # Play sound on save if configured
        if sound != "None":
            url = sound_urls.get(sound, "")
            if url:
                st.markdown(f"""<audio autoplay><source src="{url}" type="audio/mpeg"></audio>""",
                            unsafe_allow_html=True)
        st.success("✅ Notification preferences saved.")


# ── Tab 5: Security ────────────────────────────────────────────────────────────

def _security():
    st.markdown("### 🛡️ Security Settings")

    user = st.session_state.get("current_user", {})
    user_id = user.get("id")

    _section("Change Password", "🔒")
    with st.form("change_pw_form"):
        current_pw = st.text_input("Current password", type="password")
        c1, c2 = st.columns(2)
        new_pw = c1.text_input("New password", type="password", placeholder="Min 6 chars")
        confirm_pw = c2.text_input("Confirm new password", type="password")
        submitted = st.form_submit_button("🔒 Update Password", use_container_width=True, type="primary")

    if submitted:
        if not current_pw or not new_pw:
            st.error("Fill in all fields.")
        elif new_pw != confirm_pw:
            st.error("Passwords don't match.")
        elif len(new_pw) < 6:
            st.error("Password must be at least 6 characters.")
        else:
            try:
                from app_platform.auth.password_hash import verify_password
                from app_platform.user.user_service import change_password, get_user_by_id
                db_user = get_user_by_id(user_id) if user_id else None
                if db_user and verify_password(current_pw, db_user.get("password_hash", "")):
                    ok, msg = change_password(user_id, new_pw)
                    if ok:
                        st.success("✅ Password updated successfully.")
                    else:
                        st.error(msg)
                else:
                    st.error("❌ Current password is incorrect.")
            except Exception as e:
                st.error(f"Error: {e}")

    _section("Session Management", "🔐")
    st.markdown(f"""
    <div style='background:rgba(99,102,241,0.08);border-radius:10px;padding:1rem 1.2rem;
        border:1px solid rgba(99,102,241,0.2);font-size:.85rem'>
      <div style='display:flex;justify-content:space-between;align-items:center'>
        <div>
          <div style='font-weight:600;color:#f1f5f9'>Current Session</div>
          <div style='color:rgba(241,245,249,0.5);font-size:.78rem;margin-top:.2rem'>
            Logged in as <b>{user.get("email","—")}</b> · Role: {user.get("role","user").upper()}
          </div>
        </div>
        <span style='background:rgba(16,185,129,0.15);color:#6ee7b7;border:1px solid rgba(16,185,129,0.3);
            border-radius:20px;padding:.2rem .7rem;font-size:.72rem;font-weight:700'>● Active</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    session_timeout = c1.selectbox("Session timeout",
                                    ["1 hour", "4 hours", "8 hours (default)", "24 hours", "Never"],
                                    index=2)
    if c2.button("🚪 Sign Out All Devices", use_container_width=True):
        from app_platform.user.session_manager import logout
        logout()
        st.rerun()

    _section("Two-Factor Authentication", "🔐")
    try:
        import pyotp, qrcode, io, base64
        from database.db_connection import get_conn as _get_conn

        db_user = _get_conn().execute("SELECT totp_secret, totp_enabled FROM users WHERE id=?", (user_id,)).fetchone()
        totp_enabled = bool(db_user["totp_enabled"]) if db_user else False
        totp_secret  = db_user["totp_secret"] if db_user else ""

        if totp_enabled:
            st.markdown("""
            <div style='background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.3);
                border-radius:10px;padding:1rem 1.2rem;display:flex;align-items:center;gap:.8rem'>
              <span style='font-size:1.4rem'>✅</span>
              <div>
                <div style='font-weight:700;color:#6ee7b7'>2FA is Active</div>
                <div style='font-size:.8rem;color:rgba(241,245,249,0.5);margin-top:.2rem'>
                  Your account is protected with Google Authenticator TOTP.</div>
              </div>
            </div>""", unsafe_allow_html=True)
            if st.button("🔓 Disable 2FA", use_container_width=True):
                _get_conn().execute("UPDATE users SET totp_enabled=0, totp_secret='' WHERE id=?", (user_id,))
                _get_conn().commit()
                st.success("2FA disabled.")
                st.rerun()
        else:
            st.markdown("""
            <div style='background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);
                border-radius:10px;padding:.8rem 1.2rem;font-size:.82rem;color:rgba(253,230,138,0.8);margin-bottom:.8rem'>
              2FA is not enabled. Scan the QR code with Google Authenticator to set it up.
            </div>""", unsafe_allow_html=True)

            if st.button("🔐 Setup 2FA", use_container_width=True, type="primary"):
                new_secret = pyotp.random_base32()
                st.session_state["_2fa_setup_secret"] = new_secret

            setup_secret = st.session_state.get("_2fa_setup_secret", "")
            if setup_secret:
                totp_uri = pyotp.totp.TOTP(setup_secret).provisioning_uri(
                    name=user.get("email","user"),
                    issuer_name="AI Data Analyst"
                )
                # Generate QR code
                qr = qrcode.make(totp_uri)
                buf = io.BytesIO()
                qr.save(buf, format="PNG")
                b64 = base64.b64encode(buf.getvalue()).decode()
                st.markdown(f"""
                <div style='text-align:center;padding:1rem'>
                  <img src="data:image/png;base64,{b64}" width="200"
                       style='border-radius:12px;border:2px solid rgba(99,102,241,0.4)'>
                  <div style='margin-top:.8rem;font-size:.8rem;color:rgba(241,245,249,0.5)'>
                    Scan with Google Authenticator</div>
                  <div style='font-family:monospace;font-size:.75rem;color:#a5b4fc;
                      background:rgba(99,102,241,0.1);border-radius:8px;padding:.4rem .8rem;
                      margin-top:.5rem;display:inline-block'>
                    Manual key: {setup_secret}</div>
                </div>""", unsafe_allow_html=True)

                with st.form("verify_2fa_form"):
                    code = st.text_input("Enter the 6-digit code from your app to confirm", placeholder="123456", max_chars=6)
                    verify_btn = st.form_submit_button("✅ Verify & Enable 2FA", use_container_width=True, type="primary")

                if verify_btn:
                    totp = pyotp.TOTP(setup_secret)
                    if totp.verify(code.strip()):
                        _get_conn().execute(
                            "UPDATE users SET totp_secret=?, totp_enabled=1 WHERE id=?",
                            (setup_secret, user_id)
                        )
                        _get_conn().commit()
                        st.session_state.pop("_2fa_setup_secret", None)
                        st.success("✅ 2FA enabled successfully!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid code. Please try again.")
    except ImportError:
        st.warning("Install pyotp and qrcode: `pip install pyotp qrcode[pil]`")
    except Exception as e:
        st.error(f"2FA error: {e}")

    _section("Login Activity", "📋")
    try:
        from app_platform.tracking.activity_logger import get_recent_activity
        if user_id:
            activities = get_recent_activity(user_id, limit=5)
            if activities:
                for a in activities:
                    st.markdown(f"""
                    <div style='display:flex;justify-content:space-between;align-items:center;
                        padding:.5rem .8rem;border-bottom:1px solid rgba(255,255,255,0.07);font-size:.82rem'>
                      <span style='color:rgba(241,245,249,0.85)'>🔹 {a.get("action","—")}</span>
                      <span style='color:rgba(241,245,249,0.45)'>{a.get("created_at","")[:16]}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No recent activity.")
    except Exception as ex:
        st.info(f"Activity log unavailable: {ex}")


# ── Tab 6: Danger Zone ─────────────────────────────────────────────────────────

def _danger_zone():
    st.markdown("### ⚠️ Danger Zone")

    st.markdown("""
    <div style='background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.25);border-radius:12px;
        padding:1rem 1.5rem;margin-bottom:1rem'>
      <div style='font-weight:700;color:#fca5a5;margin-bottom:.3rem'>Warning — Irreversible Actions</div>
      <div style='font-size:.85rem;color:rgba(252,165,165,0.6)'>
        These actions cannot be undone. Please proceed with caution.
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Clear session data
    with st.expander("🗑️ Clear Session Data"):
        st.markdown("Clears all uploaded datasets, chat history, and cached results from this session.")
        if st.button("🗑️ Clear All Session Data", type="primary", use_container_width=True):
            keys_to_clear = ["df", "df_original", "chat_history", "filters_applied",
                             "stream_data", "story_step", "scheduled_reports"]
            for k in keys_to_clear:
                st.session_state.pop(k, None)
            st.success("✅ Session data cleared.")

    # Reset preferences
    with st.expander("🔄 Reset All Preferences"):
        st.markdown("Resets all appearance, data, and notification preferences to defaults.")
        if st.button("🔄 Reset to Defaults", use_container_width=True):
            pref_keys = [k for k in st.session_state.keys()
                         if k.startswith("pref_") or k.startswith("notif_")
                         or k.startswith("ui_")]
            for k in pref_keys:
                st.session_state.pop(k, None)
            st.success("✅ All preferences reset to defaults.")

    # Delete account
    with st.expander("❌ Delete Account"):
        st.markdown("""
        <div style='background:rgba(239,68,68,0.08);border-radius:8px;padding:.8rem 1rem;
            font-size:.85rem;color:rgba(252,165,165,0.7);margin-bottom:.8rem;
            border:1px solid rgba(239,68,68,0.2)'>
          Permanently deletes your account and all associated data. This cannot be undone.
        </div>
        """, unsafe_allow_html=True)
        user = st.session_state.get("current_user", {})
        confirm_email = st.text_input("Type your email to confirm",
                                       placeholder=user.get("email", "your@email.com"))
        if st.button("❌ Delete My Account", type="primary", use_container_width=True):
            if confirm_email == user.get("email", ""):
                try:
                    from database.db_connection import get_conn
                    user_id = user.get("id")
                    if user_id:
                        conn = get_conn()
                        conn.execute("DELETE FROM users WHERE id=?", (user_id,))
                        conn.commit()
                    from app_platform.user.session_manager import logout
                    logout()
                    st.success("Account deleted. Redirecting...")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.error("Email doesn't match. Account not deleted.")


# ── Main entry ─────────────────────────────────────────────────────────────────

def run():
    st.markdown("## ⚙️ Settings")

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🔑 API & Models",
        "🎨 Appearance",
        "📊 Data Preferences",
        "🔔 Notifications",
        "🛡️ Security",
        "⚠️ Danger Zone",
    ])

    with tab1: _api_settings()
    with tab2: _appearance()
    with tab3: _data_prefs()
    with tab4: _notifications()
    with tab5: _security()
    with tab6: _danger_zone()
