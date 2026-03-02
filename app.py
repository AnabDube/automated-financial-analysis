"""
=============================================================
  NATIONAL TREASURY — STATE CORPORATION FINANCIAL PIPELINE
  Automated Financial Analysis & AI Insights Dashboard
=============================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import anthropic
import json
import io
import os
from typing import Optional

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Treasury FinAnalysis Pipeline",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.main-header {
    background: linear-gradient(135deg, #0a1628 0%, #1a3a5c 50%, #0d2137 100%);
    padding: 2rem 2.5rem;
    border-radius: 12px;
    margin-bottom: 1.5rem;
    border-left: 5px solid #c9a84c;
}

.main-header h1 {
    font-family: 'DM Serif Display', serif;
    color: #f5f0e8;
    font-size: 2rem;
    margin: 0;
    letter-spacing: -0.5px;
}

.main-header p {
    color: #a0b4c8;
    margin: 0.3rem 0 0 0;
    font-size: 0.9rem;
    font-weight: 300;
}

.kpi-card {
    background: white;
    border-radius: 10px;
    padding: 1.2rem 1.5rem;
    border: 1px solid #e8edf2;
    border-top: 3px solid #1a3a5c;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.kpi-label {
    font-size: 0.75rem;
    color: #6b7c93;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

.kpi-value {
    font-size: 1.6rem;
    font-weight: 600;
    color: #0a1628;
    line-height: 1.2;
    margin: 0.3rem 0;
}

.kpi-delta {
    font-size: 0.8rem;
    font-weight: 500;
}

.kpi-delta.positive { color: #16a34a; }
.kpi-delta.negative { color: #dc2626; }

.section-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.3rem;
    color: #0a1628;
    margin: 1.5rem 0 0.8rem 0;
    padding-bottom: 0.4rem;
    border-bottom: 2px solid #c9a84c;
}

.ai-summary-box {
    background: linear-gradient(135deg, #f0f7ff 0%, #fafeff 100%);
    border: 1px solid #b8d4f0;
    border-left: 4px solid #1a3a5c;
    border-radius: 8px;
    padding: 1.5rem;
    margin: 1rem 0;
}

.warning-box {
    background: #fffbeb;
    border: 1px solid #fbbf24;
    border-left: 4px solid #f59e0b;
    border-radius: 8px;
    padding: 1rem 1.2rem;
}

.success-box {
    background: #f0fdf4;
    border: 1px solid #86efac;
    border-left: 4px solid #16a34a;
    border-radius: 8px;
    padding: 1rem 1.2rem;
}

.stTabs [data-baseweb="tab-list"] {
    background: #f8fafc;
    border-radius: 8px;
    padding: 4px;
    gap: 2px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 6px;
    font-weight: 500;
    color: #4a5568;
}

.stTabs [aria-selected="true"] {
    background: white !important;
    color: #0a1628 !important;
    font-weight: 600;
}

div[data-testid="metric-container"] {
    background: white;
    border: 1px solid #e8edf2;
    border-top: 3px solid #1a3a5c;
    border-radius: 10px;
    padding: 1rem;
}

footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  SYNTHETIC DATA GENERATOR
# ─────────────────────────────────────────────

def generate_synthetic_data(corp_name: str, seed: int = 42) -> dict:
    """Generate realistic multi-year financial data for a state corporation."""
    np.random.seed(seed)
    years = [2020, 2021, 2022, 2023, 2024]
    
    # Base revenue with growth trend
    base_rev = np.random.uniform(800_000, 3_000_000) * 1000  # KES thousands
    growth = np.random.uniform(0.04, 0.12)
    revenues = [base_rev * (1 + growth) ** i * np.random.uniform(0.97, 1.03) for i in range(5)]
    
    # Financial Performance Statement
    perf_data = []
    for i, yr in enumerate(years):
        rev = revenues[i]
        grants = rev * np.random.uniform(0.05, 0.2)
        other_income = rev * np.random.uniform(0.02, 0.08)
        total_income = rev + grants + other_income
        
        staff_costs = total_income * np.random.uniform(0.28, 0.38)
        operating_exp = total_income * np.random.uniform(0.20, 0.30)
        admin_exp = total_income * np.random.uniform(0.08, 0.14)
        depreciation = total_income * np.random.uniform(0.04, 0.08)
        total_exp = staff_costs + operating_exp + admin_exp + depreciation
        
        surplus = total_income - total_exp
        tax = max(0, surplus * 0.30)
        net_surplus = surplus - tax
        
        perf_data.append({
            "Year": yr,
            "Revenue from Services (KES'000)": round(rev / 1000),
            "Government Grants & Transfers (KES'000)": round(grants / 1000),
            "Other Income (KES'000)": round(other_income / 1000),
            "Total Income (KES'000)": round(total_income / 1000),
            "Staff Costs (KES'000)": round(staff_costs / 1000),
            "Operating Expenses (KES'000)": round(operating_exp / 1000),
            "Administrative Expenses (KES'000)": round(admin_exp / 1000),
            "Depreciation & Amortisation (KES'000)": round(depreciation / 1000),
            "Total Expenditure (KES'000)": round(total_exp / 1000),
            "Surplus/(Deficit) Before Tax (KES'000)": round(surplus / 1000),
            "Income Tax (KES'000)": round(tax / 1000),
            "Net Surplus/(Deficit) (KES'000)": round(net_surplus / 1000),
        })
    
    # Statement of Financial Position (Balance Sheet)
    pos_data = []
    cumulative_equity = base_rev * 1.5 / 1000
    for i, yr in enumerate(years):
        ppe = revenues[i] * np.random.uniform(0.8, 1.4) / 1000
        intangibles = revenues[i] * np.random.uniform(0.02, 0.08) / 1000
        investments = revenues[i] * np.random.uniform(0.1, 0.3) / 1000
        total_nca = ppe + intangibles + investments
        
        cash = revenues[i] * np.random.uniform(0.08, 0.18) / 1000
        receivables = revenues[i] * np.random.uniform(0.10, 0.20) / 1000
        inventory = revenues[i] * np.random.uniform(0.03, 0.08) / 1000
        total_ca = cash + receivables + inventory
        total_assets = total_nca + total_ca
        
        long_term_debt = total_assets * np.random.uniform(0.15, 0.35)
        total_ncl = long_term_debt
        
        payables = total_assets * np.random.uniform(0.08, 0.16)
        short_term_borrow = total_assets * np.random.uniform(0.03, 0.10)
        total_cl = payables + short_term_borrow
        total_liab = total_ncl + total_cl
        
        equity = total_assets - total_liab
        
        pos_data.append({
            "Year": yr,
            "Property, Plant & Equipment (KES'000)": round(ppe),
            "Intangible Assets (KES'000)": round(intangibles),
            "Long-term Investments (KES'000)": round(investments),
            "Total Non-Current Assets (KES'000)": round(total_nca),
            "Cash & Cash Equivalents (KES'000)": round(cash),
            "Trade & Other Receivables (KES'000)": round(receivables),
            "Inventory & Prepayments (KES'000)": round(inventory),
            "Total Current Assets (KES'000)": round(total_ca),
            "Total Assets (KES'000)": round(total_assets),
            "Long-term Borrowings (KES'000)": round(long_term_debt),
            "Total Non-Current Liabilities (KES'000)": round(total_ncl),
            "Trade Payables (KES'000)": round(payables),
            "Short-term Borrowings (KES'000)": round(short_term_borrow),
            "Total Current Liabilities (KES'000)": round(total_cl),
            "Total Liabilities (KES'000)": round(total_liab),
            "Accumulated Surplus / Equity (KES'000)": round(equity),
        })
    
    # Cash Flow Statement
    cf_data = []
    for i, yr in enumerate(years):
        net_s = perf_data[i]["Net Surplus/(Deficit) (KES'000)"]
        depr = perf_data[i]["Depreciation & Amortisation (KES'000)"]
        wc_change = net_s * np.random.uniform(-0.15, 0.15)
        operating_cf = net_s + depr + wc_change
        
        capex = -abs(revenues[i] * np.random.uniform(0.05, 0.15) / 1000)
        invest_cf = capex + (revenues[i] * np.random.uniform(-0.05, 0.05) / 1000)
        
        loan_proceeds = revenues[i] * np.random.uniform(0, 0.08) / 1000
        loan_repay = -abs(revenues[i] * np.random.uniform(0.03, 0.09) / 1000)
        financing_cf = loan_proceeds + loan_repay
        
        net_cf = operating_cf + invest_cf + financing_cf
        
        cf_data.append({
            "Year": yr,
            "Net Surplus/(Deficit) (KES'000)": round(net_s),
            "Depreciation & Amortisation (KES'000)": round(depr),
            "Working Capital Changes (KES'000)": round(wc_change),
            "Net Cash from Operating Activities (KES'000)": round(operating_cf),
            "Capital Expenditure (KES'000)": round(capex),
            "Net Cash from Investing Activities (KES'000)": round(invest_cf),
            "Loan Proceeds (KES'000)": round(loan_proceeds),
            "Loan Repayments (KES'000)": round(loan_repay),
            "Net Cash from Financing Activities (KES'000)": round(financing_cf),
            "Net Increase/(Decrease) in Cash (KES'000)": round(net_cf),
        })
    
    return {
        "performance": pd.DataFrame(perf_data),
        "position": pd.DataFrame(pos_data),
        "cashflow": pd.DataFrame(cf_data),
    }


def get_synthetic_corporations():
    return {
        "State Corporation A (Energy Sector)": generate_synthetic_data("Corp A", seed=10),
        "State Corporation B (Water & Sanitation)": generate_synthetic_data("Corp B", seed=25),
        "State Corporation C (Transport Infrastructure)": generate_synthetic_data("Corp C", seed=37),
    }


# ─────────────────────────────────────────────
#  FINANCIAL COMPUTATIONS
# ─────────────────────────────────────────────

def compute_ratios(perf: pd.DataFrame, pos: pd.DataFrame, cf: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame()
    df["Year"] = perf["Year"]
    
    # Profitability
    total_income_col = [c for c in perf.columns if "Total Income" in c][0]
    net_surplus_col = [c for c in perf.columns if "Net Surplus" in c][0]
    total_assets_col = [c for c in pos.columns if "Total Assets" in c][0]
    equity_col = [c for c in pos.columns if "Equity" in c or "Surplus / Equity" in c][0]
    total_cl_col = [c for c in pos.columns if "Total Current Liabilities" in c][0]
    total_ca_col = [c for c in pos.columns if "Total Current Assets" in c][0]
    cash_col = [c for c in pos.columns if "Cash &" in c][0]
    total_liab_col = [c for c in pos.columns if "Total Liabilities" in c][0]
    op_cf_col = [c for c in cf.columns if "Operating Activities" in c][0]
    
    df["Net Surplus Margin (%)"] = (perf[net_surplus_col] / perf[total_income_col] * 100).round(1)
    df["ROA (%)"] = (perf[net_surplus_col] / pos[total_assets_col] * 100).round(1)
    df["ROE (%)"] = (perf[net_surplus_col] / pos[equity_col] * 100).round(1)
    
    # Liquidity
    df["Current Ratio"] = (pos[total_ca_col] / pos[total_cl_col]).round(2)
    df["Quick Ratio"] = ((pos[total_ca_col] - pos.get("Inventory & Prepayments (KES'000)", pd.Series(0, index=pos.index))) / pos[total_cl_col]).round(2)
    
    # Leverage
    df["Debt-to-Equity"] = (pos[total_liab_col] / pos[equity_col]).round(2)
    df["Debt-to-Assets (%)"] = (pos[total_liab_col] / pos[total_assets_col] * 100).round(1)
    
    # Cash Flow
    df["Operating CF Margin (%)"] = (cf[op_cf_col] / perf[total_income_col] * 100).round(1)
    
    return df


def fmt_kes(val: float) -> str:
    if abs(val) >= 1_000_000:
        return f"KES {val/1_000_000:.1f}B"
    elif abs(val) >= 1_000:
        return f"KES {val/1_000:.1f}M"
    else:
        return f"KES {val:.0f}K"


def delta_pct(current, previous) -> float:
    if previous == 0:
        return 0
    return ((current - previous) / abs(previous)) * 100


# ─────────────────────────────────────────────
#  CHART BUILDERS
# ─────────────────────────────────────────────

COLORS = {
    "primary": "#1a3a5c",
    "gold": "#c9a84c",
    "green": "#16a34a",
    "red": "#dc2626",
    "blue": "#3b82f6",
    "light": "#e8edf2",
    "teal": "#0d9488",
    "purple": "#7c3aed",
}

def chart_income_vs_expenditure(perf: pd.DataFrame) -> go.Figure:
    ti_col = [c for c in perf.columns if "Total Income" in c][0]
    te_col = [c for c in perf.columns if "Total Expenditure" in c][0]
    ns_col = [c for c in perf.columns if "Net Surplus" in c][0]
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=perf["Year"], y=perf[ti_col], name="Total Income", marker_color=COLORS["primary"], opacity=0.85), secondary_y=False)
    fig.add_trace(go.Bar(x=perf["Year"], y=perf[te_col], name="Total Expenditure", marker_color=COLORS["gold"], opacity=0.85), secondary_y=False)
    fig.add_trace(go.Scatter(x=perf["Year"], y=perf[ns_col], name="Net Surplus/(Deficit)", mode="lines+markers", line=dict(color=COLORS["green"], width=3), marker=dict(size=8)), secondary_y=True)
    
    fig.update_layout(
        title="Income vs Expenditure & Net Surplus", barmode="group", height=350,
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", y=-0.15),
        font=dict(family="DM Sans"),
        margin=dict(t=50, b=60, l=60, r=40),
    )
    fig.update_yaxes(title_text="KES '000", secondary_y=False, gridcolor="#f0f0f0")
    fig.update_yaxes(title_text="Net Surplus (KES '000)", secondary_y=True)
    return fig


def chart_balance_sheet(pos: pd.DataFrame) -> go.Figure:
    ta_col = [c for c in pos.columns if "Total Assets" in c][0]
    tl_col = [c for c in pos.columns if "Total Liabilities" in c][0]
    eq_col = [c for c in pos.columns if "Equity" in c or "Surplus / Equity" in c][0]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=pos["Year"], y=pos[ta_col], name="Total Assets", marker_color=COLORS["primary"]))
    fig.add_trace(go.Bar(x=pos["Year"], y=pos[tl_col], name="Total Liabilities", marker_color=COLORS["red"], opacity=0.8))
    fig.add_trace(go.Scatter(x=pos["Year"], y=pos[eq_col], name="Equity", mode="lines+markers",
                             line=dict(color=COLORS["gold"], width=3), marker=dict(size=8)))
    
    fig.update_layout(
        title="Assets, Liabilities & Equity", barmode="group", height=350,
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", y=-0.15),
        font=dict(family="DM Sans"),
        margin=dict(t=50, b=60, l=60, r=40),
    )
    fig.update_yaxes(gridcolor="#f0f0f0")
    return fig


def chart_cash_flows(cf: pd.DataFrame) -> go.Figure:
    op_col = [c for c in cf.columns if "Operating Activities" in c][0]
    inv_col = [c for c in cf.columns if "Investing Activities" in c][0]
    fin_col = [c for c in cf.columns if "Financing Activities" in c][0]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=cf["Year"], y=cf[op_col], name="Operating", marker_color=COLORS["green"]))
    fig.add_trace(go.Bar(x=cf["Year"], y=cf[inv_col], name="Investing", marker_color=COLORS["gold"]))
    fig.add_trace(go.Bar(x=cf["Year"], y=cf[fin_col], name="Financing", marker_color=COLORS["purple"]))
    
    fig.update_layout(
        title="Cash Flow by Activity", barmode="relative", height=350,
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", y=-0.15),
        font=dict(family="DM Sans"),
        margin=dict(t=50, b=60, l=60, r=40),
    )
    fig.update_yaxes(gridcolor="#f0f0f0")
    return fig


def chart_ratios(ratios: pd.DataFrame) -> go.Figure:
    fig = make_subplots(rows=1, cols=3, subplot_titles=["Profitability (%)", "Liquidity Ratios", "Leverage (%)"])
    
    fig.add_trace(go.Scatter(x=ratios["Year"], y=ratios["Net Surplus Margin (%)"], name="Surplus Margin", line=dict(color=COLORS["primary"], width=2.5), mode="lines+markers"), row=1, col=1)
    fig.add_trace(go.Scatter(x=ratios["Year"], y=ratios["ROA (%)"], name="ROA", line=dict(color=COLORS["teal"], width=2.5), mode="lines+markers"), row=1, col=1)
    fig.add_trace(go.Scatter(x=ratios["Year"], y=ratios["ROE (%)"], name="ROE", line=dict(color=COLORS["gold"], width=2.5), mode="lines+markers"), row=1, col=1)
    
    fig.add_trace(go.Scatter(x=ratios["Year"], y=ratios["Current Ratio"], name="Current Ratio", line=dict(color=COLORS["green"], width=2.5), mode="lines+markers"), row=1, col=2)
    fig.add_trace(go.Scatter(x=ratios["Year"], y=ratios["Quick Ratio"], name="Quick Ratio", line=dict(color=COLORS["blue"], width=2.5), mode="lines+markers"), row=1, col=2)
    
    fig.add_trace(go.Scatter(x=ratios["Year"], y=ratios["Debt-to-Assets (%)"], name="D/A Ratio", line=dict(color=COLORS["red"], width=2.5), mode="lines+markers"), row=1, col=3)
    
    fig.update_layout(
        height=320, showlegend=True, plot_bgcolor="white", paper_bgcolor="white",
        font=dict(family="DM Sans"), legend=dict(orientation="h", y=-0.25),
        margin=dict(t=50, b=80, l=50, r=30),
    )
    for i in range(1, 4):
        fig.update_xaxes(row=1, col=i, gridcolor="#f0f0f0")
        fig.update_yaxes(row=1, col=i, gridcolor="#f0f0f0")
    return fig


# ─────────────────────────────────────────────
#  AI ANALYSIS
# ─────────────────────────────────────────────

def build_analysis_prompt(corp_name: str, perf: pd.DataFrame, pos: pd.DataFrame, cf: pd.DataFrame, ratios: pd.DataFrame) -> str:
    return f"""You are a senior financial analyst at the National Treasury of Kenya. 
