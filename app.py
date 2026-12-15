
import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import feedparser
import requests
import urllib.parse

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="EQUITY INTELLIGENCE X",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# PROFESSIONAL UI DESIGN
# ==========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
    radial-gradient(circle at top right, #17365c 0%, transparent 35%),
    linear-gradient(135deg, #07111f, #0c1b2e);
    color: #ffffff;
}

section[data-testid="stSidebar"] {
    background: #081525;
    border-right: 1px solid #203b59;
}

.hero {
    padding: 32px;
    border-radius: 20px;
    background: linear-gradient(120deg, #123f67, #087f8c);
    margin-bottom: 25px;
    animation: appear 0.8s ease;
}

.hero h1 {
    color: white;
    font-size: 37px;
    font-weight: 800;
}

.hero p {
    color: #d7efff;
    font-size: 16px;
}

@keyframes appear {
    from {opacity: 0; transform: translateY(15px);}
    to {opacity: 1; transform: translateY(0);}
}

.metric-card {
    background: linear-gradient(145deg, #142b43, #0c1c30);
    padding: 20px;
    border: 1px solid #284965;
    border-radius: 16px;
    transition: 0.3s;
}

.metric-card:hover {
    transform: translateY(-5px);
    border-color: #25b5ca;
}

div.stButton > button {
    background: linear-gradient(90deg, #087fbd, #08a6a6);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    width: 100%;
}

h1, h2, h3 {
    color: #e8f4ff;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# SESSION STATE
# ==========================================================

if "portfolio" not in st.session_state:
    st.session_state.portfolio = pd.DataFrame(
        columns=[
            "Ticker", "Quantity",
            "Average Cost", "Current Price", "Sector"
        ]
    )


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def format_pkr(value):
    return f"PKR {value:,.2f}"


def get_stock_data(ticker, period="1y"):
    try:
        data = yf.download(
            ticker,
            period=period,
            auto_adjust=True,
            progress=False
        )

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        return data.dropna()

    except Exception:
        return pd.DataFrame()


def calculate_rsi(prices, period=14):
    delta = prices.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    return 100 - (100 / (1 + rs))


def calculate_risk(returns):
    returns = pd.Series(returns).dropna()

    if len(returns) < 2:
        return {}

    volatility = returns.std() * np.sqrt(252)

    var = returns.quantile(0.05)

    cvar_values = returns[returns <= var]

    cvar = cvar_values.mean() if len(cvar_values) else var

    wealth = (1 + returns).cumprod()

    drawdown = wealth / wealth.cummax() - 1

    return {
        "Volatility": volatility,
        "VaR": abs(var),
        "CVaR": abs(cvar),
        "Maximum Drawdown": abs(drawdown.min())
    }


def calculate_dcf(
    fcf,
    growth,
    wacc,
    terminal_growth,
    years,
    shares,
    net_debt
):
    if shares <= 0:
        raise ValueError("Shares must be positive.")

    if wacc <= terminal_growth:
        raise ValueError("WACC must exceed terminal growth.")

    cashflows = []

    for year in range(1, years + 1):
        cashflow = fcf * ((1 + growth) ** year)
        cashflows.append(cashflow)

    present_value = sum(
        cf / ((1 + wacc) ** year)
        for year, cf in enumerate(cashflows, 1)
    )

    terminal_value = (
        cashflows[-1] * (1 + terminal_growth)
        / (wacc - terminal_growth)
    )

    terminal_pv = terminal_value / ((1 + wacc) ** years)

    enterprise_value = present_value + terminal_pv

    equity_value = enterprise_value - net_debt

    return equity_value, equity_value / shares


# ==========================================================
# SIDEBAR NAVIGATION
# ==========================================================

with st.sidebar:

    st.markdown("## 📈 EQUITY INTELLIGENCE X")

    st.caption("Enterprise Investment Intelligence")

    page = st.radio(
        "MAIN WORKSPACE",
        [
            "Executive Dashboard",
            "Company Research",
            "Fundamental Analysis",
            "Valuation Lab",
            "Portfolio Manager",
            "Technical Intelligence",
            "Risk Management",
            "News Intelligence",
            "Macro Intelligence",
            "Investment Strategy"
        ]
    )

    st.divider()

    st.caption("PSX FIRST | GLOBAL READY")

    st.caption(
        "Research • Analyze • Value • Monitor"
    )


# ==========================================================
# MAIN HERO
# ==========================================================

st.markdown("""
<div class="hero">

<h1> EQUITY INTELLIGENCE X </h1>

<p>
Next Generation Investment Research & Portfolio Intelligence Platform
</p>

<p>
Fundamental Intelligence | AI Research | Valuation |
Risk Management | Market Monitoring
</p>

</div>
""", unsafe_allow_html=True)


# ==========================================================
# 1. EXECUTIVE DASHBOARD
# ==========================================================

if page == "Executive Dashboard":

    st.title("Executive Command Center")

    portfolio = st.session_state.portfolio

    if len(portfolio):

        total_cost = (
            portfolio["Quantity"] *
            portfolio["Average Cost"]
        ).sum()

        total_value = (
            portfolio["Quantity"] *
            portfolio["Current Price"]
        ).sum()

        profit = total_value - total_cost

        profit_pct = (
            profit / total_cost * 100
            if total_cost else 0
        )

    else:

        total_cost = 0
        total_value = 0
        profit = 0
        profit_pct = 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Portfolio Value",
        format_pkr(total_value)
    )

    c2.metric(
        "Invested Capital",
        format_pkr(total_cost)
    )

    c3.metric(
        "Unrealized P/L",
        format_pkr(profit),
        f"{profit_pct:.2f}%"
    )

    c4.metric(
        "Active Holdings",
        len(portfolio)
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Investment Intelligence")

        st.info(
            "Analyze companies through fundamental "
            "research, financial ratios and intrinsic valuation."
        )

        st.info(
            "Monitor technical trends, portfolio exposure "
            "and historical market risk."
        )

    with right:

        st.subheader("System Modules")

        modules = pd.DataFrame({
            "Module": [
                "Fundamental Analysis",
                "Valuation",
                "Portfolio",
                "Technical Analysis",
                "Risk Management",
                "News Intelligence"
            ],
            "Status": [
                "Available",
                "Available",
                "Available",
                "Available",
                "Available",
                "Available"
            ]
        })

        st.dataframe(
            modules,
            use_container_width=True,
            hide_index=True
        )

    st.subheader("Portfolio Overview")

    if len(portfolio):

        chart = px.pie(
            portfolio,
            names="Ticker",
            values="Quantity",
            hole=0.55,
            title="Portfolio Share Distribution"
        )

        st.plotly_chart(chart, use_container_width=True)

    else:

        st.warning(
            "No holdings available. Add stocks in Portfolio Manager."
        )


# ==========================================================
# 2. COMPANY RESEARCH
# ==========================================================

elif page == "Company Research":

    st.title("Company Research Intelligence")

    company = st.text_input(
        "Company Name",
        "Engro Holdings"
    )

    ticker = st.text_input(
        "Stock Symbol",
        "ENGROH.KA"
    )

    if st.button("Analyze Company"):

        stock = yf.Ticker(ticker)

        try:

            info = stock.info

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Market Capitalization",
                str(info.get("marketCap", "N/A"))
            )

            c2.metric(
                "P/E Ratio",
                str(info.get("trailingPE", "N/A"))
            )

            c3.metric(
                "Price / Book",
                str(info.get("priceToBook", "N/A"))
            )

            st.subheader("Company Information")

            st.write(
                info.get("longBusinessSummary", "Information unavailable.")
            )

        except Exception as e:

            st.error(f"Unable to retrieve company data: {e}")

    st.caption(
        "Third-party data availability depends on ticker coverage. "
        "Verify all company information against official filings."
    )


# ==========================================================
# 3. FUNDAMENTAL ANALYSIS
# ==========================================================

elif page == "Fundamental Analysis":

    st.title("Five-Year Fundamental Analysis")

    st.write(
        "Enter annual financial statement figures "
        "for five-year financial performance analysis."
    )

    years = ["2021", "2022", "2023", "2024", "2025"]

    revenue = []
    profit = []
    assets = []
    equity = []
    debt = []

    for year in years:

        st.subheader(f"Financial Year {year}")

        c1, c2, c3, c4, c5 = st.columns(5)

        revenue.append(
            c1.number_input(
                f"Revenue {year}",
                min_value=0.0,
                key=f"rev{year}"
            )
        )

        profit.append(
            c2.number_input(
                f"Net Profit {year}",
                key=f"profit{year}"
            )
        )

        assets.append(
            c3.number_input(
                f"Assets {year}",
                min_value=0.0,
                key=f"assets{year}"
            )
        )

        equity.append(
            c4.number_input(
                f"Equity {year}",
                key=f"equity{year}"
            )
        )

        debt.append(
            c5.number_input(
                f"Debt {year}",
                key=f"debt{year}"
            )
        )

    if st.button("Generate Fundamental Report"):

        data = pd.DataFrame({
            "Year": years,
            "Revenue": revenue,
            "Net Profit": profit,
            "Assets": assets,
            "Equity": equity,
            "Debt": debt
        })

        data["Net Profit Margin %"] = (
            data["Net Profit"] /
            data["Revenue"].replace(0, np.nan)
        ) * 100

        data["ROA %"] = (
            data["Net Profit"] /
            data["Assets"].replace(0, np.nan)
        ) * 100

        data["ROE %"] = (
            data["Net Profit"] /
            data["Equity"].replace(0, np.nan)
        ) * 100

        data["Debt to Equity"] = (
            data["Debt"] /
            data["Equity"].replace(0, np.nan)
        )

        st.dataframe(
            data.round(2),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Revenue and Profitability Trends")

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=years,
                y=revenue,
                name="Revenue"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=years,
                y=profit,
                name="Net Profit",
                mode="lines+markers"
            )
        )

        st.plotly_chart(fig, use_container_width=True)

        st.download_button(
            "Download Fundamental Report",
            data.to_csv(index=False),
            file_name="fundamental_analysis.csv",
            mime="text/csv"
        )


# ==========================================================
# 4. VALUATION LAB
# ==========================================================

elif page == "Valuation Lab":

    st.title("Intrinsic Valuation Engine")

    st.subheader("Discounted Cash Flow Valuation")

    c1, c2, c3 = st.columns(3)

    fcf = c1.number_input(
        "Latest Free Cash Flow",
        min_value=0.0,
        value=100000000.0
    )

    growth = c2.number_input(
        "Expected Growth %",
        value=8.0
    ) / 100

    wacc = c3.number_input(
        "WACC %",
        value=15.0
    ) / 100

    c4, c5, c6 = st.columns(3)

    terminal_growth = c4.number_input(
        "Terminal Growth %",
        value=4.0
    ) / 100

    years = c5.number_input(
        "Forecast Years",
        min_value=1,
        max_value=20,
        value=5
    )

    shares = c6.number_input(
        "Shares Outstanding",
        min_value=1.0,
        value=10000000.0
    )

    net_debt = st.number_input(
        "Net Debt",
        value=0.0
    )

    if st.button("Calculate Intrinsic Value"):

        try:

            equity_value, intrinsic_value = calculate_dcf(
                fcf,
                growth,
                wacc,
                terminal_growth,
                years,
                shares,
                net_debt
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Equity Value",
                format_pkr(equity_value)
            )

            c2.metric(
                "Intrinsic Value Per Share",
                format_pkr(intrinsic_value)
            )

        except Exception as e:

            st.error(str(e))

    st.divider()

    st.subheader("Dividend Discount Model")

    d0 = st.number_input(
        "Latest Dividend Per Share",
        value=10.0
    )

    g = st.number_input(
        "Dividend Growth %",
        value=5.0
    ) / 100

    r = st.number_input(
        "Required Return %",
        value=15.0
    ) / 100

    if st.button("Calculate DDM"):

        if r > g:

            d1 = d0 * (1 + g)

            value = d1 / (r - g)

            st.success(
                f"Intrinsic Value Per Share: {format_pkr(value)}"
            )

        else:

            st.error(
                "Required return must be greater than growth."
            )


# ==========================================================
# 5. PORTFOLIO MANAGER
# ==========================================================

elif page == "Portfolio Manager":

    st.title("Smart Portfolio Management")

    st.subheader("Add Investment")

    with st.form("portfolio_form"):

        c1, c2, c3 = st.columns(3)

        ticker = c1.text_input("Ticker")

        quantity = c2.number_input(
            "Quantity",
            min_value=0.0
        )

        average_cost = c3.number_input(
            "Average Purchase Price",
            min_value=0.0
        )

        current_price = st.number_input(
            "Current Market Price",
            min_value=0.0
        )

        sector = st.selectbox(
            "Sector",
            [
                "Banking",
                "Fertilizer",
                "Cement",
                "Technology",
                "Oil & Gas",
                "Textile",
                "Other"
            ]
        )

        submitted = st.form_submit_button(
            "Add to Portfolio"
        )

        if submitted:

            if ticker.strip() and quantity > 0:

                new_row = pd.DataFrame([{
                    "Ticker": ticker.upper(),
                    "Quantity": quantity,
                    "Average Cost": average_cost,
                    "Current Price": current_price,
                    "Sector": sector
                }])

                st.session_state.portfolio = pd.concat(
                    [
                        st.session_state.portfolio,
                        new_row
                    ],
                    ignore_index=True
                )

                st.success("Investment added successfully.")

            else:

                st.error("Enter a ticker and positive quantity.")

    portfolio = st.session_state.portfolio

    if len(portfolio):

        portfolio["Market Value"] = (
            portfolio["Quantity"] *
            portfolio["Current Price"]
        )

        portfolio["Investment Cost"] = (
            portfolio["Quantity"] *
            portfolio["Average Cost"]
        )

        portfolio["Profit/Loss"] = (
            portfolio["Market Value"] -
            portfolio["Investment Cost"]
        )

        portfolio["Return %"] = (
            portfolio["Profit/Loss"] /
            portfolio["Investment Cost"].replace(0, np.nan)
        ) * 100

        st.subheader("Portfolio Holdings")

        st.dataframe(
            portfolio,
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "Total Portfolio Value",
            format_pkr(portfolio["Market Value"].sum())
        )

        st.metric(
            "Total Unrealized Profit/Loss",
            format_pkr(portfolio["Profit/Loss"].sum())
        )

        if st.button("Clear Portfolio"):
            st.session_state.portfolio = pd.DataFrame(
                columns=[
                    "Ticker", "Quantity",
                    "Average Cost", "Current Price", "Sector"
                ]
            )
            st.rerun()

    else:

        st.info("Your portfolio is currently empty.")


# ==========================================================
# 6. TECHNICAL INTELLIGENCE
# ==========================================================

elif page == "Technical Intelligence":

    st.title("Technical Analysis Engine")

    ticker = st.text_input(
        "Enter Stock Symbol",
        "ENGROH.KA"
    )

    period = st.selectbox(
        "Analysis Period",
        ["6mo", "1y", "2y", "5y"]
    )

    if st.button("Run Technical Analysis"):

        data = get_stock_data(ticker, period)

        if data.empty:

            st.error("Market data unavailable for this symbol.")

        else:

            data["SMA20"] = data["Close"].rolling(20).mean()

            data["SMA50"] = data["Close"].rolling(50).mean()

            data["RSI"] = calculate_rsi(data["Close"])

            ema12 = data["Close"].ewm(span=12).mean()

            ema26 = data["Close"].ewm(span=26).mean()

            data["MACD"] = ema12 - ema26

            data["Signal"] = data["MACD"].ewm(span=9).mean()

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["Close"],
                    name="Price"
                )
            )

            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["SMA20"],
                    name="SMA 20"
                )
            )

            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data["SMA50"],
                    name="SMA 50"
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Latest Price",
                format_pkr(float(data["Close"].iloc[-1]))
            )

            c2.metric(
                "RSI",
                round(float(data["RSI"].iloc[-1]), 2)
            )

            c3.metric(
                "MACD",
                round(float(data["MACD"].iloc[-1]), 3)
            )

            st.subheader("Technical Indicator Data")

            st.dataframe(
                data.tail(20),
                use_container_width=True
            )

            st.caption(
                "Indicators are historical signals, not guaranteed trading signals."
            )


