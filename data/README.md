# Data Directory

Place your PDF financial reports here for analysis.

Supported formats:

- PDF (financial reports, annual reports, quarterly reports)
- Company earnings reports
- SEC filings (10-K, 10-Q)

Example usage:

```bash
# Place your PDF here
cp ~/Downloads/company_report.pdf ./

# Run analysis
python ../main.py --pdf company_report.pdf --comprehensive
```

## Sample Data Sources

You can download real financial reports from:

1. **Company Investor Relations Pages**

   - Go to any public company's website
   - Navigate to Investor Relations
   - Download quarterly or annual reports

2. **SEC EDGAR Database**

   - Visit: https://www.sec.gov/edgar/searchedgar/companysearch.html
   - Search for any company
   - Download 10-K or 10-Q filings

3. **Examples:**
   - Apple: https://investor.apple.com/
   - Microsoft: https://www.microsoft.com/en-us/Investor
   - Tesla: https://ir.tesla.com/

## Privacy Note

This directory is included in `.gitignore` to prevent accidentally committing sensitive financial documents.
