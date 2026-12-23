from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Misbah's Money Journal",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_FILE = Path(__file__).parent / "transactions.csv"

DEFAULT_DATA = [
    {"Date": "2026-12-01", "Title": "Freelance Web Project", "Category": "Income", "Type": "Income", "Amount": 42000, "Note": "Client site launch"},
    {"Date": "2026-12-03", "Title": "Cloud Hosting & Domain", "Category": "Tech", "Type": "Expense", "Amount": 1850, "Note": "Annual renewal"},
    {"Date": "2026-12-05", "Title": "Groceries & Dining", "Category": "Food", "Type": "Expense", "Amount": 4200, "Note": "Weekly market & dinner out"},
    {"Date": "2026-12-08", "Title": "Python Automation Gig", "Category": "Income", "Type": "Income", "Amount": 18500, "Note": "CSV cleanup script"},
    {"Date": "2026-12-10", "Title": "Metro & Commute", "Category": "Transport", "Type": "Expense", "Amount": 1400, "Note": "Metro card top-up"},
    {"Date": "2026-12-12", "Title": "Software Subscriptions", "Category": "Tech", "Type": "Expense", "Amount": 2100, "Note": "Dev tools"},
    {"Date": "2026-12-15", "Title": "Gym & Fitness", "Category": "Health", "Type": "Expense", "Amount": 2500, "Note": "Monthly membership"},
    {"Date": "2026-12-18", "Title": "UI Design Consultation", "Category": "Income", "Type": "Income", "Amount": 12000, "Note": "2-hour review call"},
    {"Date": "2026-12-20", "Title": "Electronics & Desk Gear", "Category": "Shopping", "Type": "Expense", "Amount": 6800, "Note": "Mechanical keyboard & stand"},
]


def load_data() -> pd.DataFrame:
    if DATA_FILE.exists():
        df = pd.read_csv(DATA_FILE)
    else:
        df = pd.DataFrame(DEFAULT_DATA)
        df.to_csv(DATA_FILE, index=False)

    if "Note" not in df.columns:
        df["Note"] = ""
    df["Date"] = pd.to_datetime(df["Date"])
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
    df["Note"] = df["Note"].fillna("").astype(str)
    return df


def save_data(df: pd.DataFrame) -> None:
    out = df.copy()
    out["Date"] = pd.to_datetime(out["Date"]).dt.strftime("%Y-%m-%d")
    out.to_csv(DATA_FILE, index=False)


def get_visitor_now() -> datetime:
    tz_name = None
    tz_offset = None

    try:
        tz_name = getattr(st.context, "timezone", None)
        tz_offset = getattr(st.context, "timezone_offset", None)
    except Exception:
        pass

    # 1. Preferred: visitor's browser IANA timezone (e.g. "Asia/Kolkata", "America/New_York")
    if tz_name:
        try:
            return datetime.now(ZoneInfo(tz_name))
        except Exception:
            pass

    # 2. Backup: browser minute offset (JS getTimezoneOffset sign: UTC - local)
    if tz_offset is not None:
        try:
            return datetime.now(timezone(timedelta(minutes=-int(tz_offset))))
        except Exception:
            pass

    # 3. Fallback: IST
    try:
        return datetime.now(ZoneInfo("Asia/Kolkata"))
    except Exception:
        return datetime.now(timezone(timedelta(hours=5, minutes=30)))


def time_greeting(now: datetime) -> str:
    hour = now.hour
    if hour < 12:
        return "Good morning"
    if hour < 17:
        return "Good afternoon"
    return "Good evening"


