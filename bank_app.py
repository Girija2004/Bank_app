import streamlit as st
import sqlite3
import pandas as pd
import datetime

# ---------------- DATABASE ---------------- #
conn = sqlite3.connect("bank.db", check_same_thread=False)
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS users(
            name TEXT,
            account TEXT PRIMARY KEY,
            age INT,
            mobile TEXT,
            balance REAL,
            password TEXT)''')

c.execute('''CREATE TABLE IF NOT EXISTS transactions(
            account TEXT,
            type TEXT,
            amount REAL,
            date TEXT)''')

conn.commit()

# ---------------- PAGE ---------------- #
st.set_page_config(page_title="Smart Bank Pro", layout="wide")

# ---------------- 🤍 FIXED UI ---------------- #
st.markdown("""
<style>

/* Background */
[data-testid="stAppViewContainer"] {
    background-color: #f4f6f9;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #ffffff;
}

/* TEXT FIX (IMPORTANT) */
h1, h2, h3, h4, h5, h6 {
    color: #111111 !important;
}

p, label, span {
    color: #333333 !important;
}

/* Input text */
input, textarea {
    color: black !important;
    background-color: #ffffff !important;
}

/* Cards */
.card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
    text-align: center;
}

/* Buttons */
.stButton>button {
    background-color: #28a745;
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ---------------- #
st.title("🏦 Smart Bank Dashboard")

# ---------------- SIDEBAR ---------------- #
menu = st.sidebar.radio("📌 Navigation", ["📝 Register", "🔐 Login"])

# ---------------- REGISTER ---------------- #
if menu == "📝 Register":
    st.subheader("📝 Create New Account")

    with st.form("register_form"):
        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("👤 Full Name")
            age = st.number_input("🎂 Age", min_value=1)

        with col2:
            acc = st.text_input("🏦 Account Number")
            mob = st.text_input("📱 Mobile Number")

        bal = st.number_input("💰 Initial Deposit", min_value=0.0)
        pwd = st.text_input("🔒 Password", type="password")

        submit = st.form_submit_button("✅ Create Account")

        if submit:
            if name and acc and pwd:
                try:
                    c.execute("INSERT INTO users VALUES (?,?,?,?,?,?)",
                              (name, acc, age, mob, bal, pwd))
                    conn.commit()
                    st.success("🎉 Account Created Successfully!")
                except:
                    st.error("⚠️ Account already exists!")
            else:
                st.warning("⚠️ Fill all fields")

# ---------------- LOGIN ---------------- #
if menu == "🔐 Login":
    st.subheader("🔐 Login")

    acc = st.text_input("🏦 Account Number")
    pwd = st.text_input("🔒 Password", type="password")

    if st.button("Login"):
        user = c.execute("SELECT * FROM users WHERE account=? AND password=?",
                         (acc, pwd)).fetchone()
        if user:
            st.session_state.user = acc
            st.success("🎉 Login Successful")
            st.rerun()
        else:
            st.error("❌ Invalid credentials")

# ---------------- DASHBOARD ---------------- #
if "user" in st.session_state:

    acc = st.session_state.user
    user = c.execute("SELECT * FROM users WHERE account=?", (acc,)).fetchone()

    st.sidebar.success("✅ Logged In")
    st.sidebar.write(f"🏦 Account: {acc}")

    st.header(f"👋 Welcome, {user[0]}")

    # -------- CARDS -------- #
    col1, col2, col3 = st.columns(3)

    total_deposit = pd.read_sql_query(
        "SELECT SUM(amount) FROM transactions WHERE account=? AND type='Deposit'",
        conn, params=(acc,)
    ).iloc[0, 0]

    total_withdraw = pd.read_sql_query(
        "SELECT SUM(amount) FROM transactions WHERE account=? AND type='Withdraw'",
        conn, params=(acc,)
    ).iloc[0, 0]

    with col1:
        st.markdown(f"""
        <div class="card">
            <h4>💰 Balance</h4>
            <h2>₹{user[4]}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="card">
            <h4>📈 Deposits</h4>
            <h2>₹{total_deposit if total_deposit else 0}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="card">
            <h4>📉 Withdrawals</h4>
            <h2>₹{total_withdraw if total_withdraw else 0}</h2>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # -------- OPERATIONS -------- #
    option = st.selectbox("⚙️ Choose Action",
                          ["💰 Deposit", "💸 Withdraw", "📱 Update Mobile", "📊 Dashboard"])

    if option == "💰 Deposit":
        amt = st.number_input("Enter Amount", min_value=1.0)
        if st.button("Deposit"):
            c.execute("UPDATE users SET balance = balance + ? WHERE account=?",
                      (amt, acc))
            c.execute("INSERT INTO transactions VALUES (?,?,?,?)",
                      (acc, "Deposit", amt, str(datetime.datetime.now())))
            conn.commit()
            st.success("✅ Deposited Successfully")
            st.rerun()

    elif option == "💸 Withdraw":
        amt = st.number_input("Enter Amount", min_value=1.0)
        if st.button("Withdraw"):
            if amt <= user[4]:
                c.execute("UPDATE users SET balance = balance - ? WHERE account=?",
                          (amt, acc))
                c.execute("INSERT INTO transactions VALUES (?,?,?,?)",
                          (acc, "Withdraw", amt, str(datetime.datetime.now())))
                conn.commit()
                st.success("✅ Withdrawn Successfully")
                st.rerun()
            else:
                st.error("❌ Insufficient Balance")

    elif option == "📱 Update Mobile":
        new_mob = st.text_input("New Mobile Number")
        if st.button("Update"):
            if new_mob:
                c.execute("UPDATE users SET mobile=? WHERE account=?",
                          (new_mob, acc))
                conn.commit()
                st.success("✅ Mobile Updated")
            else:
                st.warning("Enter valid number")

    elif option == "📊 Dashboard":
        st.subheader("📊 Transaction Analytics")

        data = pd.read_sql_query(
            "SELECT * FROM transactions WHERE account=?",
            conn, params=(acc,)
        )

        if not data.empty:
            st.dataframe(data)

            col1, col2 = st.columns(2)

            with col1:
                st.bar_chart(data.groupby("type")["amount"].sum())

            with col2:
                st.line_chart(data["amount"])
        else:
            st.warning("No transactions yet")

    if st.sidebar.button("🚪 Logout"):
        del st.session_state["user"]
        st.rerun()