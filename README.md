# Intelligent Business Analyst

A sophisticated multi-agent system for analyzing company reports, generating insights, KPI dashboards, and investment summaries using AI.

## ✨ New! Interactive Web Dashboard

🎉 **Enhanced dashboard with AI-powered summaries and stock comparison!**

**New Features:**

- 📝 **AI-Powered Stock Summary** - Get comprehensive analysis with investment outlook
- 📊 **Multi-Stock Comparison** - Compare stocks side-by-side (e.g., AMZN vs GOOGL)
- 📈 **Real-time Interactive Charts** - Professional visualizations with zoom/pan

```bash
# Launch the interactive dashboard
./run_dashboard.sh
```

Visit `http://localhost:8501` for a beautiful, interactive stock analysis experience!

## �🎯 Features

- **🌐 Interactive Web Dashboard** (NEW!)

  - Real-time stock data visualization
  - Professional candlestick charts
  - Technical analysis with moving averages
  - Financial ratios visualization
  - Performance analytics
  - Data export capabilities

- **Multi-Agent Architecture**: Specialized agents working together for comprehensive analysis

  - **Router Agent**: Intelligently routes tasks to appropriate agents
  - **Financial Extractor (Agent A)**: Parses tables and metrics from PDF reports
  - **Risk & Sentiment Analyst (Agent B)**: NLP-based tone and risk analysis
  - **KPI Visualizer (Agent C)**: Creates charts and visual dashboards

- **Advanced Capabilities**:
  - PDF report parsing and data extraction
  - Financial metrics extraction (Revenue, Profit, EPS, Margins, etc.)
  - Risk assessment and sentiment analysis
  - Automated KPI dashboard generation
  - Executive summary creation
  - Live market data integration
  - Interactive visualizations

## 📋 Requirements

- Python 3.8+
- OpenAI API key
- Optional: Alpha Vantage API key for additional market data

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd Financial_Analyst

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys
```

### 2. Configure API Keys

Edit `.env` file:

```bash
OPENAI_API_KEY=your_openai_api_key_here
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here  # Optional
```

### 3. Run Analysis

**Option A: Interactive Web Dashboard (Recommended)**

```bash
# Launch the dashboard
chmod +x run_dashboard.sh
./run_dashboard.sh

# Or run directly
streamlit run app.py
```

Then:

1. Open your browser to `http://localhost:8501`
2. Enter a stock ticker (e.g., AAPL, NVDA, TSLA)
3. Click "Analyze Stock"
4. Explore interactive charts and insights!

**Option B: Command Line Analysis**

**Analyze a PDF Report:**

```bash
# Comprehensive analysis
python main.py --pdf path/to/financial_report.pdf --comprehensive

# Specific query
python main.py --pdf path/to/report.pdf --query "What are the main revenue drivers?"

# Risk-focused analysis
python main.py --pdf path/to/report.pdf --query "Analyze the risk factors"
```

````

**Analyze a Company by Ticker:**

```bash
python main.py --ticker AAPL
python main.py --ticker GOOGL
````

## 📁 Project Structure

```
Financial_Analyst/
├── main.py                 # Main orchestration script
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create from .env.example)
│
├── agents/                # Specialized AI agents
│   ├── __init__.py
│   ├── router_agent.py           # Routes tasks to appropriate agents
│   ├── financial_extractor.py    # Extracts financial data from PDFs
│   ├── risk_analyst.py           # Analyzes risks and sentiment
│   └── kpi_visualizer.py         # Creates visualizations
│
├── tools/                 # Utility tools and APIs
│   ├── __init__.py
│   └── financial_tools.py        # Financial data APIs and utilities
│
├── data/                  # Input data directory
│   └── (place your PDF reports here)
│
└── output/                # Analysis results
    ├── charts/            # Generated visualizations
    └── reports/           # Text reports and summaries
```

## 🔧 System Architecture

### Agent Workflow

```
User Query → Router Agent
                ↓
    ┌───────────┴───────────┐
    ↓                       ↓
Financial Extractor    Risk Analyst
    (Agent A)            (Agent B)
    ↓                       ↓
    └───────────┬───────────┘
                ↓
         KPI Visualizer
           (Agent C)
                ↓
      Executive Summary
         (LLM Generated)
```

### Component Details

#### Router Agent

- Analyzes user queries and document content
- Determines which agents to activate
- Creates execution plan for optimal workflow
- Supports single-task and multi-task routing

#### Financial Extractor (Agent A)

- PDF text extraction using multiple methods
- Table extraction and parsing
- Pattern-based metric extraction
- LLM-enhanced data extraction
- Export to Excel/CSV

#### Risk & Sentiment Analyst (Agent B)

- Risk keyword detection and categorization
- Sentiment analysis (positive/negative/neutral)
- Tone analysis (confident/uncertain/cautious)
- Concern and opportunity extraction
- LLM-based deep risk assessment
- Risk scoring (0-10 scale)

#### KPI Visualizer (Agent C)

- Static charts (matplotlib)
- Interactive dashboards (plotly)
- Multi-metric visualization
- Custom chart generation
- Automated layout and styling

## 💡 Usage Examples

### Example 1: Comprehensive PDF Analysis

```python
from main import IntelligentBusinessAnalyst

# Initialize the system
analyst = IntelligentBusinessAnalyst()

# Analyze a quarterly report
results = analyst.analyze_document(
    pdf_path="data/Q4_2023_Report.pdf",
    comprehensive=True
)

# Print executive summary
analyst.print_summary()