# ==========================================================
# 7. RISK MANAGEMENT
# ==========================================================

elif page == "Risk Management":

    st.title("Portfolio Risk Intelligence")

    uploaded = st.file_uploader(
        "Upload CSV containing a 'return' column",
        type=["csv"]
    )

    if uploaded:

        df = pd.read_csv(uploaded)

        if "return" not in df.columns:

            st.error("CSV must contain a column named return.")

        else:

            metrics = calculate_risk(df["return"])

            if metrics:

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Annual Volatility",
                    f"{metrics['Volatility']*100:.2f}%"
                )

                c2.metric(
                    "Historical VaR",
                    f"{metrics['VaR']*100:.2f}%"
                )

                c3.metric(
                    "Historical CVaR",
                    f"{metrics['CVaR']*100:.2f}%"
                )

                c4.metric(
                    "Maximum Drawdown",
                    f"{metrics['Maximum Drawdown']*100:.2f}%"
                )

                st.json(metrics)

    else:

        st.info(
            "Upload portfolio historical returns to calculate risk."
        )


# ==========================================================
# 8. NEWS INTELLIGENCE
# ==========================================================

elif page == "News Intelligence":

    st.title("Company News Intelligence")

    query = st.text_input(
        "Company or Market Keywords",
        "Pakistan Stock Exchange"
    )

    if st.button("Search Latest News"):

        try:

            url = (
                "https://news.google.com/rss/search?q="
                + urllib.parse.quote(query)
                + "&hl=en-PK&gl=PK&ceid=PK:en"
            )

            feed = feedparser.parse(url)

            if feed.entries:

                for item in feed.entries[:15]:

                    st.markdown(
                        f"### [{item.title}]({item.link})"
                    )

                    st.caption(
                        item.get("published", "Publication date unavailable")
                    )

                    st.divider()

            else:

                st.info("No news articles found.")

        except Exception as e:

            st.error(str(e))


