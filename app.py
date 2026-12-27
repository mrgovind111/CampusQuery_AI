import streamlit as st
import pandas as pd
import time
import random
import re
from chatbot import answer_question
from analytics import (
    get_stats, clear_logs,
    log_feedback, get_feedback_stats, clear_feedback,
    log_admission, get_admissions, clear_admissions,
    log_login, get_logins, clear_logins
)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="CampusQuery AI",
    page_icon="🎓",
    layout="centered"
)

# ---------------- STUDENT LOGIN (NEW UI/UX) ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "student_name" not in st.session_state:
    st.session_state.student_name = ""
if "student_phone" not in st.session_state:
    st.session_state.student_phone = ""
if "student_email" not in st.session_state:
    st.session_state.student_email = ""

if not st.session_state.logged_in:
    st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .stApp {
        background: linear-gradient(135deg, #e0e7ff 0%, #f8fafc 50%, #dbeafe 100%) !important;
    }

    .login-card {
        max-width: 440px;
        margin: 40px auto 20px auto;
        padding: 36px 32px 28px 32px;
        border-radius: 24px;
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(16px);
        box-shadow: 0 20px 50px rgba(30, 58, 138, 0.15),
                    0 0 0 1px rgba(255, 255, 255, 0.6) inset;
        text-align: center;
        border-top: 6px solid #3b82f6;
        animation: fadeInDown 0.7s ease-out;
    }

    .login-icon {
        font-size: 42px;
        margin-bottom: 8px;
        display: inline-block;
        filter: drop-shadow(0 4px 6px rgba(59, 130, 246, 0.3));
    }

    .login-card h2 {
        color: #1e3a8a;
        font-size: 28px;
        font-weight: 800;
        margin: 0 0 6px 0;
        letter-spacing: -0.5px;
    }

    .login-card p {
        color: #64748b;
        font-size: 14px;
        margin-bottom: 0;
    }

    .badge-row {
        display: flex;
        justify-content: center;
        gap: 8px;
        margin-top: 14px;
        flex-wrap: wrap;
    }
    .badge {
        background: #eff6ff;
        color: #1e40af;
        font-size: 11px;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 20px;
        border: 1px solid #bfdbfe;
    }

    .stTextInput > div > div > input {
        border-radius: 12px !important;
        border: 1.5px solid #cbd5e1 !important;
        padding: 12px 14px !important;
        font-size: 15px !important;
        background: #ffffff !important;
        transition: all 0.2s ease !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.15) !important;
    }
    .stTextInput label {
        font-weight: 600 !important;
        color: #334155 !important;
        font-size: 13px !important;
    }

    div[data-testid="stForm"] {
        max-width: 440px;
        margin: 0 auto 30px auto;
        padding: 24px 28px !important;
        border-radius: 20px !important;
        background: rgba(255, 255, 255, 0.9) !important;
        box-shadow: 0 10px 30px rgba(30, 58, 138, 0.08) !important;
        border: 1px solid rgba(203, 213, 225, 0.6) !important;
    }

    .stFormSubmitButton > button {
        width: 100%;
        background: linear-gradient(135deg, #3b82f6 0%, #1e3a8a 100%) !important;
        color: white !important;
        font-weight: 700 !important;
        font-size: 15px !important;
        border-radius: 12px !important;
        padding: 12px !important;
        border: none !important;
        margin-top: 8px;
        box-shadow: 0 6px 18px rgba(59, 130, 246, 0.35) !important;
        transition: all 0.25s ease !important;
    }
    .stFormSubmitButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(59, 130, 246, 0.5) !important;
    }

    @keyframes fadeInDown {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="login-card">
        <div class="login-icon">🎓</div>
        <h2>CampusQuery AI</h2>
        <p>Your AI-Powered College Student Assistant</p>
        <div class="badge-row">
            <span class="badge">🔒 Secure</span>
            <span class="badge">⚡ Instant Answers</span>
            <span class="badge">🤖 RAG Powered</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("login_form"):
        login_name = st.text_input("👤 Full Name", placeholder="e.g., Govind")
        login_phone = st.text_input("📞 Phone Number", placeholder="10-digit mobile number")
        login_email = st.text_input("📧 Gmail Address", placeholder="name@gmail.com")
        submit_login = st.form_submit_button("🔓 Log In")

        if submit_login:
            errors = []
            if not login_name.strip():
                errors.append("Name cannot be empty.")
            elif len(login_name.strip()) < 3:
                errors.append("Name must be at least 3 characters.")

            if not login_phone.strip():
                errors.append("Phone Number cannot be empty.")
            elif not login_phone.strip().isdigit():
                errors.append("Phone Number must contain only digits.")
            elif len(login_phone.strip()) != 10:
                errors.append("Phone Number must be exactly 10 digits.")

            email_pattern = r"^[a-zA-Z0-9._%+-]+@gmail\.com$"
            if not login_email.strip():
                errors.append("Gmail cannot be empty.")
            elif not re.match(email_pattern, login_email.strip().lower()):
                errors.append("Please enter a valid Gmail address (e.g., name@gmail.com).")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                log_login(login_name.strip(), login_phone.strip(), login_email.strip().lower())
                st.session_state.logged_in = True
                st.session_state.student_name = login_name.strip()
                st.session_state.student_phone = login_phone.strip()
                st.session_state.student_email = login_email.strip().lower()
                st.rerun()

    st.stop()

# ---------------- CUSTOM CSS (MAIN APP) ----------------
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

.banner {
    background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 60%, #60a5fa 100%);
    padding: 35px 20px;
    border-radius: 18px;
    text-align: center;
    color: white;
    margin-bottom: 22px;
    box-shadow: 0 12px 30px rgba(30, 58, 138, 0.35);
}
.banner h1 { font-size: 36px; margin: 0; color: white; }
.banner p { font-size: 16px; margin-top: 10px; color: #e0e7ff; }

.card {
    background: rgba(255, 255, 255, 0.95);
    padding: 20px;
    border-radius: 14px;
    border-left: 5px solid #3b82f6;
    margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(30,58,138,0.08);
}

.sidebar-title {
    font-weight: bold;
    font-size: 15px;
    color: #1e3a8a;
    margin-top: 12px;
    margin-bottom: 8px;
    padding: 6px 10px;
    background: #eff6ff;
    border-radius: 8px;
    border-left: 4px solid #3b82f6;
}

.stats-bar {
    display: flex;
    justify-content: space-around;
    background: #eff6ff;
    padding: 14px 10px;
    border-radius: 12px;
    margin-bottom: 18px;
    border: 1px solid #bfdbfe;
}
.stats-bar div { text-align: center; font-size: 13px; color: #1e3a8a; }
.stats-bar b { display: block; font-size: 20px; color: #1e3a8a; }

.rotating-hint {
    text-align: center;
    color: #1e293b;
    font-size: 14px;
    margin: 6px 0 12px 0;
    font-style: italic;
}

.form-card {
    background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
    padding: 20px 24px;
    border-radius: 16px;
    color: white;
    margin-top: 24px;
    margin-bottom: 16px;
}
.form-card h2 { margin: 0; font-size: 24px; color: white; }
.form-subtitle { margin-top: 6px; font-size: 14px; color: #e0e7ff; }
</style>
""", unsafe_allow_html=True)

# ---------------- BANNER ----------------
st.markdown(f"""
<div class="banner">
    <h1>🎓 CampusQuery AI</h1>
    <p>Welcome, {st.session_state.student_name}</p>
</div>
""", unsafe_allow_html=True)

# ---------------- STATS BAR ----------------
st.markdown("""
<div class="stats-bar">
    <div><b>60+</b>Faculty</div>
    <div><b>12</b>Courses</div>
    <div><b>1300+</b>Students</div>
    <div><b>B++</b>NAAC</div>
</div>
""", unsafe_allow_html=True)

# ---------------- ROTATING HINT ----------------
hints = [
    "💡 Try asking: Who is the principal?",
    "💡 Try asking: What courses are offered?",
    "💡 Try asking: Where is the college?",
    "💡 Try asking: Who is HOD of BCA?",
    "💡 Try asking: What is the admission process?",
    "💡 Try asking: Tell me about the library",
]
st.markdown(f'<div class="rotating-hint">{random.choice(hints)}</div>', unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown(f"**👤 {st.session_state.student_name}**")
    st.markdown(f"📞 {st.session_state.student_phone}")
    st.markdown(f"📧 {st.session_state.student_email}")
    if st.button("🚪 Log Out"):
        st.session_state.logged_in = False
        st.session_state.student_name = ""
        st.session_state.student_phone = ""
        st.session_state.student_email = ""
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.markdown('<div class="sidebar-title">🏫 College Information</div>', unsafe_allow_html=True)
    st.write("📍 #33/2B, Kempapura, Hebbal, Bengaluru - 560024")
    st.write("📞 080 - 2363 7543 / 44")
    st.write("📧 mail@sindhicollege.com")
    st.write("🌐 www.sindhicollege.com")
    st.write("🏛️ Bangalore City University")
    st.write("⭐ NAAC Accredited B++")

    st.divider()
    st.markdown('<div class="sidebar-title">📚 I Can Help With</div>', unsafe_allow_html=True)
    st.write("• Courses • Admission • Documents")
    st.write("• Facilities • Location • Contact")
    st.write("• Python • DBMS • Java • AI / ML")

    st.divider()

    if st.session_state.get("messages"):
        chat_text = ""
        for msg in st.session_state.messages:
            role = "Student" if msg["role"] == "user" else "CampusQuery AI"
            chat_text += f"{role}: {msg['content']}\n\n"
        st.download_button(
            label="📥 Download Chat History",
            data=chat_text,
            file_name="campusquery_ai_chat.txt",
            mime="text/plain"
        )

    st.caption("CampusQuery AI Assistant")

    st.divider()
    st.markdown('<div class="sidebar-title">🔐 Admin</div>', unsafe_allow_html=True)
    admin_password = st.text_input("Enter admin password", type="password", key="admin_pass")

    if admin_password == "Govind@2223":
        total, top = get_stats()
        st.success(f"Total questions asked: {total}")
        if top:
            st.write("**Top 10 questions:**")
            for q, count in top:
                st.write(f"• {q} — {count} times")
        else:
            st.info("No questions logged yet.")
        if st.button("🗑️ Clear Question Log"):
            clear_logs()
            st.success("Log cleared.")

        st.divider()
        st.markdown("**📊 Feedback Stats**")
        fb_total, fb_up, fb_down = get_feedback_stats()
        st.write(f"Total feedback: {fb_total}")
        st.write(f"👍 Helpful: {fb_up}")
        st.write(f"👎 Not helpful: {fb_down}")
        if fb_total > 0:
            percent = round((fb_up / fb_total) * 100, 1)
            st.write(f"Helpful rate: {percent}%")
        if st.button("🗑️ Clear Feedback"):
            clear_feedback()
            st.success("Feedback cleared.")

        st.divider()
        st.markdown("**📝 Admission Enquiries**")
        admissions = get_admissions()
        st.write(f"Total enquiries: {len(admissions)}")
        if admissions:
            for i, entry in enumerate(admissions[-10:], 1):
                st.write(f"{i}. **{entry.get('name','')}** — {entry.get('phone','')} — {entry.get('course','')}")
        else:
            st.info("No enquiries yet.")
        if st.button("🗑️ Clear Admission Enquiries"):
            clear_admissions()
            st.success("Admission enquiries cleared.")

        st.divider()
        st.markdown("**👥 Student Logins**")
        logins = get_logins()
        st.write(f"Total logins: {len(logins)}")
        if logins:
            for i, entry in enumerate(reversed(logins[-15:]), 1):
                st.write(f"{i}. **{entry.get('name','')}** — {entry.get('phone','')} — {entry.get('email','')} — _{entry.get('time','')}_")
        else:
            st.info("No logins yet.")
        if st.button("🗑️ Clear Login History"):
            clear_logins()
            st.success("Login history cleared.")

        st.divider()
        st.markdown("**📈 Question Analytics**")
        if top:
            df = pd.DataFrame(top, columns=["Question", "Count"])
            st.bar_chart(df.set_index("Question"))
        else:
            st.info("No question data yet.")

        st.markdown("**🥧 Feedback Breakdown**")
        if fb_total > 0:
            fb_df = pd.DataFrame({"Type": ["Helpful", "Not Helpful"], "Count": [fb_up, fb_down]})
            st.bar_chart(fb_df.set_index("Type"))
        else:
            st.info("No feedback data yet.")

# ---------------- BOT GREETING ----------------
st.markdown(f"""
<div class="card">
    <b>👋 Hi {st.session_state.student_name}! I'm the CampusQuery AI assistant.</b><br>
    Ask me anything about our college — courses, admission,
    facilities, staff, or academics. I will give you accurate
    answers from our official college data.
</div>
""", unsafe_allow_html=True)

# ---------------- CHAT HISTORY ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

for i, message in enumerate(st.session_state.messages):
    avatar = "🎓" if message["role"] == "assistant" else "🙋"
    with st.chat_message(message["role"], avatar=avatar):
        if message["role"] == "assistant" and i == len(st.session_state.messages) - 1:
            placeholder = st.empty()
            typed = ""
            for char in message["content"]:
                typed += char
                placeholder.markdown(typed + " ▌")
                time.sleep(0.005)
            placeholder.markdown(typed)
        else:
            st.write(message["content"])

col_clear, _ = st.columns([1, 3])
with col_clear:
    if st.button("🧹 Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

# ---------------- FOLLOW-UP SUGGESTIONS ----------------
if st.session_state.messages:
    last_bot_text = ""
    for msg in reversed(st.session_state.messages):
        if msg["role"] == "assistant":
            last_bot_text = msg["content"].lower()
            break

    suggestions = []
    if "principal" in last_bot_text:
        suggestions = ["Who is the Vice Principal?", "Who is the HOD of BCA?"]
    elif "librarian" in last_bot_text:
        suggestions = ["What are the library timings?", "Tell me about the library"]
    elif "bca" in last_bot_text:
        suggestions = ["Who is the HOD of BCA?", "What subjects are in BCA?"]
    elif "hebbal" in last_bot_text or "address" in last_bot_text or "location" in last_bot_text:
        suggestions = ["What are the college timings?", "How do I apply?"]
    elif "course" in last_bot_text:
        suggestions = ["What is the admission process?", "What documents are needed?"]
    else:
        suggestions = ["Who is the principal?", "What courses are offered?", "Where is the college?"]

    if suggestions:
        st.markdown("**💡 You might also ask:**")
        cols = st.columns(len(suggestions))
        for idx, s in enumerate(suggestions):
            with cols[idx]:
                if st.button(s, key=f"sugg_{idx}_{len(st.session_state.messages)}"):
                    st.session_state.messages.append({"role": "user", "content": s})
                    with st.spinner("🤔 Thinking..."):
                        ans = answer_question(s)
                    st.session_state.messages.append({"role": "assistant", "content": ans})
                    st.rerun()

# ---------------- FEEDBACK ----------------
if st.session_state.messages:
    last_user = None
    last_bot = None
    for msg in reversed(st.session_state.messages):
        if msg["role"] == "assistant" and last_bot is None:
            last_bot = msg["content"]
        elif msg["role"] == "user" and last_user is None:
            last_user = msg["content"]
        if last_user and last_bot:
            break

    if last_user and last_bot:
        st.markdown("**Was the last answer helpful?**")
        fb1, fb2, _ = st.columns([1, 1, 4])
        with fb1:
            if st.button("👍 Helpful", key="fb_up"):
                log_feedback(last_user, last_bot, "up")
                st.success("Thanks for your feedback!")
        with fb2:
            if st.button("👎 Not helpful", key="fb_down"):
                log_feedback(last_user, last_bot, "down")
                st.success("Thanks — we will improve.")

# ---------------- QUICK QUESTIONS ----------------
st.subheader("💡 Quick Questions")

quick_questions = [
    ("📚 Courses", "What courses are available?"),
    ("📍 Location", "Where is Sindhi College located?"),
    ("🎓 Admission", "What is the admission eligibility?"),
    ("📄 Documents", "What documents are required?"),
    ("🏫 Facilities", "What facilities are available?"),
    ("👨‍🏫 Principal", "Who is the principal?"),
    ("📖 Librarian", "Who is the librarian?"),
    ("☕ Java", "What is Java?"),
    ("🤖 AI", "What is Artificial Intelligence?"),
]

for row_start in range(0, len(quick_questions), 3):
    cols = st.columns(3)
    for idx, (label, q) in enumerate(quick_questions[row_start:row_start + 3]):
        with cols[idx]:
            if st.button(label, key=f"quick_{row_start + idx}"):
                a = answer_question(q)
                st.session_state.messages += [
                    {"role": "user", "content": q},
                    {"role": "assistant", "content": a}
                ]
                st.rerun()

# ---------------- ADMISSION ENQUIRY FORM ----------------
st.markdown("""
<div class="form-card">
    <h2>📝 Admission Enquiry</h2>
    <p class="form-subtitle">
        Fill in your details below. The college office will contact you soon.
    </p>
</div>
""", unsafe_allow_html=True)

with st.form("admission_form", clear_on_submit=True):
    col_a, col_b = st.columns(2)
    with col_a:
        name = st.text_input("👤 Full Name *", placeholder="Enter your full name")
        phone = st.text_input("📞 Phone Number *", placeholder="10-digit mobile number")
    with col_b:
        email = st.text_input("📧 Email (optional)", placeholder="your@email.com")
        course = st.selectbox(
            "🎓 Course Interested In *",
            ["BCA", "B.Com", "BBA", "B.Sc (Computer Science)", "B.Sc (Electronics)",
             "B.A. (Psychology)", "B.A. (Journalism)", "M.Com", "MBA", "Other"]
        )
    message = st.text_area("💬 Message (optional)", placeholder="Any question you want to ask?")
    submitted = st.form_submit_button("🚀 Submit Enquiry")

    if submitted:
        if not name.strip() or not phone.strip():
            st.error("⚠️ Please fill in Name and Phone Number.")
        else:
            log_admission(name, phone, email, course, message)
            st.success(f"✅ Thank you, {name}! Your enquiry has been recorded. The college office will contact you soon.")
            st.balloons()

# ---------------- CHAT INPUT ----------------
question = st.chat_input("💬 Ask me anything about Sindhi College...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    answer = answer_question(question)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()

# ---------------- FOOTER ----------------
st.divider()
st.caption("© 2026 CampusQuery AI • Built with Streamlit + Groq AI")
