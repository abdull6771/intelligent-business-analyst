"""
Tool Nodes - Utilities for financial data APIs and processing
"""
import os
from typing import Dict, List, Optional
import requests
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import config

class FinancialDataAPI:
    """
    Interface to various financial data APIs
    """
    
    def __init__(self):
        self.alpha_vantage_key = config.ALPHA_VANTAGE_API_KEY
        
    def get_stock_data(self, symbol: str, period: str = "1y") -> Optional[pd.DataFrame]:
        """
        Get stock price data using yfinance
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
            period: Time period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max')
            
        Returns:
            DataFrame with stock data or None if failed
        """
        try:
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            return data
        except Exception as e:
            print(f"Error fetching stock data for {symbol}: {e}")
            return None
    
    def get_company_info(self, symbol: str) -> Optional[Dict]:
        """
        Get company information and fundamentals
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary with company info or None if failed
        """
        try:
            stock = yf.Ticker(symbol)
            info = stock.info
            
            # Extract key metrics
            company_data = {
                'name': info.get('longName', ''),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'market_cap': info.get('marketCap', 0),
                'revenue': info.get('totalRevenue', 0),
                'profit_margin': info.get('profitMargins', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'eps': info.get('trailingEps', 0),
                'dividend_yield': info.get('dividendYield', 0),
                'beta': info.get('beta', 0),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh', 0),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow', 0),
                'current_price': info.get('currentPrice', 0)
            }
            
            return company_data
            
        except Exception as e:
            print(f"Error fetching company info for {symbol}: {e}")
            return None
    
    def get_financial_statements(self, symbol: str) -> Dict[str, pd.DataFrame]:
        """
        Get financial statements (income statement, balance sheet, cash flow)
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary containing DataFrames for each statement
        """
        try:
            stock = yf.Ticker(symbol)
            
            statements = {
                'income_statement': stock.financials,
                'balance_sheet': stock.balance_sheet,
                'cash_flow': stock.cashflow,
                'quarterly_financials': stock.quarterly_financials
            }
            
            return statements
            
        except Exception as e:
            print(f"Error fetching financial statements for {symbol}: {e}")
            return {}
    
    def get_alpha_vantage_data(self, symbol: str, function: str = "TIME_SERIES_DAILY") -> Optional[Dict]:
        """
        Get data from Alpha Vantage API
        
        Args:
            symbol: Stock ticker symbol
            function: API function to call
            
        Returns:
            JSON response data or None
        """
        if not self.alpha_vantage_key:
            print("Alpha Vantage API key not configured")
            return None
        
        try:
            base_url = "https://www.alphavantage.co/query"
            params = {
                "function": function,
                "symbol": symbol,
                "apikey": self.alpha_vantage_key
            }
            
            response = requests.get(base_url, params=params, timeout=10)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            print(f"Error fetching Alpha Vantage data: {e}")
            return None
    
    def calculate_financial_ratios(self, symbol: str) -> Optional[Dict]:
        """
        Calculate key financial ratios
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary of calculated ratios
        """
        try:
            stock = yf.Ticker(symbol)
            info = stock.info
            balance_sheet = stock.balance_sheet
            
            ratios = {}
            
            # Liquidity Ratios
            if not balance_sheet.empty and 'Total Current Assets' in balance_sheet.index:
                current_assets = balance_sheet.loc['Total Current Assets'].iloc[0]
                current_liabilities = balance_sheet.loc['Total Current Liabilities'].iloc[0] if 'Total Current Liabilities' in balance_sheet.index else 1
                
                ratios['current_ratio'] = current_assets / current_liabilities if current_liabilities != 0 else 0
            
            # Profitability Ratios
            ratios['profit_margin'] = info.get('profitMargins', 0)
            ratios['operating_margin'] = info.get('operatingMargins', 0)
            ratios['roe'] = info.get('returnOnEquity', 0)
            ratios['roa'] = info.get('returnOnAssets', 0)
            
            # Valuation Ratios
            ratios['pe_ratio'] = info.get('trailingPE', 0)
            ratios['pb_ratio'] = info.get('priceToBook', 0)
            ratios['ps_ratio'] = info.get('priceToSalesTrailing12Months', 0)
            
            # Leverage Ratios
            ratios['debt_to_equity'] = info.get('debtToEquity', 0)
            
            # Efficiency Ratios
            ratios['asset_turnover'] = info.get('assetTurnover', 0)
            
            return ratios
            
        except Exception as e:
            print(f"Error calculating ratios for {symbol}: {e}")
            return None


