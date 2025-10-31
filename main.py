"""
Main Orchestration - Intelligent Business Analyst System
Coordinates all agents to analyze company reports and generate insights
"""
import os
import sys
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd
from openai import OpenAI

import config
from agents import RouterAgent, FinancialExtractor, RiskAnalyst, KPIVisualizer
from tools import FinancialDataAPI, PandasUtilities

class IntelligentBusinessAnalyst:
    """
    Main orchestrator for the multi-agent financial analysis system
    """
    
    def __init__(self):
        """Initialize all agents and tools"""
        print("Initializing Intelligent Business Analyst System...")
        
        # Initialize OpenAI client
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        
        # Initialize agents
        self.router = RouterAgent()
        self.financial_extractor = FinancialExtractor()
        self.risk_analyst = RiskAnalyst()
        self.kpi_visualizer = KPIVisualizer()
        
        # Initialize tools
        self.financial_api = FinancialDataAPI()
        self.pandas_utils = PandasUtilities()
        
        # Storage for analysis results
        self.results = {
            "metadata": {},
            "extracted_data": {},
            "risk_analysis": {},
            "visualizations": {},
            "executive_summary": ""
        }
        
        print("✓ All agents initialized successfully\n")
    
    def analyze_document(self, pdf_path: str, user_query: str = None, 
                        comprehensive: bool = False) -> Dict[str, any]:
        """
        Analyze a PDF document and generate insights
        
        Args:
            pdf_path: Path to the PDF document
            user_query: Optional user query to guide analysis
            comprehensive: If True, run all analyses regardless of routing
            
        Returns:
            Dictionary containing all analysis results
        """
        print("=" * 70)
        print("STARTING ANALYSIS")
        print("=" * 70)
        print(f"Document: {pdf_path}")
        print(f"Query: {user_query or 'Comprehensive analysis'}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Step 1: Extract data from PDF
        print("STEP 1: Extracting data from PDF...")
        print("-" * 70)
        
        try:
            extracted_data = self.financial_extractor.extract_from_pdf(pdf_path)
            self.results["extracted_data"] = extracted_data
            print(f"✓ Data extracted: {extracted_data['summary']}\n")
        except Exception as e:
            print(f"✗ Error extracting data: {e}\n")
            return self.results
        
        # Step 2: Route the task
        print("STEP 2: Routing analysis tasks...")
        print("-" * 70)
        
        if user_query is None:
            user_query = "Provide a comprehensive financial analysis of this document"
        
        # Get document preview for routing
        doc_preview = extracted_data.get("text_content", "")[:1000]
        
        if comprehensive:
            # Run all analyses
            routing_decisions = self.router.route_multi_task(user_query, doc_preview)
        else:
            # Route based on query
            routing_decisions = [self.router.analyze_request(user_query, doc_preview)]
        
        execution_plan = self.router.get_execution_plan(routing_decisions)
        
        print(f"Tasks identified: {', '.join(execution_plan['tasks'])}")
        print(f"Agents to execute: {', '.join(execution_plan['execution_order'])}\n")
        
        # Step 3: Execute agents based on routing
        print("STEP 3: Executing specialized agents...")
        print("-" * 70)
        
        for agent_name in execution_plan['execution_order']:
            print(f"\nExecuting {agent_name}...")
            
            if agent_name == "FinancialExtractor":
                # Already extracted, just confirm
                print("✓ Financial data extraction complete")
                
            elif agent_name == "RiskAnalyst":
                try:
                    text_content = extracted_data.get("text_content", "")
                    risk_analysis = self.risk_analyst.analyze(text_content, use_llm=True)
                    self.results["risk_analysis"] = risk_analysis
                    print("✓ Risk analysis complete")
                    print(self.risk_analyst.generate_report())
                except Exception as e:
                    print(f"✗ Risk analysis failed: {e}")
                
            elif agent_name == "KPIVisualizer":
                try:
                    charts = self.kpi_visualizer.create_dashboard(
                        extracted_data, 
                        config.CHARTS_DIR
                    )
                    self.results["visualizations"] = charts
                    print("✓ Visualizations created")
                    print(self.kpi_visualizer.generate_visualization_summary())
                except Exception as e:
                    print(f"✗ Visualization failed: {e}")
        
        print("\n" + "-" * 70)
        
        # Step 4: Generate executive summary
        print("\nSTEP 4: Generating executive summary...")
        print("-" * 70)
        
        try:
            self.results["executive_summary"] = self._generate_executive_summary()
            print("✓ Executive summary generated\n")
        except Exception as e:
            print(f"✗ Summary generation failed: {e}\n")
        
        # Step 5: Save results
        print("STEP 5: Saving results...")
        print("-" * 70)
        
        self._save_results(pdf_path)
        
        print("\n" + "=" * 70)
        print("ANALYSIS COMPLETE")
        print("=" * 70)
        
        return self.results
    
    def analyze_company(self, ticker_symbol: str, include_reports: bool = False) -> Dict[str, any]:
        """
        Analyze a company using live market data
        
        Args:
            ticker_symbol: Stock ticker (e.g., 'AAPL', 'GOOGL')
            include_reports: Whether to download and analyze SEC filings
            
        Returns:
            Analysis results
        """
        print("=" * 70)
        print(f"ANALYZING COMPANY: {ticker_symbol}")
        print("=" * 70)
        
        # Get company data
        print("\nFetching company data...")
        company_info = self.financial_api.get_company_info(ticker_symbol)
        financial_ratios = self.financial_api.calculate_financial_ratios(ticker_symbol)
        
        if not company_info:
            print(f"✗ Failed to fetch data for {ticker_symbol}")
            return {}
        
        print(f"✓ Data fetched for {company_info['name']}\n")
        
        # Create summary
        summary = self._create_company_summary(company_info, financial_ratios)
        
        # Create visualizations from market data
        print("Creating visualizations...")
        stock_data = self.financial_api.get_stock_data(ticker_symbol, period="1y")
        
        if stock_data is not None:
            self._create_stock_charts(stock_data, ticker_symbol)
        
        print("\n✓ Analysis complete")
        
        return {
            "company_info": company_info,
            "financial_ratios": financial_ratios,
            "summary": summary
        }
    
    def _generate_executive_summary(self) -> str:
        """Generate comprehensive executive summary using LLM"""
        
        # Prepare context from all analyses
        context_parts = []
        
        # Add extracted data summary
        if self.results.get("extracted_data"):
            ext_data = self.results["extracted_data"]
            context_parts.append(f"Document Summary: {ext_data.get('summary', '')}")
            
            # Add LLM extraction if available
            if ext_data.get("llm_extraction"):
                context_parts.append(f"\nFinancial Metrics:\n{ext_data['llm_extraction'].get('extracted_text', '')}")
        
        # Add risk analysis
        if self.results.get("risk_analysis"):
            risk = self.results["risk_analysis"]
            context_parts.append(f"\nRisk Score: {risk.get('overall_score', 0)}/10")
            
            if risk.get("llm_analysis"):
                context_parts.append(f"\nRisk Analysis:\n{risk['llm_analysis'].get('analysis', '')}")
        
        context = "\n".join(context_parts)
        
        # Generate summary with LLM
        prompt = f"""Based on the following financial analysis, create a comprehensive executive summary 
suitable for C-level executives and investors. The summary should be concise yet informative.

Include:
1. Key Financial Highlights
2. Performance Overview
3. Risk Assessment
4. Strategic Insights
5. Recommendations

Analysis Data:
{context}

Format the summary professionally with clear sections.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a senior financial analyst creating executive summaries for board presentations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error generating summary: {e}")
            return "Executive summary generation failed."
    
    def _create_company_summary(self, company_info: Dict, ratios: Optional[Dict]) -> str:
        """Create a summary of company analysis"""
        summary = []
        summary.append(f"Company: {company_info['name']}")
        summary.append(f"Sector: {company_info['sector']} | Industry: {company_info['industry']}")
        summary.append(f"Market Cap: ${company_info['market_cap']:,.0f}")
        summary.append(f"Current Price: ${company_info['current_price']:.2f}")
        summary.append(f"P/E Ratio: {company_info['pe_ratio']:.2f}")
        summary.append(f"EPS: ${company_info['eps']:.2f}")
        
        if ratios:
            summary.append("\nKey Ratios:")
            summary.append(f"  Profit Margin: {ratios.get('profit_margin', 0):.2%}")
            summary.append(f"  ROE: {ratios.get('roe', 0):.2%}")
            summary.append(f"  Debt/Equity: {ratios.get('debt_to_equity', 0):.2f}")
        
        return "\n".join(summary)
    
    def _create_stock_charts(self, stock_data: pd.DataFrame, symbol: str):
        """Create charts from stock data"""
        import matplotlib.pyplot as plt
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Price chart
        ax1.plot(stock_data.index, stock_data['Close'], linewidth=2, color='#2E86AB')
        ax1.fill_between(stock_data.index, stock_data['Close'], alpha=0.3, color='#2E86AB')
        ax1.set_title(f'{symbol} Stock Price (1 Year)', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Price ($)', fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # Volume chart
        ax2.bar(stock_data.index, stock_data['Volume'], color='#06A77D', alpha=0.6)
        ax2.set_title('Trading Volume', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Volume', fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        output_path = os.path.join(config.CHARTS_DIR, f"{symbol}_stock_analysis.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Stock chart saved: {output_path}")
    
    def _save_results(self, pdf_path: str):
        """Save analysis results to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        
        # Save executive summary
        summary_path = os.path.join(config.REPORTS_DIR, f"{base_name}_summary_{timestamp}.txt")
        with open(summary_path, 'w') as f:
            f.write(self.results["executive_summary"])
        print(f"✓ Executive summary saved: {summary_path}")
        
        # Save extracted metrics to Excel
        if self.results.get("extracted_data"):
            excel_path = os.path.join(config.REPORTS_DIR, f"{base_name}_data_{timestamp}.xlsx")
            try:
                self.financial_extractor.export_to_excel(excel_path)
            except Exception as e:
                print(f"Note: Excel export skipped: {e}")
        
        # Save risk report
        if self.results.get("risk_analysis"):
            risk_path = os.path.join(config.REPORTS_DIR, f"{base_name}_risk_{timestamp}.txt")
            with open(risk_path, 'w') as f:
                f.write(self.risk_analyst.generate_report())
            print(f"✓ Risk report saved: {risk_path}")
        
        # List visualizations
        if self.results.get("visualizations"):
            print(f"✓ Visualizations saved in: {config.CHARTS_DIR}")
            for chart_type, chart_path in self.results["visualizations"].items():
                print(f"  - {chart_type}: {os.path.basename(chart_path)}")
    
    def print_summary(self):
        """Print the executive summary"""
        print("\n" + "=" * 70)
        print("EXECUTIVE SUMMARY")
        print("=" * 70)
        print(self.results.get("executive_summary", "No summary available"))
        print("=" * 70 + "\n")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Intelligent Business Analyst')
    parser.add_argument('--pdf', type=str, help='Path to PDF report to analyze')
    parser.add_argument('--ticker', type=str, help='Stock ticker symbol to analyze')
    parser.add_argument('--query', type=str, help='Analysis query/question')
    parser.add_argument('--comprehensive', action='store_true', help='Run comprehensive analysis')
    
    args = parser.parse_args()
    
    # Initialize the analyst
    analyst = IntelligentBusinessAnalyst()
    
    if args.pdf:
        # Analyze PDF document
        results = analyst.analyze_document(
            args.pdf,
            user_query=args.query,
            comprehensive=args.comprehensive
        )
        analyst.print_summary()
        
    elif args.ticker:
        # Analyze company by ticker
        results = analyst.analyze_company(args.ticker)
        print("\n" + results.get("summary", ""))
        
    else:
        print("Please provide either --pdf or --ticker argument")
        print("\nExamples:")
        print("  python main.py --pdf report.pdf --comprehensive")
        print("  python main.py --pdf report.pdf --query 'What are the main risks?'")
        print("  python main.py --ticker AAPL")


if __name__ == "__main__":
    main()
