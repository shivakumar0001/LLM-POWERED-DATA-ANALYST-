import streamlit as st
import pandas as pd
from app_platform.user.user_service import update_user_profile, change_password, get_user_stats
from app_platform.security.api_keys import generate_api_key, get_user_api_keys, revoke_api_key
from app_platform.notifications.notification_service import get_notifications, mark_all_read, unread_count
from app_platform.feedback.feedback_service import submit_feedback
from app_platform.tracking.activity_logger import get_recent_activity, log_activity


def show():
    user = st.session_state.get("current_user", {})
    if not user:
        st.error("Not logged in."); return

    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#0f0c29,#302b63);border-radius:14px;
        padding:1.2rem 2rem;color:white;margin-bottom:1.2rem;display:flex;
        align-items:center;gap:1.5rem'>
      <div style='width:52px;height:52px;background:linear-gradient(135deg,#6366f1,#a855f7);
          border-radius:50%;display:flex;align-items:center;justify-content:center;
          font-size:1.5rem;font-weight:800;flex-shrink:0'>
        {user.get("name","?")[0].upper()}
      </div>
      <div>
        <div style='font-size:1.3rem;font-weight:800'>{user.get("name","")}</div>
        <div style='opacity:.6;font-size:.85rem'>{user.get("email","")} · 
          <span style='background:rgba(99,102,241,0.3);border-radius:20px;padding:.1rem .6rem;font-size:.75rem'>
            {user.get("role","user").upper()}
          </span>
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

    stats = get_user_stats(user["id"])
    c1, c2, c3, c4 = st.columns(4)
    for col, label, val, color in [
        (c1, "Total Actions", stats["total_actions"], "#6366f1"),
        (c2, "Datasets", stats["datasets_uploaded"], "#10b981"),
        (c3, "AI Queries", stats["ai_queries"], "#f59e0b"),
        (c4, "Reports", stats["reports_generated"], "#8b5cf6"),
    ]:
        col.markdown(f"""
        <div style='background:rgba(255,255,255,0.06);backdrop-filter:blur(20px);
            border-radius:12px;padding:.9rem 1.1rem;
            border:1px solid rgba(255,255,255,0.1);border-left:4px solid {color}'>
          <div style='font-size:.7rem;color:rgba(241,245,249,0.5);font-weight:600;text-transform:uppercase'>{label}</div>
          <div style='font-size:1.6rem;font-weight:800;color:#f1f5f9'>{val}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["👤 Profile", "🔐 Security / 2FA", "🔔 Notifications", "🔑 API Keys", "📋 Activity", "💬 Feedback"])

    # ── Profile ──
    with tab1:
        with st.form("profile_form"):
            new_name = st.text_input("Display Name", value=user.get("name", ""))
            submitted = st.form_submit_button("💾 Save Profile", use_container_width=True)
        if submitted:
            update_user_profile(user["id"], name=new_name)
            st.session_state["current_user"]["name"] = new_name
            st.success("Profile updated!")

        st.markdown("---")
        st.markdown("#### 🔒 Change Password")
        with st.form("pw_form"):
            new_pw = st.text_input("New Password", type="password")
            new_pw2 = st.text_input("Confirm Password", type="password")
            pw_submit = st.form_submit_button("Update Password", use_container_width=True)
        if pw_submit:
            if new_pw != new_pw2:
                st.error("Passwords don't match.")
            else:
                ok, msg = change_password(user["id"], new_pw)
                (st.success if ok else st.error)(msg)
                if ok:
                    log_activity(user["id"], "password_change", "Password updated")

    # ── Security / 2FA ──
    with tab2:
        from app_platform.auth.totp_service import (
            generate_totp_secret, get_totp_uri, verify_totp,
            enable_totp, disable_totp, get_totp_status
        )
        totp_status = get_totp_status(user["id"])
        st.markdown("### 🔐 Two-Factor Authentication (2FA)")

        if totp_status["enabled"]:
            st.markdown("""
            <div style='background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.3);
                border-radius:12px;padding:1rem 1.3rem;margin-bottom:1rem;
                display:flex;align-items:center;gap:.8rem'>
              <span style='font-size:1.5rem'>✅</span>
              <div>
                <div style='font-weight:700;color:#6ee7b7'>2FA is ENABLED</div>
                <div style='color:rgba(255,255,255,0.5);font-size:.82rem;margin-top:.2rem'>
                  Your account is protected with TOTP authentication.</div>
              </div>
            </div>""", unsafe_allow_html=True)
            with st.form("disable_2fa_form"):
                code_d = st.text_input("Enter your current 2FA code to disable", placeholder="000000", max_chars=6)
                disable_btn = st.form_submit_button("🔓 Disable 2FA", use_container_width=True)
            if disable_btn:
                if verify_totp(totp_status["secret"], code_d):
                    disable_totp(user["id"])
                    log_activity(user["id"], "2fa_disabled", "2FA disabled")
                    st.success("2FA has been disabled.")
                    st.rerun()
                else:
                    st.error("Invalid code. 2FA not disabled.")
        else:
            st.markdown("""
            <div style='background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);
                border-radius:12px;padding:1rem 1.3rem;margin-bottom:1rem;
                display:flex;align-items:center;gap:.8rem'>
              <span style='font-size:1.5rem'>⚠️</span>
              <div>
                <div style='font-weight:700;color:#fde68a'>2FA is DISABLED</div>
                <div style='color:rgba(255,255,255,0.5);font-size:.82rem;margin-top:.2rem'>
                  Enable 2FA to add an extra layer of security to your account.</div>
              </div>
            </div>""", unsafe_allow_html=True)

            if st.button("🔐 Set Up 2FA", use_container_width=True, type="primary"):
                secret = generate_totp_secret()
                st.session_state["_2fa_setup_secret"] = secret

            setup_secret = st.session_state.get("_2fa_setup_secret")
            if setup_secret:
                uri = get_totp_uri(setup_secret, user.get("email", ""), "AI Data Analyst")
                st.markdown("#### Step 1 — Scan QR Code")
                st.markdown("""
                <div style='background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.2);
                    border-radius:10px;padding:1rem;margin:.5rem 0;font-size:.85rem;color:rgba(255,255,255,0.7)'>
                  Open <b>Google Authenticator</b>, <b>Authy</b>, or any TOTP app and scan the QR code below,
                  or manually enter the secret key.
                </div>""", unsafe_allow_html=True)
                # Show QR code if qrcode library available
                try:
                    import qrcode, io
                    from PIL import Image
                    qr = qrcode.make(uri)
                    buf = io.BytesIO()
                    qr.save(buf, format="PNG")
                    st.image(buf.getvalue(), width=220)
                except Exception:
                    pass
                st.markdown("**Or enter this secret manually:**")
                st.code(setup_secret)
                st.markdown("#### Step 2 — Verify Code")
                with st.form("enable_2fa_form"):
                    code_v = st.text_input("Enter the 6-digit code from your app", placeholder="000000", max_chars=6)
                    enable_btn = st.form_submit_button("✅ Enable 2FA", use_container_width=True, type="primary")
                if enable_btn:
                    if verify_totp(setup_secret, code_v):
                        enable_totp(user["id"], setup_secret)
                        del st.session_state["_2fa_setup_secret"]
                        log_activity(user["id"], "2fa_enabled", "2FA enabled")
                        st.success("🎉 2FA enabled successfully! Your account is now more secure.")
                        st.rerun()
                    else:
                        st.error("❌ Invalid code. Please try again.")

    # ── Notifications ──
    with tab3:
        unread = unread_count(user["id"])
        c1, c2 = st.columns([3, 1])
        c1.markdown(f"### 🔔 Notifications {'🔴' if unread else ''}")
        if unread and c2.button("Mark all read"):
            mark_all_read(user["id"]); st.rerun()
        notifs = get_notifications(user["id"])
        if notifs:
            for n in notifs:
                color = {"info": "#6366f1", "success": "#10b981", "warning": "#f59e0b", "error": "#ef4444"}.get(n["type"], "#6366f1")
                read_style = "opacity:.5" if n["read"] else ""
                st.markdown(f"""
                <div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(10px);
                    border-left:4px solid {color};border-radius:8px;
                    border:1px solid rgba(255,255,255,0.08);
                    padding:.7rem 1rem;margin:.3rem 0;{read_style}'>
                  <div style='font-size:.85rem;color:#f1f5f9'>{n["message"]}</div>
                  <div style='font-size:.72rem;color:rgba(241,245,249,0.4);margin-top:.2rem'>{n["created_at"][:16]}</div>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No notifications yet.")

    # ── API Keys ──
    with tab4:
        st.markdown("### 🔑 API Keys")
        with st.form("api_key_form"):
            key_name = st.text_input("Key name", placeholder="e.g. My App")
            gen = st.form_submit_button("Generate Key", use_container_width=True, type="primary")
        if gen and key_name:
            new_key = generate_api_key(user["id"], key_name)
            st.success(f"Key generated:")
            st.code(new_key)
            log_activity(user["id"], "api_key_created", f"Key: {key_name}")

        keys = get_user_api_keys(user["id"])
        if keys:
            for k in keys:
                status = "✅ Active" if k["is_active"] else "🚫 Revoked"
                c1, c2 = st.columns([4, 1])
                c1.markdown(f"""
                <div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(10px);
                    border-radius:8px;padding:.7rem 1rem;
                    border:1px solid rgba(255,255,255,0.1);margin:.3rem 0'>
                  <div style='font-weight:600;font-size:.9rem;color:#f1f5f9'>{k["name"]} <span style='color:rgba(241,245,249,0.5);font-size:.8rem'>{status}</span></div>
                  <div style='font-family:monospace;font-size:.78rem;color:rgba(241,245,249,0.45);margin-top:.2rem'>{k["api_key"][:20]}...</div>
                  <div style='font-size:.72rem;color:rgba(241,245,249,0.3)'>Created: {k["created_at"][:10]}</div>
                </div>""", unsafe_allow_html=True)
                if k["is_active"] and c2.button("Revoke", key=f"rev_{k['id']}"):
                    revoke_api_key(k["id"], user["id"]); st.rerun()
        else:
            st.info("No API keys yet.")

    # ── Activity ──
    with tab5:
        st.markdown("### 📋 My Activity")
        activity = get_recent_activity(user["id"], limit=30)
        if activity:
            df = pd.DataFrame(activity)[["action", "detail", "created_at"]]
            df["created_at"] = df["created_at"].str[:19]
            st.dataframe(df, use_container_width=True, height=350)
        else:
            st.info("No activity recorded yet.")

    # ── Feedback ──
    with tab6:
        st.markdown("### 💬 Submit Feedback")
        with st.form("feedback_form"):
            rating = st.slider("Rating", 1, 5, 5)
            message = st.text_area("Your feedback", placeholder="Tell us what you think...")
            fb_submit = st.form_submit_button("Submit Feedback", use_container_width=True, type="primary")
        if fb_submit and message:
            submit_feedback(user["id"], message, rating)
            st.success("Thank you for your feedback! ⭐")
            log_activity(user["id"], "feedback_submitted", f"Rating: {rating}")