class PandasUtilities:
    """
    Utility functions for data processing with pandas
    """
    
    @staticmethod
    def clean_financial_data(df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean financial data DataFrame
        
        Args:
            df: Input DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        # Remove completely empty rows and columns
        df = df.dropna(how='all')
        df = df.dropna(axis=1, how='all')
        
        # Convert string numbers to float (handle currency symbols, commas, etc.)
        for col in df.columns:
            if df[col].dtype == 'object':
                # Try to convert to numeric
                df[col] = df[col].astype(str).str.replace('$', '').str.replace(',', '').str.replace('%', '')
                try:
                    df[col] = pd.to_numeric(df[col], errors='ignore')
                except:
                    pass
        
        return df
    
    @staticmethod
    def calculate_growth_rate(df: pd.DataFrame, column: str) -> pd.Series:
        """
        Calculate period-over-period growth rate
        
        Args:
            df: DataFrame with time series data
            column: Column name to calculate growth for
            
        Returns:
            Series with growth rates
        """
        return df[column].pct_change() * 100
    
    @staticmethod
    def aggregate_metrics(metrics: Dict[str, List[Dict]]) -> pd.DataFrame:
        """
        Aggregate extracted metrics into a structured DataFrame
        
        Args:
            metrics: Dictionary of metric lists
            
        Returns:
            DataFrame with aggregated metrics
        """
        data = []
        
        for metric_type, values in metrics.items():
            for item in values:
                row = {
                    'metric_type': metric_type,
                    'value': item.get('value', 0),
                    'unit': item.get('unit', ''),
                    'context': item.get('context', '')[:100]  # Truncate long contexts
                }
                data.append(row)
        
        return pd.DataFrame(data)
    
    @staticmethod
    def create_summary_statistics(df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate summary statistics for numerical columns
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with summary statistics
        """
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) == 0:
            return pd.DataFrame()
        
        summary = df[numeric_cols].describe()
        
        # Add additional statistics
        summary.loc['variance'] = df[numeric_cols].var()
        summary.loc['skewness'] = df[numeric_cols].skew()
        summary.loc['kurtosis'] = df[numeric_cols].kurtosis()
        
        return summary
    
    @staticmethod
    def pivot_financial_table(df: pd.DataFrame, 
                            index_col: str = None,
                            value_col: str = None) -> pd.DataFrame:
        """
        Pivot financial table for better readability
        
        Args:
            df: Input DataFrame
            index_col: Column to use as index
            value_col: Column to use as values
            
        Returns:
            Pivoted DataFrame
        """
        if index_col and value_col and index_col in df.columns and value_col in df.columns:
            try:
                # Create a simple pivot
                return df.pivot_table(index=index_col, values=value_col, aggfunc='first')
            except:
                pass
        
        return df


class OpenAIFunctionCalls:
    """
    Utilities for using OpenAI function calling
    """
    
    def __init__(self, client):
        self.client = client
    
    def extract_structured_data(self, text: str, schema: Dict) -> Dict:
        """
        Extract structured data using OpenAI function calling
        
        Args:
            text: Input text
            schema: JSON schema for the desired output structure
            
        Returns:
            Extracted structured data
        """
        functions = [{
            "name": "extract_financial_data",
            "description": "Extract structured financial data from text",
            "parameters": schema
        }]
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a financial data extraction expert."},
                    {"role": "user", "content": f"Extract financial data from: {text}"}
                ],
                functions=functions,
                function_call={"name": "extract_financial_data"},
                temperature=0.1
            )
            
            if response.choices[0].message.function_call:
                import json
                return json.loads(response.choices[0].message.function_call.arguments)
            
        except Exception as e:
            print(f"Error in structured extraction: {e}")
        
        return {}


if __name__ == "__main__":
    # Test the tools
    api = FinancialDataAPI()
    print("Financial Data API initialized")
    
    # Test with a sample stock
    # info = api.get_company_info("AAPL")
    # if info:
    #     print(f"Company: {info['name']}")
    #     print(f"Market Cap: ${info['market_cap']:,.0f}")