# --- HANDCRAFTED EDITORIAL CSS ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #1C1917;
    }

    /* Warm paper canvas */
    .stApp {
        background-color: #F7F5F0;
    }

    /* Hide default Streamlit Deploy bar & footer */
    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1260px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #EFECE4;
        border-right: 1px solid #E2DDD3;
    }

    /* Replace default bright-red multiselect tags with calm charcoal pills */
    span[data-baseweb="tag"] {
        background-color: #292524 !important;
        color: #FAF8F5 !important;
        border-radius: 999px !important;
        font-size: 0.78rem !important;
        padding: 0.15rem 0.55rem !important;
    }

    /* Editorial Header */
    .hero-eyebrow {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: #78716C;
        margin-bottom: 0.25rem;
    }
    .hero-title {
        font-family: 'Instrument Serif', Georgia, serif;
        font-size: 3rem;
        font-weight: 400;
        line-height: 1.05;
        color: #1C1917;
        margin: 0;
    }
    .hero-note {
        margin-top: 0.65rem;
        font-size: 0.98rem;
        color: #57534E;
        max-width: 680px;
        line-height: 1.55;
    }
    .hero-note strong {
        color: #1C1917;
    }

    /* Buttons */
    .stButton > button, .stDownloadButton > button {
        border-radius: 999px !important;
        background-color: #1C1917 !important;
        color: #FAF8F5 !important;
        border: 1px solid #1C1917 !important;
        padding: 0.5rem 1.25rem !important;
        font-weight: 600 !important;
        transition: all 0.18s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #2D6A4F !important;
        border-color: #2D6A4F !important;
        transform: translateY(-1px);
    }

    /* Warm Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E7E3DA;
        border-radius: 16px;
        padding: 1.35rem 1.4rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        height: 100%;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 24px rgba(28, 25, 23, 0.06);
    }
    .kpi-label {
        font-size: 0.82rem;
        font-weight: 600;
        color: #78716C;
        margin-bottom: 0.45rem;
    }
    .kpi-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #1C1917;
        letter-spacing: -0.03em;
    }
    .kpi-sub {
        font-size: 0.8rem;
        color: #2D6A4F;
        font-weight: 500;
        margin-top: 0.4rem;
    }
    .kpi-sub.muted {
        color: #78716C;
    }

    /* Warm Dark Balance Card */
    .dark-card {
        background: linear-gradient(145deg, #24211E 0%, #141210 100%);
        color: #FAF8F5;
        border-radius: 16px;
        padding: 1.4rem 1.5rem;
        box-shadow: 0 12px 28px rgba(28, 25, 23, 0.14);
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .dark-top {
        display: flex;
        justify-content: space-between;
        font-size: 0.76rem;
        letter-spacing: 0.08em;
        color: #A8A29E;
        font-weight: 600;
    }
    .dark-balance {
        font-family: 'Instrument Serif', Georgia, serif;
        font-size: 2.35rem;
        font-weight: 400;
        margin: 0.45rem 0 0.2rem 0;
        letter-spacing: -0.01em;
    }
    .dark-foot {
        font-size: 0.8rem;
        color: #D6D3D1;
        display: flex;
        justify-content: space-between;
    }

    .panel-title {
        font-family: 'Instrument Serif', Georgia, serif;
        font-size: 1.45rem;
        color: #1C1917;
        margin-bottom: 0.1rem;
    }
    .panel-sub {
        font-size: 0.82rem;
        color: #78716C;
        margin-bottom: 0.85rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

visitor_now = get_visitor_now()
df = load_data()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### **Misbah's Ledger**")
    st.caption("Personal cashflow & notes")
    st.divider()

    selected_types = st.multiselect(
        "Show",
        options=["Income", "Expense"],
        default=["Income", "Expense"],
    )
    categories = sorted(df["Category"].unique().tolist())
    selected_cats = st.multiselect(
        "Categories",
        options=categories,
        default=categories,
    )

    st.divider()
    st.markdown("**Log something new**")
    with st.form("add_tx", clear_on_submit=True):
        tx_title = st.text_input("What was it?", placeholder="e.g. Coffee with friends")
        tx_type = st.selectbox("Type", ["Expense", "Income"])
        tx_cat = st.text_input("Category", value="Food" if tx_type == "Expense" else "Income")
        tx_amount = st.number_input("Amount (₹)", min_value=1.0, step=100.0, value=500.0)
        tx_note = st.text_input("Quick note (optional)", placeholder="Short context...")
        tx_date = st.date_input("Date", value=visitor_now.date())
        submitted = st.form_submit_button("Save entry")

    if submitted and tx_title.strip():
        new_row = pd.DataFrame(
            [{
                "Date": pd.to_datetime(tx_date),
                "Title": tx_title.strip(),
                "Category": tx_cat.strip() or "General",
                "Type": tx_type,
                "Amount": float(tx_amount),
                "Note": tx_note.strip(),
            }]
        )
        df = pd.concat([df, new_row], ignore_index=True)
        save_data(df)
        st.rerun()

filtered = df[df["Type"].isin(selected_types) & df["Category"].isin(selected_cats)].copy()

# --- METRICS & HUMAN INSIGHT ---
total_income = float(df.loc[df["Type"] == "Income", "Amount"].sum())
total_expense = float(df.loc[df["Type"] == "Expense", "Amount"].sum())
net_balance = total_income - total_expense
savings_rate = (net_balance / total_income * 100) if total_income > 0 else 0.0
monthly_budget = 25000.0
budget_left = monthly_budget - total_expense

exp_all = df[df["Type"] == "Expense"]
if not exp_all.empty:
    top_cat_row = exp_all.groupby("Category")["Amount"].sum().sort_values(ascending=False)
    top_cat_name = top_cat_row.index[0]
    top_cat_amt = top_cat_row.iloc[0]
    if budget_left >= 0:
        human_summary = (
            f"You're keeping <strong>{savings_rate:.0f}%</strong> of what you earn, with "
            f"<strong>₹{budget_left:,.0f}</strong> still left in your monthly budget. "
            f"Most of your spending went to <strong>{top_cat_name}</strong> (₹{top_cat_amt:,.0f})."
        )
    else:
        human_summary = (
            f"Heads up — you're <strong>₹{abs(budget_left):,.0f}</strong> over your ₹{monthly_budget:,.0f} monthly budget, "
            f"led mostly by <strong>{top_cat_name}</strong> (₹{top_cat_amt:,.0f})."
        )
else:
    human_summary = "No expenses logged yet — add your first entry on the left to start tracking."

# --- HEADER ---
h_left, h_right = st.columns([3.5, 1])
with h_left:
    tz_label = visitor_now.strftime("%Z")
    today_str = visitor_now.strftime("%A, %d %B %Y · %I:%M %p")
    if tz_label:
        today_str = f"{today_str} {tz_label}"
    st.markdown(
        f"""
        <div class="hero-eyebrow">{today_str}</div>
        <h1 class="hero-title">{time_greeting(visitor_now)}, Misbah.</h1>
        <p class="hero-note">{human_summary}</p>
        """,
        unsafe_allow_html=True,
    )
with h_right:
    st.write("")
    st.write("")
    st.download_button(
        label="Download CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="misbah_money_journal.csv",
        mime="text/csv",
    )

st.write("")

# --- KPI ROW ---
k1, k2, k3, k4 = st.columns([1, 1, 1, 1.35], gap="medium")

with k1:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Money In</div>
            <div class="kpi-value">₹{total_income:,.0f}</div>
            <div class="kpi-sub">{int((df["Type"] == "Income").sum())} income entries</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with k2:
    pct_used = min(100.0, (total_expense / monthly_budget * 100)) if monthly_budget > 0 else 0.0
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Money Out</div>
            <div class="kpi-value">₹{total_expense:,.0f}</div>
            <div class="kpi-sub muted">{pct_used:.0f}% of ₹{monthly_budget:,.0f} budget</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with k3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Saved So Far</div>
            <div class="kpi-value">{savings_rate:.1f}%</div>
            <div class="kpi-sub">Personal goal: 50%+</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with k4:
    st.markdown(
        f"""
        <div class="dark-card">
            <div class="dark-top">
                <span>AVAILABLE BALANCE</span>
                <span>● IN SYNC</span>
            </div>
            <div class="dark-balance">₹{net_balance:,.0f}</div>
            <div class="dark-foot">
                <span>Personal Wallet</span>
                <span>{len(df)} entries logged</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# --- CHARTS ---
c_left, c_right = st.columns([1.15, 1], gap="medium")

with c_left:
    with st.container(border=True):
        st.markdown('<div class="panel-title">Where your money went</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Your largest category is highlighted in forest green</div>', unsafe_allow_html=True)

        exp_df = filtered[filtered["Type"] == "Expense"]
        if exp_df.empty:
            st.info("No expenses match the current filter.")
        else:
            cat_totals = exp_df.groupby("Category", as_index=False)["Amount"].sum().sort_values("Amount", ascending=False)
            colors = ["#2D6A4F" if i == 0 else "#D6D1C7" for i in range(len(cat_totals))]

            fig_bar = go.Figure(
                go.Bar(
                    x=cat_totals["Category"],
                    y=cat_totals["Amount"],
                    marker_color=colors,
                    marker_cornerradius=8,
                    hovertemplate="<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>",
                )
            )
            fig_bar.update_layout(
                height=290,
                margin=dict(l=10, r=10, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(showgrid=True, gridcolor="#EFECE6", zeroline=False, tickprefix="₹"),
                xaxis=dict(showgrid=False),
                font=dict(family="DM Sans, sans-serif", color="#1C1917", size=12),
            )
            st.plotly_chart(fig_bar, width="stretch", config={"displayModeBar": False})

with c_right:
    with st.container(border=True):
        st.markdown('<div class="panel-title">Balance over time</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">How your balance moved across the month</div>', unsafe_allow_html=True)

        if filtered.empty:
            st.info("No entries match the current filter.")
        else:
            daily = (
                filtered.assign(Signed=filtered.apply(lambda r: r["Amount"] if r["Type"] == "Income" else -r["Amount"], axis=1))
                .groupby("Date", as_index=False)["Signed"]
                .sum()
                .sort_values("Date")
            )
            daily["Cumulative"] = daily["Signed"].cumsum()

            fig_line = go.Figure(
                go.Scatter(
                    x=daily["Date"],
                    y=daily["Cumulative"],
                    mode="lines+markers",
                    line=dict(shape="spline", color="#1C1917", width=2.5),
                    marker=dict(size=7, color="#FAF8F5", line=dict(color="#2D6A4F", width=2.2)),
                    fill="tozeroy",
                    fillcolor="rgba(45, 106, 79, 0.08)",
                    hovertemplate="<b>%{x|%d %b}</b><br>Balance: ₹%{y:,.0f}<extra></extra>",
                )
            )
            fig_line.update_layout(
                height=290,
                margin=dict(l=10, r=10, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(showgrid=True, gridcolor="#EFECE6", zeroline=False, tickprefix="₹"),
                xaxis=dict(showgrid=False),
                font=dict(family="DM Sans, sans-serif", color="#1C1917", size=12),
            )
            st.plotly_chart(fig_line, width="stretch", config={"displayModeBar": False})

# --- HISTORY ---
with st.container(border=True):
    st.markdown('<div class="panel-title">Recent entries</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Your latest transactions and personal notes</div>', unsafe_allow_html=True)

    table_df = filtered.sort_values("Date", ascending=False).copy()
    table_df["Date"] = table_df["Date"].dt.strftime("%d %b %Y")

    st.dataframe(
        table_df[["Date", "Title", "Category", "Type", "Amount", "Note"]],
        width="stretch",
        hide_index=True,
        column_config={
            "Amount": st.column_config.NumberColumn("Amount", format="₹%,.0f"),
        },
    )