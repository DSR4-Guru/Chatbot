import streamlit as st
import sqlite3
import base64
import os

# ---------------- CONFIG ----------------
BOT_NAME = "College Assistant"

# Safe password handling (no crash)
try:
    ADMIN_PASSWORD = st.secrets["ADMIN_PASSWORD"]
except:
    ADMIN_PASSWORD = "admin123"

LOGO_PATH = "download.jpg"

# ---------------- DATABASE ----------------
try:
    conn = sqlite3.connect("database.db", check_same_thread=False, timeout=10)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS faq
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  question TEXT UNIQUE,
                  answer TEXT)''')

    c.execute('''CREATE TABLE IF NOT EXISTS unknown_queries
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  question TEXT UNIQUE)''')

    conn.commit()
except:
    pass  # user will not see error

# ---------------- FUNCTIONS ----------------
def clean_text(text):
    try:
        return text.lower().strip().replace("?", "")
    except:
        return ""

def get_answer(user_input):
    try:
        user_input = clean_text(user_input)
        stop_words = {"what","is","the","are","me","tell","about","please"}
        user_words = set(user_input.split()) - stop_words

        c.execute("SELECT question, answer FROM faq")
        rows = c.fetchall()

        best_match = None
        max_score = 0

        for q, a in rows:
            db_words = set(clean_text(q).split())
            score = len(user_words & db_words)

            if score > max_score and score >= 1:
                max_score = score
                best_match = a

        return best_match
    except:
        return None

def store_unknown(q):
    try:
        q_clean = clean_text(q)
        c.execute("INSERT OR IGNORE INTO unknown_queries (question) VALUES (?)", (q_clean,))
        conn.commit()
    except:
        pass

def get_unknown():
    try:
        c.execute("SELECT * FROM unknown_queries")
        return c.fetchall()
    except:
        return []

def add_faq(q, a):
    try:
        q_clean = clean_text(q)
        c.execute("INSERT OR REPLACE INTO faq (question, answer) VALUES (?, ?)", (q_clean, a))
        conn.commit()
        return True
    except:
        return False

def delete_unknown(q_id):
    try:
        c.execute("DELETE FROM unknown_queries WHERE id=?", (q_id,))
        conn.commit()
    except:
        pass

def get_faq():
    try:
        c.execute("SELECT * FROM faq")
        return c.fetchall()
    except:
        return []

def update_faq(q_id, new_ans):
    try:
        c.execute("UPDATE faq SET answer=? WHERE id=?", (new_ans, q_id))
        conn.commit()
    except:
        pass

def delete_faq(q_id):
    try:
        c.execute("DELETE FROM faq WHERE id=?", (q_id,))
        conn.commit()
    except:
        pass

# ---------------- PAGE ----------------
st.set_page_config(page_title=BOT_NAME, page_icon="🎓", layout="wide")

# ---------------- STYLE ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #eef2ff, #f8fafc);
}
.chat-header { padding:18px; background:#ffffff; border-radius:14px; margin-bottom:15px; box-shadow:0 4px 12px rgba(0,0,0,0.08);}
.chat-header span { color:#000000 !important;}
.admin-title { font-family: 'Poppins', sans-serif; font-size:18px; font-weight:600; color:#ffffff;}
.msg-row { display:flex; gap:8px; margin-bottom:12px; }
.msg-row.user { flex-direction: row-reverse; }
.msg-bubble { max-width:70%; padding:12px; border-radius:14px; box-shadow:0 2px 6px rgba(0,0,0,0.05);}
.msg-row.bot .msg-bubble { background:#ffffff; color:#111827; border:1px solid #e5e7eb;}
.msg-row.user .msg-bubble { background:#2563eb; color:white; }
.stButton > button { border-radius:10px; height:45px; font-weight:bold;}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown(f"""
<div class="chat-header">
    <span style="font-size:24px;font-weight:bold;">🎓 {BOT_NAME}</span>
    <br><small style="color:green;">● Online</small>
</div>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    try:
        if os.path.exists(LOGO_PATH):
            with open(LOGO_PATH, "rb") as f:
                img = base64.b64encode(f.read()).decode()
            st.markdown(f"""
            <div style="text-align:center;">
                <img src="data:image/jpeg;base64,{img}" width="100" style="border-radius:50%;">
                <div style="margin-top:8px;font-weight:bold;">JACSICE</div>
            </div>
            """, unsafe_allow_html=True)
    except:
        pass

    st.markdown("---")
    st.subheader("Quick Access")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Fees", use_container_width=True):
            st.session_state["quick"] = "what is the fees structure?"
        if st.button("Facilities", use_container_width=True):
            st.session_state["quick"] = "what facilities are available?"
    with col2:
        if st.button("Courses", use_container_width=True):
            st.session_state["quick"] = "what courses are available?"
        if st.button("Contact", use_container_width=True):
            st.session_state["quick"] = "what is the contact information?"

    st.markdown("---")
    st.markdown('<div class="admin-title">Admin</div>', unsafe_allow_html=True)

    if "admin_login" not in st.session_state:
        st.session_state.admin_login = False

    password_input = st.text_input("Enter Password", type="password")

    if st.button("Login", use_container_width=True):
        if password_input == ADMIN_PASSWORD:
            st.session_state.admin_login = True
            st.success("Login Successful")
        else:
            st.error("Wrong Password")

    if st.session_state.admin_login:
        try:
            with st.expander("Dashboard"):
                st.write(f"FAQs: {len(get_faq())}")
                st.write(f"Unknown: {len(get_unknown())}")

            with st.expander("Add New FAQ"):
                new_q = st.text_input("Question")
                new_a = st.text_area("Answer")
                if st.button("Add FAQ"):
                    if new_q and new_a:
                        add_faq(new_q, new_a)
                        st.success("FAQ Added")

            with st.expander("Unknown Questions"):
                for q in get_unknown():
                    q_id = q[0]
                    q_text = q[1]

                    st.write(q_text)
                    ans = st.text_area("Answer", key=f"u{q_id}")

                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("Add", key=f"a{q_id}"):
                            if ans:
                                add_faq(q_text, ans)
                                delete_unknown(q_id)
                                st.success("Added")
                    with col2:
                        if st.button("Delete", key=f"d{q_id}"):
                            delete_unknown(q_id)
                            st.warning("Deleted")
        except:
            pass

# ---------------- CHAT ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

def render(role, text):
    avatar = "🎓" if role == "bot" else "🧑‍🎓"
    text = text.replace("\n", "<br>")
    st.markdown(f"""
    <div class="msg-row {'user' if role=='user' else 'bot'}">
        <div>{avatar}</div>
        <div class="msg-bubble">{text}</div>
    </div>
    """, unsafe_allow_html=True)

for m in st.session_state.messages:
    render(m["role"], m["text"])

user_input = st.chat_input("Ask about college...")

if "quick" in st.session_state:
    user = st.session_state.pop("quick")
elif user_input:
    user = user_input
else:
    user = None

if user:
    st.session_state.messages.append({"role":"user","text":user})
    render("user", user)

    try:
        reply = get_answer(user)
    except:
        reply = None

    if not reply:
        reply = "I don't know this yet. Admin will update soon."
        store_unknown(user)

    st.session_state.messages.append({"role":"bot","text":reply})
    render("bot", reply)