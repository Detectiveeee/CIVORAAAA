from datetime import date

import streamlit as st
from dotenv import load_dotenv

from config import (
    APP_NAME, APP_TAGLINE, APP_VERSION, CSS_PATH,
    ISSUE_CATEGORIES, LOCATION_TYPES, REPORT_STATUSES,
    SCENARIO_CATEGORIES, SCENARIO_DIFFICULTIES,
)
from modules.database import init_database, get_connection
from modules.authentication import (
    register_user, authenticate, login_user, logout_user, current_user, is_moderator,
)
from modules.ai_engine import (
    ai_status, answer_civic_question, categorise_report,
    summarise_and_suggest, scan_image, generate_insights,
)
from modules.reporting import (
    create_report, get_user_reports, get_all_reports, update_report_status,
)
from modules.analytics import (
    reports_dataframe, category_chart, location_chart, status_chart, monthly_chart,
)
from modules.scenarios import get_scenarios, record_attempt, seed_scenarios
from modules.scanner import prepare_image
from modules.utilities import save_upload

load_dotenv()
init_database()
seed_scenarios()

st.set_page_config(
    page_title=f"{APP_NAME} — Civic Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

if CSS_PATH.exists():
    st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "landing" not in st.session_state:
    st.session_state.landing = True


def activity_for_user(user_id):
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM user_activity WHERE user_id=? ORDER BY created_at DESC LIMIT 8",
            (user_id,),
        ).fetchall()]


def scenario_stats(user_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS count, COALESCE(SUM(points),0) AS points,"
            "COALESCE(SUM(is_correct),0) AS correct FROM scenario_attempts WHERE user_id=?",
            (user_id,),
        ).fetchone()
        achievements = [dict(r) for r in conn.execute(
            "SELECT * FROM achievements WHERE user_id=? ORDER BY earned_at DESC", (user_id,)
        ).fetchall()]
    return dict(row), achievements


