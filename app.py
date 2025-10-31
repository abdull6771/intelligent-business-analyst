"""
Streamlit Web Application for Intelligent Business Analyst
Professional Stock Market Dashboard with Interactive Visualizations
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents import RiskAnalyst
from tools import FinancialDataAPI, PandasUtilities
import config

# Page configuration
st.set_page_config(
    page_title="Intelligent Business Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-positive {
        color: #06A77D;
        font-weight: bold;
    }
    .metric-negative {
        color: #D62828;
        font-weight: bold;
    }
    h1 {
        color: #1E3A8A;
        font-weight: 700;
    }
    h2 {
        color: #2E86AB;
        font-weight: 600;
    }
    h3 {
        color: #374151;
        font-weight: 600;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #f0f2f6;
        border-radius: 5px 5px 0 0;
        padding: 10px 20px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2E86AB;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def get_stock_data(ticker: str, period: str = "1y"):
    """Fetch stock data with caching"""
    api = FinancialDataAPI()
    return api.get_stock_data(ticker, period)


@st.cache_data(ttl=3600)
def get_company_info(ticker: str):
    """Fetch company information with caching"""
    api = FinancialDataAPI()
    return api.get_company_info(ticker)


@st.cache_data(ttl=3600)
def get_financial_ratios(ticker: str):
    """Calculate financial ratios with caching"""
    api = FinancialDataAPI()
    return api.calculate_financial_ratios(ticker)


@st.cache_data(ttl=3600)
def get_financial_statements(ticker: str):
    """Get financial statements with caching"""
    api = FinancialDataAPI()
    return api.get_financial_statements(ticker)


def create_stock_price_chart(stock_data: pd.DataFrame, ticker: str):
    """Create interactive stock price chart with volume"""
    fig = make_subplots(
        rows=2, cols=1,
        row_heights=[0.7, 0.3],
        subplot_titles=(f'{ticker} Stock Price', 'Trading Volume'),
        vertical_spacing=0.1,
        specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
    )
    
    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=stock_data.index,
            open=stock_data['Open'],
            high=stock_data['High'],
            low=stock_data['Low'],
            close=stock_data['Close'],
            name='Price',
            increasing_line_color='#06A77D',
            decreasing_line_color='#D62828'
        ),
        row=1, col=1
    )
    
    # Volume bars
    colors = ['#06A77D' if close >= open else '#D62828' 
              for close, open in zip(stock_data['Close'], stock_data['Open'])]
    
    fig.add_trace(
        go.Bar(
            x=stock_data.index,
            y=stock_data['Volume'],
            name='Volume',
            marker_color=colors,
            opacity=0.7
        ),
        row=2, col=1
    )
    
    # Update layout
    fig.update_layout(
        height=700,
        showlegend=True,
        xaxis_rangeslider_visible=False,
        hovermode='x unified',
        template='plotly_white',
        font=dict(family="Arial, sans-serif", size=12)
    )
    
    fig.update_xaxes(title_text="Date", row=2, col=1)
    fig.update_yaxes(title_text="Price ($)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    
    return fig


def create_performance_metrics_chart(stock_data: pd.DataFrame):
    """Create performance metrics visualization"""
    # Calculate returns
    stock_data['Daily_Return'] = stock_data['Close'].pct_change() * 100
    stock_data['Cumulative_Return'] = (1 + stock_data['Close'].pct_change()).cumprod() - 1
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Cumulative Returns', 'Daily Returns Distribution')
    )
    
    # Cumulative returns
    fig.add_trace(
        go.Scatter(
            x=stock_data.index,
            y=stock_data['Cumulative_Return'] * 100,
            mode='lines',
            name='Cumulative Return',
            line=dict(color='#2E86AB', width=3),
            fill='tozeroy',
            fillcolor='rgba(46, 134, 171, 0.2)'
        ),
        row=1, col=1
    )
    
    # Daily returns histogram
    fig.add_trace(
        go.Histogram(
            x=stock_data['Daily_Return'].dropna(),
            name='Daily Returns',
            marker_color='#F77F00',
            nbinsx=50
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        template='plotly_white'
    )
    
    fig.update_xaxes(title_text="Date", row=1, col=1)
    fig.update_yaxes(title_text="Cumulative Return (%)", row=1, col=1)
    fig.update_xaxes(title_text="Daily Return (%)", row=1, col=2)
    fig.update_yaxes(title_text="Frequency", row=1, col=2)
    
    return fig


def create_financial_ratios_chart(ratios: dict):
    """Create financial ratios visualization"""
    if not ratios:
        return None
    
    # Organize ratios by category
    categories = {
        'Profitability': {
            'Profit Margin': ratios.get('profit_margin', 0) * 100,
            'Operating Margin': ratios.get('operating_margin', 0) * 100,
            'ROE': ratios.get('roe', 0) * 100,
            'ROA': ratios.get('roa', 0) * 100
        },
        'Valuation': {
            'P/E Ratio': ratios.get('pe_ratio', 0),
            'P/B Ratio': ratios.get('pb_ratio', 0),
            'P/S Ratio': ratios.get('ps_ratio', 0)
        },
        'Leverage': {
            'Debt/Equity': ratios.get('debt_to_equity', 0) / 100 if ratios.get('debt_to_equity', 0) > 10 else ratios.get('debt_to_equity', 0),
            'Current Ratio': ratios.get('current_ratio', 0)
        }
    }
    
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=list(categories.keys()),
        specs=[[{'type': 'bar'}, {'type': 'bar'}, {'type': 'bar'}]]
    )
    
    colors = ['#2E86AB', '#06A77D', '#F77F00']
    
    for idx, (category, metrics) in enumerate(categories.items(), 1):
        metric_names = list(metrics.keys())
        metric_values = list(metrics.values())
        
        fig.add_trace(
            go.Bar(
                x=metric_names,
                y=metric_values,
                name=category,
                marker_color=colors[idx-1],
                text=[f'{v:.2f}' for v in metric_values],
                textposition='outside',
                showlegend=False
            ),
            row=1, col=idx
        )
    
    fig.update_layout(
        height=400,
        template='plotly_white',
        font=dict(size=10)
    )
    
    return fig


def generate_stock_summary(ticker: str, company_info: dict, stock_data: pd.DataFrame, ratios: dict):
    """Generate comprehensive AI-powered stock summary"""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=config.OPENAI_API_KEY)
        
        # Prepare summary data
        current_price = stock_data['Close'].iloc[-1]
        price_change = ((stock_data['Close'].iloc[-1] / stock_data['Close'].iloc[0]) - 1) * 100
        volatility = stock_data['Close'].pct_change().std() * 100
        
        # Determine outlook based on metrics
        outlook_indicator = "Neutral"
        if price_change > 15 and volatility < 3:
            outlook_indicator = "Bullish"
        elif price_change < -10 or volatility > 5:
            outlook_indicator = "Bearish"
        
        summary_prompt = f"""Provide a comprehensive investment analysis for {ticker} ({company_info.get('name', 'N/A')}):