# ==========================================================
# 9. MACRO INTELLIGENCE
# ==========================================================

elif page == "Macro Intelligence":

    st.title("Macroeconomic Scenario Intelligence")

    st.write(
        "Evaluate how macroeconomic changes could affect a sector."
    )

    c1, c2, c3 = st.columns(3)

    interest = c1.slider(
        "Interest Rate Change (%)",
        -5.0,
        5.0,
        1.0
    )

    inflation = c2.slider(
        "Inflation Change (%)",
        -5.0,
        10.0,
        2.0
    )

    currency = c3.slider(
        "PKR Depreciation (%)",
        -20.0,
        30.0,
        5.0
    )

    sector = st.selectbox(
        "Sector",
        [
            "Banking",
            "Fertilizer",
            "Cement",
            "Technology",
            "Textile",
            "Oil & Gas"
        ]
    )

    if st.button("Analyze Macro Scenario"):

        st.subheader("Scenario Summary")

        st.write("Selected Sector:", sector)

        st.write(
            f"Interest rate change: {interest}%"
        )

        st.write(
            f"Inflation change: {inflation}%"
        )

        st.write(
            f"Currency change: {currency}%"
        )

        st.warning(
            "These are scenario inputs, not an economic forecast. "
            "Company-specific sensitivity coefficients are not yet calibrated."
        )