Analyse the following financial data for {corp_name} and provide a structured, professional assessment.

=== FINANCIAL PERFORMANCE (KES '000) ===
{perf.to_string(index=False)}

=== FINANCIAL POSITION (KES '000) ===
{pos.to_string(index=False)}

=== CASH FLOW STATEMENT (KES '000) ===
{cf.to_string(index=False)}

=== KEY FINANCIAL RATIOS ===
{ratios.to_string(index=False)}

Please provide your analysis in the following exact JSON structure:
{{
  "executive_summary": "2-3 paragraph narrative overview of the corporation's overall financial health and trajectory",
  "performance_highlights": ["bullet 1", "bullet 2", "bullet 3", "bullet 4"],
  "key_concerns": ["concern 1", "concern 2", "concern 3"],
  "liquidity_assessment": "paragraph assessing liquidity position and working capital management",
  "solvency_assessment": "paragraph assessing long-term solvency and capital structure",
  "cash_flow_assessment": "paragraph assessing cash generation and quality of earnings",
  "trend_analysis": "paragraph on 5-year trend direction",
  "recommendations": [
    {{"priority": "HIGH", "area": "area name", "action": "specific recommended action"}},
    {{"priority": "HIGH", "area": "area name", "action": "specific recommended action"}},
    {{"priority": "MEDIUM", "area": "area name", "action": "specific recommended action"}},
    {{"priority": "MEDIUM", "area": "area name", "action": "specific recommended action"}},
    {{"priority": "LOW", "area": "area name", "action": "specific recommended action"}}
  ],
  "red_flags": ["flag 1 if any", "flag 2 if any"],
  "overall_rating": "STRONG / SATISFACTORY / NEEDS IMPROVEMENT / CRITICAL",
  "rating_rationale": "one sentence explaining the rating"
}}

Return ONLY the JSON object, no markdown, no preamble."""


def run_ai_analysis(corp_name: str, perf, pos, cf, ratios, api_key: str) -> dict:
    client = anthropic.Anthropic(api_key=api_key)
    prompt = build_analysis_prompt(corp_name, perf, pos, cf, ratios)
    
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    
    raw = message.content[0].text.strip()
    # Clean up if any stray backticks
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


# ─────────────────────────────────────────────
#  EXCEL EXPORT
# ─────────────────────────────────────────────

def export_to_excel(corp_name: str, perf, pos, cf, ratios) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        perf.to_excel(writer, sheet_name="Financial Performance", index=False)
        pos.to_excel(writer, sheet_name="Financial Position", index=False)
        cf.to_excel(writer, sheet_name="Cash Flow Statement", index=False)
        ratios.to_excel(writer, sheet_name="Key Ratios", index=False)
    return buf.getvalue()


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0;'>
        <div style='font-size:2rem;'>🏛️</div>
        <div style='font-family: DM Serif Display, serif; font-size:1rem; color:#0a1628; font-weight:600;'>Treasury Pipeline</div>
        <div style='font-size:0.75rem; color:#6b7c93;'>Financial Analysis System</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    st.subheader("⚙️ Configuration")
    
    # API Key
    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        placeholder="sk-ant-...",
        help="Required for AI-powered analysis. Get yours at console.anthropic.com"
    )
    
    st.divider()
    
    # Data Source Selection
    st.subheader("📂 Data Source")
    data_source = st.radio(
        "Choose input method:",
        ["Use Synthetic Demo Data", "Upload Your Own Files"],
        index=0,
    )
    
    corp_name = ""
    
    if data_source == "Use Synthetic Demo Data":
        synth_corps = get_synthetic_corporations()
        selected_corp = st.selectbox("Select Corporation:", list(synth_corps.keys()))
        corp_name = selected_corp
        data = synth_corps[selected_corp]
        perf_df = data["performance"]
        pos_df = data["position"]
        cf_df = data["cashflow"]
        data_ready = True
        
        st.markdown("""
        <div class='success-box' style='margin-top:0.5rem; font-size:0.8rem;'>
        ✅ <strong>Demo Mode Active</strong><br>
        Using anonymized synthetic data. Safe for interviews & testing.
        </div>
        """, unsafe_allow_html=True)
    
    else:
        corp_name = st.text_input("Corporation Name:", placeholder="e.g. State Corporation D")
        
        st.markdown("**Upload 3 Financial Statements (CSV or Excel):**")
        perf_file = st.file_uploader("📊 Financial Performance", type=["csv", "xlsx"], key="perf")
        pos_file = st.file_uploader("📋 Financial Position", type=["csv", "xlsx"], key="pos")
        cf_file = st.file_uploader("💰 Cash Flow Statement", type=["csv", "xlsx"], key="cf")
        
        def load_file(f):
            if f is None: return None
            if f.name.endswith(".csv"):
                return pd.read_csv(f)
            return pd.read_excel(f)
        
        perf_df = load_file(perf_file)
        pos_df = load_file(pos_file)
        cf_df = load_file(cf_file)
        
        data_ready = all(x is not None for x in [perf_df, pos_df, cf_df]) and corp_name
        
        if not data_ready:
            st.markdown("""
            <div class='warning-box' style='font-size:0.8rem;'>
            ⚠️ Upload all 3 statements and enter corporation name to proceed.
            </div>
            """, unsafe_allow_html=True)
    
    st.divider()
    st.markdown("<div style='font-size:0.7rem; color:#9aa5b4; text-align:center;'>National Treasury of Kenya<br>Financial Analysis Pipeline v1.0</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  MAIN CONTENT
# ─────────────────────────────────────────────

# Header
st.markdown(f"""
<div class='main-header'>
    <h1>🏛️ State Corporation Financial Analysis Pipeline</h1>
    <p>National Treasury of Kenya &nbsp;|&nbsp; Automated Multi-Statement Analysis &nbsp;|&nbsp; AI-Powered Insights</p>
</div>
""", unsafe_allow_html=True)

if not data_ready:
    st.info("👈 Configure data source in the sidebar to begin analysis.")
    
    # Show template download hint
    with st.expander("📥 Need data templates?"):
        st.markdown("""
        If uploading your own data, your CSV/Excel files should have:
        
        **Financial Performance Statement:**  
        Columns: `Year`, `Revenue`, `Total Income`, `Total Expenditure`, `Net Surplus/(Deficit)`...
        
        **Financial Position:**  
        Columns: `Year`, `Total Assets`, `Total Liabilities`, `Equity`...
        
        **Cash Flow Statement:**  
        Columns: `Year`, `Net Cash from Operating Activities`, `Net Cash from Investing Activities`...
        
        *Or use the built-in Synthetic Demo Data which is pre-formatted.*
        """)
    st.stop()

# ── Compute ratios ──
ratios_df = compute_ratios(perf_df, pos_df, cf_df)

# ── KPI Cards ──
latest = perf_df.iloc[-1]
prev = perf_df.iloc[-2]
latest_pos = pos_df.iloc[-1]
latest_cf = cf_df.iloc[-1]

ti_col = [c for c in perf_df.columns if "Total Income" in c][0]
ns_col = [c for c in perf_df.columns if "Net Surplus" in c][0]
ta_col = [c for c in pos_df.columns if "Total Assets" in c][0]
eq_col = [c for c in pos_df.columns if "Equity" in c or "Surplus / Equity" in c][0]
op_cf_col = [c for c in cf_df.columns if "Operating Activities" in c][0]

d_income = delta_pct(latest[ti_col], prev[ti_col])
d_surplus = delta_pct(latest[ns_col], prev[ns_col])

st.markdown(f"<p class='section-title'>📊 {corp_name} — Executive Dashboard ({int(perf_df['Year'].min())}–{int(perf_df['Year'].max())})</p>", unsafe_allow_html=True)

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

with kpi1:
    st.metric("Total Income (Latest)", fmt_kes(latest[ti_col]), f"{d_income:+.1f}% YoY")
with kpi2:
    surplus_val = latest[ns_col]
    surplus_delta = delta_pct(surplus_val, prev[ns_col])
    st.metric("Net Surplus/(Deficit)", fmt_kes(surplus_val), f"{surplus_delta:+.1f}% YoY")
with kpi3:
    cr = ratios_df["Current Ratio"].iloc[-1]
    prev_cr = ratios_df["Current Ratio"].iloc[-2]
    st.metric("Current Ratio", f"{cr:.2f}x", f"{cr - prev_cr:+.2f}")
with kpi4:
    margin = ratios_df["Net Surplus Margin (%)"].iloc[-1]
    prev_margin = ratios_df["Net Surplus Margin (%)"].iloc[-2]
    st.metric("Surplus Margin", f"{margin:.1f}%", f"{margin - prev_margin:+.1f}pp")
with kpi5:
    dte = ratios_df["Debt-to-Equity"].iloc[-1]
    prev_dte = ratios_df["Debt-to-Equity"].iloc[-2]
    st.metric("Debt-to-Equity", f"{dte:.2f}x", f"{dte - prev_dte:+.2f}")

st.divider()

# ── Tabs ──
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📈 Performance", "🏦 Position", "💵 Cash Flows", "📐 Ratios", "🤖 AI Analysis", "📋 Raw Data"
])

with tab1:
    st.markdown("<p class='section-title'>Financial Performance Statement</p>", unsafe_allow_html=True)
    st.plotly_chart(chart_income_vs_expenditure(perf_df), use_container_width=True)
    
    # Revenue breakdown waterfall (latest year)
    rev_col = [c for c in perf_df.columns if "Revenue from Services" in c][0]
    grants_col = [c for c in perf_df.columns if "Grants" in c][0]
    other_col = [c for c in perf_df.columns if "Other Income" in c][0]
    
    c1, c2 = st.columns(2)
    with c1:
        # Income composition
        latest_row = perf_df.iloc[-1]
        pie_vals = [latest_row[rev_col], latest_row[grants_col], latest_row[other_col]]
        pie_labels = ["Service Revenue", "Govt Grants", "Other Income"]
        fig_pie = px.pie(values=pie_vals, names=pie_labels, title=f"Income Composition ({int(latest_row['Year'])})",
                        color_discrete_sequence=[COLORS["primary"], COLORS["gold"], COLORS["teal"]])
        fig_pie.update_layout(height=300, margin=dict(t=50, b=20))
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with c2:
        # Expenditure breakdown
        staff_col = [c for c in perf_df.columns if "Staff" in c][0]
        op_col = [c for c in perf_df.columns if "Operating Expenses" in c][0]
        admin_col = [c for c in perf_df.columns if "Administrative" in c][0]
        dep_col = [c for c in perf_df.columns if "Depreciation" in c][0]
        
        exp_vals = [latest_row[staff_col], latest_row[op_col], latest_row[admin_col], latest_row[dep_col]]
        exp_labels = ["Staff Costs", "Operating Exp", "Admin Exp", "Depreciation"]
        fig_exp = px.pie(values=exp_vals, names=exp_labels, title=f"Expenditure Composition ({int(latest_row['Year'])})",
                        color_discrete_sequence=[COLORS["red"], COLORS["gold"], COLORS["purple"], COLORS["blue"]])
        fig_exp.update_layout(height=300, margin=dict(t=50, b=20))
        st.plotly_chart(fig_exp, use_container_width=True)

with tab2:
    st.markdown("<p class='section-title'>Statement of Financial Position</p>", unsafe_allow_html=True)
    st.plotly_chart(chart_balance_sheet(pos_df), use_container_width=True)
    
    c1, c2 = st.columns(2)
    with c1:
        # Asset composition
        nca_col = [c for c in pos_df.columns if "Non-Current Assets" in c][0]
        ca_col = [c for c in pos_df.columns if "Total Current Assets" in c][0]
        lp = pos_df.iloc[-1]
        fig_asset = px.bar(pos_df, x="Year", y=[nca_col, ca_col],
                          title="Asset Structure", color_discrete_sequence=[COLORS["primary"], COLORS["teal"]],
                          labels={"value": "KES '000", "variable": ""})
        fig_asset.update_layout(height=300, plot_bgcolor="white", barmode="stack",
                                legend=dict(orientation="h", y=-0.2), margin=dict(t=50, b=60))
        st.plotly_chart(fig_asset, use_container_width=True)
    
    with c2:
        # Liabilities composition
        ncl_col = [c for c in pos_df.columns if "Non-Current Liabilities" in c][0]
        cl_col = [c for c in pos_df.columns if "Total Current Liabilities" in c][0]
        fig_liab = px.bar(pos_df, x="Year", y=[ncl_col, cl_col],
                         title="Liability Structure", color_discrete_sequence=[COLORS["red"], COLORS["gold"]],
                         labels={"value": "KES '000", "variable": ""})
        fig_liab.update_layout(height=300, plot_bgcolor="white", barmode="stack",
                               legend=dict(orientation="h", y=-0.2), margin=dict(t=50, b=60))
        st.plotly_chart(fig_liab, use_container_width=True)

with tab3:
    st.markdown("<p class='section-title'>Cash Flow Statement</p>", unsafe_allow_html=True)
    st.plotly_chart(chart_cash_flows(cf_df), use_container_width=True)
    
    # Net cash waterfall
    net_col = [c for c in cf_df.columns if "Net Increase" in c][0]
    fig_net = go.Figure(go.Scatter(
        x=cf_df["Year"], y=cf_df[net_col],
        fill="tozeroy", line=dict(color=COLORS["primary"], width=2.5),
        fillcolor="rgba(26,58,92,0.15)", mode="lines+markers",
        marker=dict(size=9, color=[COLORS["green"] if v >= 0 else COLORS["red"] for v in cf_df[net_col]])
    ))
    fig_net.update_layout(title="Net Cash Movement Trend", height=280, plot_bgcolor="white",
                          yaxes=dict(gridcolor="#f0f0f0"), margin=dict(t=50))
    st.plotly_chart(fig_net, use_container_width=True)

with tab4:
    st.markdown("<p class='section-title'>Key Financial Ratios & Trend Analysis</p>", unsafe_allow_html=True)
    st.plotly_chart(chart_ratios(ratios_df), use_container_width=True)
    
    st.dataframe(
        ratios_df.set_index("Year").style
            .background_gradient(cmap="RdYlGn", subset=["Net Surplus Margin (%)", "ROA (%)", "ROE (%)", "Current Ratio", "Quick Ratio", "Operating CF Margin (%)"])
            .background_gradient(cmap="RdYlGn_r", subset=["Debt-to-Equity", "Debt-to-Assets (%)"])
            .format("{:.2f}"),
        use_container_width=True
    )

with tab5:
    st.markdown("<p class='section-title'>🤖 AI-Powered Financial Analysis</p>", unsafe_allow_html=True)
    
    if not api_key:
        st.markdown("""
        <div class='warning-box'>
        ⚠️ <strong>API Key Required</strong><br>
        Enter your Anthropic API key in the sidebar to enable AI analysis.<br>
        <small>Get one free at <a href='https://console.anthropic.com' target='_blank'>console.anthropic.com</a></small>
        </div>
        """, unsafe_allow_html=True)
    else:
        if st.button("🔍 Run Full AI Analysis", type="primary", use_container_width=True):
            with st.spinner("Analysing financial statements with AI..."):
                try:
                    result = run_ai_analysis(corp_name, perf_df, pos_df, cf_df, ratios_df, api_key)
                    st.session_state["ai_result"] = result
                except Exception as e:
                    st.error(f"Analysis failed: {str(e)}")
        
        if "ai_result" in st.session_state:
            r = st.session_state["ai_result"]
            
            # Overall rating badge
            rating_colors = {
                "STRONG": "#16a34a", "SATISFACTORY": "#2563eb",
                "NEEDS IMPROVEMENT": "#d97706", "CRITICAL": "#dc2626"
            }
            rating = r.get("overall_rating", "N/A")
            rc = rating_colors.get(rating, "#6b7280")
            
            st.markdown(f"""
            <div style='background:{rc}15; border: 2px solid {rc}; border-radius:10px; padding:1rem 1.5rem; margin:0.5rem 0 1rem 0; display:flex; align-items:center; gap:1rem;'>
                <div style='font-size:1.8rem;'>{"✅" if rating == "STRONG" else "ℹ️" if rating == "SATISFACTORY" else "⚠️" if rating == "NEEDS IMPROVEMENT" else "🚨"}</div>
                <div>
                    <div style='font-weight:700; color:{rc}; font-size:1.1rem;'>Overall Rating: {rating}</div>
                    <div style='font-size:0.85rem; color:#374151;'>{r.get("rating_rationale", "")}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Executive Summary
            st.markdown("#### 📝 Executive Summary")
            st.markdown(f"""<div class='ai-summary-box'>{r.get("executive_summary", "")}</div>""", unsafe_allow_html=True)
            
            c1, c2 = st.columns(2)
            
            with c1:
                st.markdown("#### ✅ Performance Highlights")
                for h in r.get("performance_highlights", []):
                    st.markdown(f"- {h}")
                
                st.markdown("#### 📊 Liquidity")
                st.markdown(f"""<div class='ai-summary-box' style='font-size:0.9rem;'>{r.get("liquidity_assessment", "")}</div>""", unsafe_allow_html=True)
                
                st.markdown("#### 💵 Cash Flow Quality")
                st.markdown(f"""<div class='ai-summary-box' style='font-size:0.9rem;'>{r.get("cash_flow_assessment", "")}</div>""", unsafe_allow_html=True)
            
            with c2:
                st.markdown("#### ⚠️ Key Concerns")
                for c_item in r.get("key_concerns", []):
                    st.markdown(f"- {c_item}")
                
                st.markdown("#### 🏦 Solvency")
                st.markdown(f"""<div class='ai-summary-box' style='font-size:0.9rem;'>{r.get("solvency_assessment", "")}</div>""", unsafe_allow_html=True)
                
                st.markdown("#### 📈 5-Year Trend")
                st.markdown(f"""<div class='ai-summary-box' style='font-size:0.9rem;'>{r.get("trend_analysis", "")}</div>""", unsafe_allow_html=True)
            
            # Red Flags
            red_flags = r.get("red_flags", [])
            if red_flags and red_flags[0]:
                st.markdown("#### 🚩 Red Flags")
                for rf in red_flags:
                    if rf:
                        st.markdown(f"""<div class='warning-box' style='margin:0.3rem 0; font-size:0.9rem;'>🚩 {rf}</div>""", unsafe_allow_html=True)
            
            # Recommendations
            st.markdown("#### 💡 Strategic Recommendations")
            priority_colors = {"HIGH": "#dc2626", "MEDIUM": "#d97706", "LOW": "#16a34a"}
            recs = r.get("recommendations", [])
            for rec in recs:
                pc = priority_colors.get(rec.get("priority", "MEDIUM"), "#6b7280")
                st.markdown(f"""
                <div style='border:1px solid #e5e7eb; border-left: 4px solid {pc}; border-radius:6px; padding:0.7rem 1rem; margin:0.4rem 0; background:white;'>
                    <span style='background:{pc}; color:white; font-size:0.7rem; font-weight:700; padding:2px 8px; border-radius:20px;'>{rec.get("priority","")}</span>
                    <span style='font-weight:600; color:#374151; margin-left:0.5rem;'>{rec.get("area","")}</span><br>
                    <span style='font-size:0.88rem; color:#4b5563;'>{rec.get("action","")}</span>
                </div>
                """, unsafe_allow_html=True)

with tab6:
    st.markdown("<p class='section-title'>Raw Financial Data</p>", unsafe_allow_html=True)
    
    sub1, sub2, sub3, sub4 = st.tabs(["Performance", "Position", "Cash Flow", "Ratios"])
    with sub1:
        st.dataframe(perf_df, use_container_width=True)
    with sub2:
        st.dataframe(pos_df, use_container_width=True)
    with sub3:
        st.dataframe(cf_df, use_container_width=True)
    with sub4:
        st.dataframe(ratios_df, use_container_width=True)
    
    # Export
    excel_bytes = export_to_excel(corp_name, perf_df, pos_df, cf_df, ratios_df)
    st.download_button(
        "📥 Download Full Analysis (Excel)",
        data=excel_bytes,
        file_name=f"{corp_name.replace(' ', '_')}_Financial_Analysis.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )