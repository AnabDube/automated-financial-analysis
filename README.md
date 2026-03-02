# National Treasury — State Corporation Financial Pipeline

An automated financial analysis and AI insights dashboard for Kenyan state corporations, built with Streamlit and powered by Anthropic's Claude AI.

## 🏛️ Features

- **Multi-Year Financial Analysis**: Analyze 5 years of financial data (2020-2024)
- **Interactive Dashboards**: Professional KPIs, charts, and trend analysis
- **AI-Powered Insights**: Claude AI generates comprehensive financial assessments
- **Multiple Deployment Options**: GitHub, Streamlit Cloud, and Netlify support
- **Synthetic Demo Data**: Pre-loaded with realistic financial data for testing
- **Excel Export**: Download full analysis reports

## 📊 Financial Statements Analyzed

1. **Financial Performance Statement**
   - Revenue from Services
   - Government Grants & Transfers
   - Other Income
   - Total Income & Expenditure
   - Net Surplus/(Deficit)

2. **Statement of Financial Position**
   - Property, Plant & Equipment
   - Intangible Assets
   - Current Assets & Liabilities
   - Equity & Reserves

3. **Cash Flow Statement**
   - Operating, Investing, Financing Activities
   - Net Cash Movement

## 🚀 Deployment Options

### Option 1: Streamlit Cloud (Recommended)
1. Push code to GitHub
2. Connect repository to [Streamlit Cloud](https://streamlit.io/cloud)
3. Add `ANTHROPIC_API_KEY` in Settings → Secrets
4. Deploy automatically

### Option 2: Heroku
1. Push code to GitHub
2. Connect to Heroku
3. Set `ANTHROPIC_API_KEY` in Config Vars
4. Deploy

### Option 3: Netlify
1. Push code to GitHub
2. Connect to Netlify
3. Set `ANTHROPIC_API_KEY` in Environment Variables
4. Deploy

## 📋 Requirements

- Python 3.10+
- Streamlit
- Plotly
- Pandas
- NumPy
- Anthropic API (for AI analysis)

## 🔧 Local Development

```bash
# Clone repository
git clone <your-repo-url>
cd automated-financial-analysis-pipeline

# Install dependencies
pip install -r requirements.txt

# Run locally
streamlit run app.py --server.port 8501
```

## 🤖 AI Analysis

The app uses Anthropic's Claude Sonnet model for:
- Executive summaries
- Performance highlights
- Risk assessments
- Strategic recommendations
- Red flag identification

**Note**: Requires Anthropic API key for full functionality.

## 📁 Project Structure

```
├── app.py              # Main Streamlit application
├── streamlit_app.py    # Streamlit Cloud entry point
├── requirements.txt    # Python dependencies
├── runtime.txt         # Python version for Heroku
├── Procfile           # Heroku deployment config
├── netlify.toml       # Netlify deployment config
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## 🎯 Usage

1. **Demo Mode**: Use synthetic data for immediate testing
2. **Upload Mode**: Upload your own CSV/Excel financial statements
3. **AI Analysis**: Generate comprehensive reports with Claude AI
4. **Export**: Download analysis as Excel files

## 🛡️ Security

- API keys stored in environment variables
- Synthetic data for safe testing
- No sensitive data stored locally

## 📈 Key Metrics Tracked

- **Profitability**: Net Surplus Margin, ROA, ROE
- **Liquidity**: Current Ratio, Quick Ratio
- **Leverage**: Debt-to-Equity, Debt-to-Assets
- **Cash Flow**: Operating CF Margin

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Submit pull request

## 📄 License

This project is licensed under the MIT License.

## 🏢 National Treasury of Kenya

This application is designed for use by the National Treasury of Kenya for monitoring and analyzing state corporation financial performance.

---

**Built with ❤️ for financial transparency and accountability**