# ==========================================================
# 10. INVESTMENT STRATEGY
# ==========================================================

elif page == "Investment Strategy":

    st.title("Investment Strategy Intelligence")

    ticker = st.text_input(
        "Company / Stock",
        "ENGROH"
    )

    horizon = st.selectbox(
        "Investment Horizon",
        [
            "Short Term",
            "Medium Term",
            "Long Term"
        ]
    )

    risk_profile = st.selectbox(
        "Risk Profile",
        [
            "Conservative",
            "Moderate",
            "Aggressive"
        ]
    )

    if st.button("Generate Strategy Framework"):

        st.subheader("Research Decision Framework")

        st.write("Company:", ticker)

        st.write("Investment Horizon:", horizon)

        st.write("Risk Profile:", risk_profile)

        st.markdown("""
        **Fundamental Review**
        - Revenue and earnings growth
        - Profit margins and return ratios
        - Debt and liquidity position
        - Operating cash flow

        **Valuation Review**
        - DCF intrinsic value
        - P/E and P/B peer comparison
        - Margin of safety

        **Technical Review**
        - Price trend
        - Moving averages
        - RSI and MACD

        **Risk Review**
        - Market volatility
        - Sector exposure
        - Economic conditions
        - Company-specific news

        **Final Step:** Human analyst reviews all evidence before making an investment decision.
        """)

        st.info(
            "This is a rules-based research framework, not an AI-generated "
            "buy/sell recommendation."
        )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.markdown("""
<center>

**EQUITY INTELLIGENCE X**

Investment Research • Portfolio Intelligence • Risk Analytics

<small>
Academic / prototype platform. Not a broker or a guarantee of investment returns.
</small>

</center>
""", unsafe_allow_html=True)