Current Metrics:
- Price: ${current_price:.2f}
- Period Return: {price_change:.2f}%
- Volatility: {volatility:.2f}%
- Sector: {company_info.get('sector', 'N/A')}
- Industry: {company_info.get('industry', 'N/A')}
- Market Cap: ${company_info.get('market_cap', 0) / 1e9:.2f}B
- P/E Ratio: {company_info.get('pe_ratio', 0):.2f}
- Profit Margin: {ratios.get('profit_margin', 0) * 100:.2f}%

Provide a concise analysis covering:
1. Business Overview (2 sentences about the company's main business)
2. Performance Analysis (comment on the {price_change:.1f}% return and {volatility:.1f}% volatility)
3. Key Strengths (2-3 financial highlights)
4. Risk Factors (2-3 concerns to monitor)
5. Investment Outlook ({outlook_indicator} - explain why in 1-2 sentences)

Keep it professional and data-driven, about 200-250 words total."""

        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a professional financial analyst providing investment analysis. Be concise, data-driven, and balanced in your assessment."},
                {"role": "user", "content": summary_prompt}
            ],
            temperature=0.3,
            max_tokens=800
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        # Return a basic summary if AI fails
        current_price = stock_data['Close'].iloc[-1]
        price_change = ((stock_data['Close'].iloc[-1] / stock_data['Close'].iloc[0]) - 1) * 100
        volatility = stock_data['Close'].pct_change().std() * 100
        
        return f"""**{company_info.get('name', ticker)}** operates in the {company_info.get('sector', 'N/A')} sector.

**Performance:** The stock shows a {price_change:.2f}% return over the period with {volatility:.2f}% volatility.

**Valuation:** Trading at ${current_price:.2f} with a market cap of ${company_info.get('market_cap', 0) / 1e9:.2f}B and P/E ratio of {company_info.get('pe_ratio', 0):.2f}.

**Key Metrics:** Profit margin of {ratios.get('profit_margin', 0) * 100:.2f}% indicates {'strong' if ratios.get('profit_margin', 0) > 0.15 else 'moderate'} profitability.

**Note:** AI-powered analysis temporarily unavailable. Showing basic metrics. Error: {str(e)}"""


def create_comparison_chart(tickers_data: dict, metric: str = 'price'):
    """Create comparison chart for multiple stocks"""
    fig = go.Figure()
    
    for ticker, data in tickers_data.items():
        if metric == 'price':
            # Normalize prices to percentage change
            normalized = (data['Close'] / data['Close'].iloc[0] - 1) * 100
            fig.add_trace(go.Scatter(
                x=data.index,
                y=normalized,
                name=ticker,
                mode='lines',
                line=dict(width=3)
            ))
            y_title = "Return (%)"
        elif metric == 'volume':
            fig.add_trace(go.Bar(
                x=data.index,
                y=data['Volume'],
                name=ticker,
                opacity=0.7
            ))
            y_title = "Volume"
    
    fig.update_layout(
        title=f"Stock Comparison - {metric.title()}",
        xaxis_title="Date",
        yaxis_title=y_title,
        height=500,
        hovermode='x unified',
        template='plotly_white',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig


def create_comparison_metrics_table(tickers_data: dict, company_infos: dict):
    """Create comparison table for multiple stocks"""
    comparison_data = []
    
    for ticker, stock_data in tickers_data.items():
        company_info = company_infos.get(ticker, {})
        
        returns = stock_data['Close'].pct_change()
        total_return = ((stock_data['Close'].iloc[-1] / stock_data['Close'].iloc[0]) - 1) * 100
        
        comparison_data.append({
            'Ticker': ticker,
            'Company': company_info.get('name', 'N/A'),
            'Current Price': f"${stock_data['Close'].iloc[-1]:.2f}",
            'Total Return': f"{total_return:.2f}%",
            'Volatility': f"{returns.std() * 100:.2f}%",
            'Market Cap': f"${company_info.get('market_cap', 0) / 1e9:.2f}B",
            'P/E Ratio': f"{company_info.get('pe_ratio', 0):.2f}",
            'Sector': company_info.get('sector', 'N/A')
        })
    
    return pd.DataFrame(comparison_data)


def create_moving_averages_chart(stock_data: pd.DataFrame, ticker: str):
    """Create moving averages chart"""
    # Calculate moving averages
    stock_data['MA20'] = stock_data['Close'].rolling(window=20).mean()
    stock_data['MA50'] = stock_data['Close'].rolling(window=50).mean()
    stock_data['MA200'] = stock_data['Close'].rolling(window=200).mean()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=stock_data.index,
        y=stock_data['Close'],
        name='Close Price',
        line=dict(color='#1E3A8A', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=stock_data.index,
        y=stock_data['MA20'],
        name='20-Day MA',
        line=dict(color='#06A77D', width=2, dash='dash')
    ))
    
    fig.add_trace(go.Scatter(
        x=stock_data.index,
        y=stock_data['MA50'],
        name='50-Day MA',
        line=dict(color='#F77F00', width=2, dash='dash')
    ))
    
    fig.add_trace(go.Scatter(
        x=stock_data.index,
        y=stock_data['MA200'],
        name='200-Day MA',
        line=dict(color='#D62828', width=2, dash='dash')
    ))
    
    fig.update_layout(
        title=f'{ticker} - Moving Averages Analysis',
        height=500,
        xaxis_title='Date',
        yaxis_title='Price ($)',
        hovermode='x unified',
        template='plotly_white',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig


def display_key_metrics(company_info: dict, stock_data: pd.DataFrame):
    """Display key metrics in columns"""
    if not company_info or stock_data is None or stock_data.empty:
        st.warning("Unable to load company metrics")
        return
    
    # Calculate metrics
    current_price = stock_data['Close'].iloc[-1]
    prev_close = stock_data['Close'].iloc[-2] if len(stock_data) > 1 else current_price
    price_change = current_price - prev_close
    price_change_pct = (price_change / prev_close) * 100
    
    # Display metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="Current Price",
            value=f"${current_price:.2f}",
            delta=f"{price_change_pct:+.2f}%"
        )
    
    with col2:
        st.metric(
            label="Market Cap",
            value=f"${company_info.get('market_cap', 0) / 1e9:.2f}B"
        )
    
    with col3:
        st.metric(
            label="P/E Ratio",
            value=f"{company_info.get('pe_ratio', 0):.2f}"
        )
    
    with col4:
        st.metric(
            label="EPS",
            value=f"${company_info.get('eps', 0):.2f}"
        )
    
    with col5:
        dividend_yield = company_info.get('dividend_yield', 0)
        st.metric(
            label="Dividend Yield",
            value=f"{dividend_yield * 100:.2f}%" if dividend_yield else "N/A"
        )


def main():
    """Main application"""
    
    # Header
    st.title("📊 Intelligent Business Analyst Dashboard")
    st.markdown("### Professional Stock Market Analysis & Investment Insights")
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/000000/business-report.png", width=80)
        st.title("Settings")
        
        st.markdown("---")
        st.subheader("📍 Single Stock Analysis")
        
        # Ticker input
        ticker = st.text_input(
            "Stock Ticker Symbol",
            value="AAPL",
            help="Enter a stock ticker (e.g., AAPL, NVDA, GOOGL, MSFT, TSLA)"
        ).upper()
        
        # Time period
        period_options = {
            "1 Month": "1mo",
            "3 Months": "3mo",
            "6 Months": "6mo",
            "1 Year": "1y",
            "2 Years": "2y",
            "5 Years": "5y"
        }
        
        period_label = st.selectbox(
            "Time Period",
            options=list(period_options.keys()),
            index=3
        )
        period = period_options[period_label]
        
        # Analyze button
        analyze_button = st.button("🔍 Analyze Stock", type="primary", use_container_width=True)
        
        # Stock comparison section
        st.markdown("---")
        st.subheader("📊 Compare Stocks")
        
        compare_mode = st.checkbox("Enable Comparison Mode")
        
        comparison_tickers = []
        if compare_mode:
            compare_input = st.text_input(
                "Enter tickers to compare (comma-separated)",
                value="AMZN,GOOGL",
                help="Example: AMZN,GOOGL,MSFT"
            )
            comparison_tickers = [t.strip().upper() for t in compare_input.split(",") if t.strip()]
            
            if ticker not in comparison_tickers:
                comparison_tickers.insert(0, ticker)
            
            st.write(f"Comparing: {', '.join(comparison_tickers)}")
        
        st.markdown("---")
        st.markdown("### About")
        st.info(
            "This dashboard provides comprehensive stock analysis including:\n\n"
            "- 📝 AI-Powered Summary\n"
            "- 📊 Stock Comparison\n"
            "- 📈 Real-time price data\n"
            "- 📉 Technical analysis\n"
            "- 💰 Financial ratios\n"
            "- 📋 Company fundamentals\n"
            "- 📊 Interactive visualizations"
        )
    
    # Main content
    if analyze_button or ticker:
        try:
            with st.spinner(f"Loading data for {ticker}..."):
                # Fetch data
                stock_data = get_stock_data(ticker, period)
                company_info = get_company_info(ticker)
                ratios = get_financial_ratios(ticker)
                
                if stock_data is None or stock_data.empty:
                    st.error(f"❌ Unable to fetch data for {ticker}. Please check the ticker symbol.")
                    return
                
                if company_info is None:
                    st.warning(f"⚠️ Limited data available for {ticker}")
                    company_info = {}
            
            # Company header
            st.markdown("---")
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.header(f"{company_info.get('name', ticker)}")
                st.caption(f"**Sector:** {company_info.get('sector', 'N/A')} | **Industry:** {company_info.get('industry', 'N/A')}")
            
            with col2:
                st.markdown(f"### {ticker}")
                st.caption(f"Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            
            # Key metrics
            st.markdown("---")
            st.subheader("📈 Key Metrics")
            display_key_metrics(company_info, stock_data)
            
            # Tabs for different sections
            st.markdown("---")
            
            # Dynamic tabs based on comparison mode
            if compare_mode and len(comparison_tickers) > 1:
                tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
                    "📝 Summary",
                    "📊 Compare Stocks",
                    "📊 Price Chart",
                    "📉 Technical Analysis",
                    "💰 Financial Ratios",
                    "📋 Fundamentals",
                    "📊 Performance"
                ])
            else:
                tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
                    "� Summary",
                    "�📊 Price Chart",
                    "📉 Technical Analysis",
                    "💰 Financial Ratios",
                    "📋 Fundamentals",
                    "📊 Performance"
                ])
                tab7 = None
            
            # Tab 1: Summary
            with tab1:
                st.subheader(f"📝 AI-Powered Analysis Summary for {ticker}")
                
                with st.spinner("Generating comprehensive analysis..."):
                    summary = generate_stock_summary(ticker, company_info, stock_data, ratios)
                
                st.markdown("#### Executive Summary")
                st.info(summary)
                
                # Quick stats
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("**🏢 Company Profile**")
                    st.write(f"Name: {company_info.get('name', 'N/A')}")
                    st.write(f"Sector: {company_info.get('sector', 'N/A')}")
                    st.write(f"Industry: {company_info.get('industry', 'N/A')}")
                
                with col2:
                    st.markdown("**💹 Current Valuation**")
                    current_price = stock_data['Close'].iloc[-1]
                    st.write(f"Price: ${current_price:.2f}")
                    st.write(f"Market Cap: ${company_info.get('market_cap', 0) / 1e9:.2f}B")
                    st.write(f"P/E Ratio: {company_info.get('pe_ratio', 0):.2f}")
                
                with col3:
                    st.markdown("**📊 Performance**")
                    period_return = ((stock_data['Close'].iloc[-1] / stock_data['Close'].iloc[0]) - 1) * 100
                    volatility = stock_data['Close'].pct_change().std() * 100
                    st.write(f"Period Return: {period_return:.2f}%")
                    st.write(f"Volatility: {volatility:.2f}%")
                    
                    # 52-week range
                    week_52_high = stock_data['Close'].max()
                    week_52_low = stock_data['Close'].min()
                    st.write(f"52W Range: ${week_52_low:.2f} - ${week_52_high:.2f}")
            
            # Tab 2: Comparison (if enabled)
            if compare_mode and len(comparison_tickers) > 1 and tab7 is not None:
                with tab2:
                    st.subheader("📊 Stock Comparison Analysis")
                    
                    with st.spinner("Loading comparison data..."):
                        # Fetch data for all tickers
                        comparison_data = {}
                        comparison_info = {}
                        
                        for comp_ticker in comparison_tickers:
                            try:
                                comp_stock_data = get_stock_data(comp_ticker, period)
                                comp_company_info = get_company_info(comp_ticker)
                                
                                if comp_stock_data is not None and not comp_stock_data.empty:
                                    comparison_data[comp_ticker] = comp_stock_data
                                    comparison_info[comp_ticker] = comp_company_info or {}
                            except Exception as e:
                                st.warning(f"Could not load data for {comp_ticker}: {str(e)}")
                    
                    if len(comparison_data) > 1:
                        # Price performance comparison
                        st.markdown("#### 📈 Price Performance Comparison")
                        fig_compare = create_comparison_chart(comparison_data, 'price')
                        st.plotly_chart(fig_compare, use_container_width=True)
                        
                        # Metrics comparison table
                        st.markdown("#### 📋 Key Metrics Comparison")
                        comparison_df = create_comparison_metrics_table(comparison_data, comparison_info)
                        
                        # Style the dataframe
                        st.dataframe(
                            comparison_df,
                            use_container_width=True,
                            hide_index=True
                        )
                        
                        # Volume comparison
                        st.markdown("#### 📊 Volume Comparison")
                        fig_volume = create_comparison_chart(comparison_data, 'volume')
                        st.plotly_chart(fig_volume, use_container_width=True)
                        
                        # Winner analysis
                        st.markdown("#### 🏆 Performance Leaders")
                        
                        # Calculate returns for each ticker
                        returns_data = []
                        for comp_ticker, comp_data in comparison_data.items():
                            total_return = ((comp_data['Close'].iloc[-1] / comp_data['Close'].iloc[0]) - 1) * 100
                            returns_data.append({'Ticker': comp_ticker, 'Return': total_return})
                        
                        returns_df = pd.DataFrame(returns_data).sort_values('Return', ascending=False)
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            best_performer = returns_df.iloc[0]
                            st.metric(
                                "🥇 Best Performer",
                                best_performer['Ticker'],
                                f"{best_performer['Return']:.2f}%"
                            )
                        
                        with col2:
                            if len(returns_df) > 1:
                                worst_performer = returns_df.iloc[-1]
                                st.metric(
                                    "📉 Worst Performer",
                                    worst_performer['Ticker'],
                                    f"{worst_performer['Return']:.2f}%"
                                )
                        
                        with col3:
                            avg_return = returns_df['Return'].mean()
                            st.metric(
                                "📊 Average Return",
                                f"{avg_return:.2f}%"
                            )
                    else:
                        st.warning("Not enough valid tickers for comparison. Please check ticker symbols.")
                
                # Adjust tab indices for remaining tabs
                tab_price = tab3
                tab_technical = tab4
                tab_ratios = tab5
                tab_fundamentals = tab6
                tab_performance = tab7
            else:
                # No comparison mode
                tab_price = tab2
                tab_technical = tab3
                tab_ratios = tab4
                tab_fundamentals = tab5
                tab_performance = tab6
            
            with tab_price:
                st.subheader(f"{ticker} Stock Price & Volume")
                fig_price = create_stock_price_chart(stock_data, ticker)
                st.plotly_chart(fig_price, use_container_width=True)
                
                # Additional price stats
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("52-Week High", f"${company_info.get('fifty_two_week_high', 0):.2f}")
                with col2:
                    st.metric("52-Week Low", f"${company_info.get('fifty_two_week_low', 0):.2f}")
                with col3:
                    st.metric("Avg Volume", f"{stock_data['Volume'].mean() / 1e6:.2f}M")
                with col4:
                    st.metric("Beta", f"{company_info.get('beta', 0):.2f}")
            
            with tab_technical:
                st.subheader("Technical Analysis - Moving Averages")
                fig_ma = create_moving_averages_chart(stock_data, ticker)
                st.plotly_chart(fig_ma, use_container_width=True)
                
                # Technical indicators summary
                st.markdown("#### Technical Indicators Summary")
                col1, col2 = st.columns(2)
                
                with col1:
                    current_price = stock_data['Close'].iloc[-1]
                    ma20 = stock_data['Close'].rolling(window=20).mean().iloc[-1]
                    ma50 = stock_data['Close'].rolling(window=50).mean().iloc[-1]
                    
                    st.write(f"**Current Price vs MA20:** {'🟢 Above' if current_price > ma20 else '🔴 Below'}")
                    st.write(f"**Current Price vs MA50:** {'🟢 Above' if current_price > ma50 else '🔴 Below'}")
                
                with col2:
                    volatility = stock_data['Close'].pct_change().std() * 100
                    st.write(f"**Daily Volatility:** {volatility:.2f}%")
                    
                    max_dd = ((stock_data['Close'] / stock_data['Close'].cummax()) - 1).min() * 100
                    st.write(f"**Max Drawdown:** {max_dd:.2f}%")
            
            with tab_ratios:
                st.subheader("Financial Ratios Analysis")
                if ratios:
                    fig_ratios = create_financial_ratios_chart(ratios)
                    if fig_ratios:
                        st.plotly_chart(fig_ratios, use_container_width=True)
                    
                    # Detailed ratios table
                    st.markdown("#### Detailed Ratios")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**Profitability Metrics**")
                        st.write(f"Profit Margin: {ratios.get('profit_margin', 0) * 100:.2f}%")
                        st.write(f"Operating Margin: {ratios.get('operating_margin', 0) * 100:.2f}%")
                        st.write(f"ROE: {ratios.get('roe', 0) * 100:.2f}%")
                        st.write(f"ROA: {ratios.get('roa', 0) * 100:.2f}%")
                    
                    with col2:
                        st.markdown("**Valuation Metrics**")
                        st.write(f"P/E Ratio: {ratios.get('pe_ratio', 0):.2f}")
                        st.write(f"P/B Ratio: {ratios.get('pb_ratio', 0):.2f}")
                        st.write(f"P/S Ratio: {ratios.get('ps_ratio', 0):.2f}")
                        st.write(f"Debt/Equity: {ratios.get('debt_to_equity', 0):.2f}")
                else:
                    st.info("Financial ratios not available for this ticker.")
            
            with tab_fundamentals:
                st.subheader("Company Fundamentals")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### Company Information")
                    st.write(f"**Name:** {company_info.get('name', 'N/A')}")
                    st.write(f"**Sector:** {company_info.get('sector', 'N/A')}")
                    st.write(f"**Industry:** {company_info.get('industry', 'N/A')}")
                    st.write(f"**Market Cap:** ${company_info.get('market_cap', 0) / 1e9:.2f}B")
                
                with col2:
                    st.markdown("#### Financial Highlights")
                    st.write(f"**Revenue:** ${company_info.get('revenue', 0) / 1e9:.2f}B")
                    st.write(f"**Profit Margin:** {company_info.get('profit_margin', 0) * 100:.2f}%")
                    st.write(f"**EPS:** ${company_info.get('eps', 0):.2f}")
                    st.write(f"**P/E Ratio:** {company_info.get('pe_ratio', 0):.2f}")
                
                # Try to get financial statements
                st.markdown("---")
                st.markdown("#### Recent Financial Data")
                
                try:
                    statements = get_financial_statements(ticker)
                    if statements and 'income_statement' in statements:
                        income_stmt = statements['income_statement']
                        if not income_stmt.empty:
                            st.dataframe(income_stmt.head(4), use_container_width=True)
                        else:
                            st.info("Financial statements not available")
                    else:
                        st.info("Financial statements not available")
                except:
                    st.info("Financial statements not available")
            
            with tab_performance:
                st.subheader("Performance Analysis")
                fig_performance = create_performance_metrics_chart(stock_data)
                st.plotly_chart(fig_performance, use_container_width=True)
                
                # Performance statistics
                col1, col2, col3 = st.columns(3)
                
                returns = stock_data['Close'].pct_change()
                
                with col1:
                    st.metric(
                        "Total Return",
                        f"{((stock_data['Close'].iloc[-1] / stock_data['Close'].iloc[0]) - 1) * 100:.2f}%"
                    )
                
                with col2:
                    st.metric(
                        "Average Daily Return",
                        f"{returns.mean() * 100:.3f}%"
                    )
                
                with col3:
                    st.metric(
                        "Volatility (Std Dev)",
                        f"{returns.std() * 100:.2f}%"
                    )
                
                # Download data option
                st.markdown("---")
                st.markdown("#### Export Data")
                csv = stock_data.to_csv()
                st.download_button(
                    label="📥 Download Price Data (CSV)",
                    data=csv,
                    file_name=f"{ticker}_stock_data_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")
            st.exception(e)
    
    else:
        # Welcome screen
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.image("https://img.icons8.com/clouds/400/000000/business.png", width=200)
            st.markdown("""
            ## Welcome to Intelligent Business Analyst! 👋
            
            Enter a stock ticker symbol in the sidebar to begin your analysis.
            
            ### 🚀 New Features:
            - **📝 AI-Powered Summary**: Get intelligent analysis of any stock
            - **📊 Stock Comparison**: Compare multiple stocks side-by-side
            - **📈 Interactive Charts**: Zoom, pan, and explore data
            
            ### 💡 Popular Tickers:
            - **AAPL** - Apple Inc.
            - **NVDA** - NVIDIA Corporation
            - **MSFT** - Microsoft Corporation
            - **GOOGL** - Alphabet Inc.
            - **TSLA** - Tesla Inc.
            - **AMZN** - Amazon.com Inc.
            
            ### 📊 Compare Stocks:
            Enable **"Compare Stocks"** mode in the sidebar to analyze:
            - **AMZN vs GOOGL** - E-commerce vs Search
            - **NVDA vs AMD** - GPU competitors
            - **AAPL vs MSFT** - Tech giants
            
            Click **Analyze Stock** to generate a comprehensive dashboard!
            """)


if __name__ == "__main__":
    main()