# Access specific results
print(f"Risk Score: {results['risk_analysis']['overall_score']}/10")
print(f"Charts created: {len(results['visualizations'])}")
```

### Example 2: Risk-Focused Analysis

```python
analyst = IntelligentBusinessAnalyst()

results = analyst.analyze_document(
    pdf_path="data/annual_report.pdf",
    user_query="Identify and analyze all risk factors mentioned in the report"
)

# Access risk analysis
risk_data = results['risk_analysis']
print(f"Risk density: {risk_data['risk_assessment']['risk_density']:.2f} per 1000 words")
print(f"Sentiment: {risk_data['sentiment_analysis']['overall']}")
```

### Example 3: Live Market Data Analysis

```python
analyst = IntelligentBusinessAnalyst()

# Analyze a company using live data
results = analyst.analyze_company(
    ticker_symbol="AAPL"
)

print(results['summary'])
```

### Example 4: Custom Agent Usage

```python
from agents import FinancialExtractor, RiskAnalyst, KPIVisualizer

# Use individual agents
extractor = FinancialExtractor()
data = extractor.extract_from_pdf("report.pdf")

# Analyze risks
risk_analyst = RiskAnalyst()
risk_report = risk_analyst.analyze(data['text_content'])
print(risk_analyst.generate_report())

# Create visualizations
visualizer = KPIVisualizer()
charts = visualizer.create_dashboard(data)
```

## 📊 Output Examples

### Generated Files

After analysis, the system generates:

1. **Executive Summary** (`output/reports/`)

   - Comprehensive overview
   - Key findings and insights
   - Strategic recommendations

2. **Risk Analysis Report** (`output/reports/`)

   - Risk score and level
   - Risk categories
   - Sentiment analysis
   - Key concerns

3. **Extracted Data** (`output/reports/`)

   - Excel file with all tables
   - Structured metrics
   - Context and metadata

4. **Visualizations** (`output/charts/`)
   - Revenue charts
   - Profit analysis
   - Margin comparisons
   - KPI dashboard (static PNG)
   - Interactive dashboard (HTML)

### Sample Output Structure

```
output/
├── charts/
│   ├── revenue_chart.png
│   ├── profit_chart.png
│   ├── margins_chart.png
│   ├── kpi_summary_dashboard.png
│   └── interactive_dashboard.html
│
└── reports/
    ├── Q4_2023_Report_summary_20250131_143022.txt
    ├── Q4_2023_Report_risk_20250131_143022.txt
    └── Q4_2023_Report_data_20250131_143022.xlsx
```

## 🛠️ Advanced Configuration

### Custom Risk Keywords

Edit `config.py` to customize risk detection:

```python
RISK_KEYWORDS = [
    "risk", "uncertainty", "volatile",
    "your_custom_keyword"
]
```

### KPI Categories

Customize KPI extraction in `config.py`:

```python
KPI_CATEGORIES = {
    "profitability": ["revenue", "profit", "margin"],
    "custom_category": ["custom_metric1", "custom_metric2"]
}
```

### Model Configuration

Adjust OpenAI model settings in `.env`:

```bash
OPENAI_MODEL=gpt-4-turbo-preview
TEMPERATURE=0.3
MAX_TOKENS=2000
```

## 🔍 API Integration

### Financial Data APIs

The system integrates with:

1. **yfinance** - Yahoo Finance (free, no API key needed)

   - Stock prices
   - Company information
   - Financial statements

2. **Alpha Vantage** (optional, API key required)
   - Additional market data
   - Technical indicators
   - More detailed fundamentals

### Adding Custom APIs

Extend `tools/financial_tools.py`:

```python
class FinancialDataAPI:
    def get_custom_data(self, symbol: str):
        # Your custom API integration
        pass
```

## 📈 Performance Tips

1. **Large PDFs**: The system processes PDFs in chunks. For very large files, consider preprocessing.

2. **API Rate Limits**:

   - OpenAI: Be mindful of token limits
   - Alpha Vantage: Free tier has 5 calls/minute limit

3. **Memory**: Complex visualizations may require sufficient RAM

4. **Speed**: Enable parallel processing by using `comprehensive=True`

## 🐛 Troubleshooting

### Common Issues

**Import Errors:**

```bash
# Install missing packages
pip install -r requirements.txt
```

**PDF Extraction Fails:**

- Ensure PDF is not encrypted
- Try different PDF (some PDFs have complex layouts)
- Check if file path is correct

**OpenAI API Errors:**

- Verify API key in `.env`
- Check API credit balance
- Ensure model name is correct

**No Visualizations:**

- Check if `output/charts/` directory exists
- Verify matplotlib/plotly installation
- Ensure data contains numeric values

## 📚 Dependencies

Core dependencies:

- `openai` - LLM integration
- `pandas` - Data processing
- `PyPDF2` / `pdfplumber` - PDF extraction
- `matplotlib` / `plotly` - Visualizations
- `yfinance` - Market data
- `textblob` - NLP sentiment analysis

See `requirements.txt` for complete list.

## 🤝 Contributing

To extend the system:

1. Add new agents in `agents/` directory
2. Implement tool nodes in `tools/`
3. Update router logic in `router_agent.py`
4. Add new visualizations in `kpi_visualizer.py`

## 📄 License

This project is for educational and research purposes.

## 🙏 Acknowledgments

- OpenAI for GPT models
- Yahoo Finance for market data
- Python open-source community

## 📞 Support

For issues or questions:

1. Check the troubleshooting section
2. Review the code documentation
3. Examine the example outputs

---

**Built with ❤️ using Python and AI**