def landing_page():
    st.markdown('<div class="brand">CIVORA</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="hero">
          <div>
            <span class="mode-badge">Civic intelligence for shared spaces</span>
            <h1>Make every public space more considerate.</h1>
            <p>CIVORA helps communities observe concerns, learn responsible behaviour,
            and contribute thoughtful, privacy-conscious civic actions.</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns([1, 1, 1])
    with c1:
        if st.button("Explore CIVORA", use_container_width=True):
            st.session_state.landing = False
    with c2:
        if st.button("Continue to sign in", use_container_width=True):
            st.session_state.landing = False
            st.session_state.auth_tab = "Login"
    with c3:
        st.markdown('<span class="mode-badge">' + ai_status() + '</span>', unsafe_allow_html=True)

    st.markdown("### Designed for thoughtful civic action")
    st.markdown(
        """
        <div class="feature-grid">
          <div class="card"><div class="feature-icon">AI</div><h3>Ask with clarity</h3>
          <p>Get simple guidance on public behaviour in English or Hindi.</p></div>
          <div class="card"><div class="feature-icon">◎</div><h3>Observe responsibly</h3>
          <p>Submit context-rich reports without identifying or accusing people.</p></div>
          <div class="card"><div class="feature-icon">✓</div><h3>Learn by doing</h3>
          <p>Build civic awareness through realistic, interactive scenarios.</p></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### How CIVORA works")
    a, b, c = st.columns(3)
    a.markdown("**1 · Notice**\nObserve shared-space concerns thoughtfully.")
    b.markdown("**2 · Understand**\nUse AI guidance and verify location-specific rules.")
    c.markdown("**3 · Act**\nReport responsibly or improve your own civic habits.")
    st.markdown(
        "<hr><small>CIVORA does not identify individuals, prove wrongdoing, or claim "
        "government escalation unless a real integration exists.</small>",
        unsafe_allow_html=True,
    )


def auth_page():
    st.markdown('<div class="brand">CIVORA</div>', unsafe_allow_html=True)
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown(
            "<div class='card'><h1>Welcome to CIVORA</h1>"
            "<p>Build awareness. Improve shared spaces. Act responsibly.</p>"
            "<span class='mode-badge'>" + ai_status() + "</span></div>",
            unsafe_allow_html=True,
        )
    with right:
        tab_name = st.session_state.pop("auth_tab", "Login")
        login_tab, register_tab = st.tabs(["Login", "Create account"])
        with login_tab:
            with st.form("login_form"):
                email = st.text_input("Email", key="login_email")
                password = st.text_input("Password", type="password", key="login_password")
                submitted = st.form_submit_button("Sign in", use_container_width=True)
            if submitted:
                user = authenticate(email, password)
                if user:
                    login_user(user)
                    st.success("Signed in successfully.")
                    st.rerun()
                else:
                    st.error("The email or password is not correct.")
        with register_tab:
            with st.form("register_form"):
                name = st.text_input("Full name")
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Create account", use_container_width=True)
            if submitted:
                ok, message = register_user(name, email, password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)
    if st.button("← Back to CIVORA"):
        st.session_state.landing = True
        st.rerun()


if not st.session_state.authenticated:
    if st.session_state.landing:
        landing_page()
    else:
        auth_page()
    st.stop()

user = current_user()
with st.sidebar:
    st.markdown('<div class="brand">CIVORA</div>', unsafe_allow_html=True)
    st.caption(APP_TAGLINE)
    st.markdown(f"**{user['name']}**")
    st.markdown('<span class="mode-badge">' + ai_status() + '</span>', unsafe_allow_html=True)
    page = st.radio(
        "Navigation",
        [
            "Dashboard", "AI Civic Assistant", "Report an Issue",
            "AI Rule Scanner", "Civic Scenarios", "Civic Analytics",
            "My Activity", "Profile & Settings",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    if st.button("Sign out", use_container_width=True):
        logout_user()
        st.session_state.landing = False
        st.rerun()


if page == "Dashboard":
    st.title(f"Good to see you, {user['name'].split()[0]}")
    reports = get_user_reports(user["id"])
    stats, achievements = scenario_stats(user["id"])
    under_review = sum(r["status"] in ("Under Review", "Reviewed") for r in reports)
    resolved = sum(r["status"] == "Resolved" for r in reports)
    awareness = min(100, 20 + stats["points"])

    cols = st.columns(5)
    cards = [
        ("Total reports", len(reports)),
        ("Under review", under_review),
        ("Resolved", resolved),
        ("Awareness score", f"{awareness}%"),
        ("Scenario points", stats["points"]),
    ]
    for col, (label, value) in zip(cols, cards):
        col.markdown(f'<div class="metric-card"><strong>{value}</strong><span>{label}</span></div>', unsafe_allow_html=True)

    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("Recent activity")
        activities = activity_for_user(user["id"])
        if activities:
            for item in activities[:5]:
                st.markdown(f"**{item['activity_type']}** · {item['description']}  \n<small>{item['created_at']}</small>", unsafe_allow_html=True)
        else:
            st.info("No activity yet. Submit a report or complete a civic scenario.")
    with right:
        st.subheader("Common concerns")
        df = reports_dataframe()
        if df.empty:
            st.info("No submitted reports yet.")
        else:
            st.plotly_chart(category_chart(df), use_container_width=True)

    st.subheader("AI civic insight")
    df = reports_dataframe()
    aggregate = {
        "total_application_reports": len(df),
        "top_categories": df["category"].value_counts().head(3).to_dict() if not df.empty else {},
        "scenario_points": stats["points"],
    }
    st.markdown('<div class="notice">' + generate_insights(aggregate).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)


elif page == "AI Civic Assistant":
    st.title("AI Civic Assistant")
    st.markdown('<span class="mode-badge">' + ai_status() + '</span>', unsafe_allow_html=True)
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    suggested = [
        "Who should get priority seating?",
        "Is eating permitted inside a metro?",
        "Is filming reels allowed in public transport?",
        "Why should people avoid blocking metro doors?",
        "What should I do if I notice littering?",
    ]
    st.caption("Choose a question or ask your own:")
    cols = st.columns(2)
    for index, question in enumerate(suggested):
        if cols[index % 2].button(question, use_container_width=True):
            answer = answer_civic_question(question)
            st.session_state.chat_history.append(("user", question))
            st.session_state.chat_history.append(("assistant", answer))
    for role, message in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(message)
    prompt = st.chat_input("Ask about civic etiquette...")
    if prompt:
        st.session_state.chat_history.append(("user", prompt))
        with st.spinner("Considering your question..."):
            answer = answer_civic_question(prompt, st.session_state.chat_history)
        st.session_state.chat_history.append(("assistant", answer))
        st.rerun()
    if st.button("Clear conversation"):
        st.session_state.chat_history = []
        st.rerun()
    st.caption("General etiquette guidance is not legal advice. Local rules and penalties require verification from the relevant authority.")


elif page == "Report an Issue":
    st.title("Report an Issue")
    st.markdown('<div class="notice">Reports describe observations, not proof of wrongdoing. Avoid names, faces, addresses, and sensitive details.</div>', unsafe_allow_html=True)
    with st.form("report_form", clear_on_submit=True):
        category = st.selectbox("Issue category", ISSUE_CATEGORIES)
        location_type = st.selectbox("Location type", LOCATION_TYPES)
        location_description = st.text_input("Location description", placeholder="For example: Platform 3 near the south entrance")
        description = st.text_area("Detailed description", height=130)
        uploaded = st.file_uploader("Optional photograph", type=["jpg", "jpeg", "png", "webp"])
        event_time = st.datetime_input("Optional date and time")
        ai_help = st.checkbox("Use AI to suggest category and awareness guidance")
        submitted = st.form_submit_button("Submit observation", use_container_width=True)
    if submitted:
        if len(description.strip()) < 10:
            st.error("Please provide at least a short, specific description.")
        else:
            suggested_category = categorise_report(description) if ai_help else category
            analysis = summarise_and_suggest(description) if ai_help else (
                "Summary: A public-space concern was submitted. "
                "Awareness: Keep the observation neutral and include no identifying information."
            )
            summary = analysis
            awareness = analysis
            image_path = save_upload(uploaded) if uploaded else None
            report_id = create_report(user["id"], {
                "category": suggested_category,
                "location_type": location_type,
                "location_description": location_description.strip(),
                "description": description.strip(),
                "summary": summary,
                "awareness": awareness,
                "image_path": image_path,
                "event_time": event_time.isoformat() if event_time else None,
            })
            st.success(f"Observation #{report_id} submitted successfully.")
            if ai_help:
                st.info(f"Suggested category: **{suggested_category}**")
                st.caption(analysis)

    st.subheader("My submitted reports")
    reports = get_user_reports(user["id"])
    if not reports:
        st.info("You have not submitted any reports.")
    for report in reports:
        with st.expander(f"#{report['id']} · {report['category']} · {report['status']}"):
            st.write(report["description"])
            st.caption(f"{report['location_type']} · {report['location_description'] or 'No location details'}")
            if report["summary"]:
                st.markdown("**AI summary / awareness**")
                st.write(report["summary"])

    if is_moderator(user):
        st.subheader("Moderator review")
        for report in get_all_reports():
            with st.expander(f"#{report['id']} · {report['name']} · {report['status']}"):
                st.write(report["description"])
                new_status = st.selectbox(
                    "Status", REPORT_STATUSES,
                    index=REPORT_STATUSES.index(report["status"]),
                    key=f"status_{report['id']}",
                )
                if st.button("Update status", key=f"update_{report['id']}"):
                    if update_report_status(report["id"], new_status, user["id"]):
                        st.success("Status updated.")
                        st.rerun()


elif page == "AI Rule Scanner":
    st.title("AI Rule Scanner")
    st.markdown('<span class="mode-badge">' + ai_status() + '</span>', unsafe_allow_html=True)
    st.markdown('<div class="notice">Upload a clear sign or notice. Detected text is not an independently verified official regulation.</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Upload a photograph", type=["jpg", "jpeg", "png", "webp"], key="scanner_upload")
    language = st.selectbox("Explanation language", ["English", "Hindi", "English and Hindi"])
    if uploaded:
        image = prepare_image(uploaded)
        a, b = st.columns([1, 1.2])
        with a:
            st.image(image, caption="Uploaded photograph", use_container_width=True)
        with b:
            if st.button("Analyse photograph", use_container_width=True):
                with st.spinner("Reading and explaining the sign..."):
                    st.session_state.scanner_result = scan_image(image, language)
                    st.session_state.scanner_image = image
            if st.session_state.get("scanner_result"):
                result = st.session_state.scanner_result
                st.markdown('<div class="card">' + result.replace("\n", "<br>").replace("DETECTED TEXT", "<h3>Detected text</h3>").replace("SIMPLE EXPLANATION", "<h3>Simple explanation</h3>").replace("IMPORTANT RESTRICTIONS", "<h3>Important restrictions</h3>").replace("VERIFICATION NEEDED", "<h3>Verification needed</h3>") + "</div>", unsafe_allow_html=True)
    st.divider()
    if st.session_state.get("scanner_result"):
        followup = st.text_input("Ask a follow-up about this sign")
        if followup:
            context = f"{st.session_state.scanner_result}\n\nQuestion: {followup}"
            st.info(answer_civic_question(context))


elif page == "Civic Scenarios":
    st.title("Civic Scenarios")
    category = st.selectbox("Category", ["All"] + SCENARIO_CATEGORIES)
    difficulty = st.selectbox("Difficulty", ["All"] + SCENARIO_DIFFICULTIES)
    scenarios = get_scenarios(category, difficulty)
    stats, achievements = scenario_stats(user["id"])
    progress = min(100, int(stats["count"] / max(1, len(scenarios)) * 100)) if scenarios else 0
    a, b, c = st.columns(3)
    a.metric("Completed", stats["count"])
    b.metric("Points", stats["points"])
    c.metric("Correct answers", stats["correct"])
    st.progress(progress)
    st.caption(f"Current view: {progress}% of available scenarios started")

    for scenario in scenarios:
        key = f"scenario_answer_{scenario['id']}"
        with st.expander(f"{scenario['difficulty']} · {scenario['category']}"):
            st.markdown(f"**{scenario['prompt']}**")
            choice = st.radio(
                "Choose the most responsible action",
                range(len(scenario["options"])),
                format_func=lambda i, s=scenario: s["options"][i],
                key=key,
            )
            if st.button("Submit answer", key=f"submit_{scenario['id']}"):
                is_correct = choice == scenario["correct_option"]
                points = 20 if is_correct else 5
                record_attempt(user["id"], scenario["id"], choice, is_correct, points)
                st.session_state[f"result_{scenario['id']}"] = (is_correct, points)
                st.rerun()
            if f"result_{scenario['id']}" in st.session_state:
                is_correct, points = st.session_state[f"result_{scenario['id']}"]
                if is_correct:
                    st.success(f"Appropriate action · +{points} points")
                else:
                    st.warning(f"Consider a safer, more considerate choice · +{points} points")
                st.write(scenario["explanation"])
                st.info(f"**Practical lesson:** {scenario['lesson']}")

    st.subheader("Achievements")
    if achievements:
        for achievement in achievements:
            st.markdown(f"🏅 **{achievement['name']}** — {achievement['description']}")
    else:
        st.info("Complete your first scenario to earn the First Step badge.")


elif page == "Civic Analytics":
    st.title("Civic Analytics")
    st.markdown('<span class="mode-badge">Sample and application data only</span>', unsafe_allow_html=True)
    df = reports_dataframe()
    filter_a, filter_b, filter_c = st.columns(3)
    with filter_a:
        start_date = st.date_input("Start date", value=None)
    with filter_b:
        end_date = st.date_input("End date", value=None)
    with filter_c:
        category_filter = st.selectbox("Category", ["All"] + ISSUE_CATEGORIES)
    filtered = reports_dataframe(
        start_date=start_date if start_date else None,
        end_date=end_date if end_date else None,
        category=category_filter,
    )
    a, b, c, d = st.columns(4)
    resolved_count = int((filtered["status"] == "Resolved").sum()) if not filtered.empty else 0
    a.metric("Total reports", len(filtered))
    b.metric("Categories", filtered["category"].nunique() if not filtered.empty else 0)
    c.metric("Resolved", resolved_count)
    d.metric("Review active", int(filtered["status"].isin(["Under Review", "Reviewed"]).sum()) if not filtered.empty else 0)

    row1, row2 = st.columns(2)
    with row1:
        st.subheader("Reports by concern")
        st.plotly_chart(category_chart(filtered), use_container_width=True)
    with row2:
        st.subheader("Reports by location")
        st.plotly_chart(location_chart(filtered), use_container_width=True)
    row3, row4 = st.columns(2)
    with row3:
        st.subheader("Reports by status")
        st.plotly_chart(status_chart(filtered), use_container_width=True)
    with row4:
        st.subheader("Monthly trend")
        st.plotly_chart(monthly_chart(filtered), use_container_width=True)
    st.subheader("AI analytical insight")
    stats = {
        "report_count": len(filtered),
        "categories": filtered["category"].value_counts().head(5).to_dict() if not filtered.empty else {},
        "statuses": filtered["status"].value_counts().to_dict() if not filtered.empty else {},
    }
    st.markdown('<div class="notice">' + generate_insights(stats).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)


elif page == "My Activity":
    st.title("My Activity")
    reports = get_user_reports(user["id"])
    stats, achievements = scenario_stats(user["id"])
    a, b, c = st.columns(3)
    a.metric("Submitted reports", len(reports))
    b.metric("Scenario attempts", stats["count"])
    c.metric("Civic points", stats["points"])
    left, right = st.columns(2)
    with left:
        st.subheader("Recent reports")
        if reports:
            for report in reports:
                st.markdown(f"**#{report['id']} · {report['category']}**  \nStatus: `{report['status']}`")
        else:
            st.info("No reports submitted.")
    with right:
        st.subheader("Learning progress")
        st.progress(min(100, int(stats["count"] * 20)))
        st.write(f"{stats['correct']} correct answers")
        st.write(f"{stats['points']} points earned")
        for achievement in achievements:
            st.markdown(f"🏅 **{achievement['name']}**")
    st.subheader("Recent activity")
    activities = activity_for_user(user["id"])
    if activities:
        for item in activities:
            st.write(f"{item['created_at']} · {item['activity_type']} · {item['description']}")
    else:
        st.info("No recent activity.")


elif page == "Profile & Settings":
    st.title("Profile & Settings")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Account")
        st.write(f"**Name:** {user['name']}")
        st.write(f"**Email:** {user['email']}")
        st.write(f"**Role:** {user['role']}")
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("AI configuration")
        st.markdown('<span class="mode-badge">' + ai_status() + '</span>', unsafe_allow_html=True)
        st.caption("Demo mode works without an API key. AI mode requires GEMINI_API_KEY.")
        st.markdown('</div>', unsafe_allow_html=True)
    st.subheader("Privacy")
    st.markdown(
        "- CIVORA does not store plaintext passwords.\n"
        "- User reports are private unless you have moderator permission.\n"
        "- Uploads should exclude faces and identifying details.\n"
        "- Reports are observations, not allegations or proof."
    )

st.caption(f"{APP_NAME} · v{APP_VERSION}")
