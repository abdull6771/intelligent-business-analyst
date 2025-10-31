"""
Agent A: Financial Extractor
Parses tables and metrics from PDF reports using multiple extraction methods
"""
import re
import os
from typing import Dict, List, Tuple, Optional
import pandas as pd
import pdfplumber
import PyPDF2
from openai import OpenAI
import config

class FinancialExtractor:
    """
    Extracts financial data, tables, and metrics from PDF reports
    Uses multiple extraction methods for robustness
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.extracted_data = {}
        
    def extract_from_pdf(self, pdf_path: str) -> Dict[str, any]:
        """
        Main extraction method - combines multiple approaches
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted financial data
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        result = {
            "text_content": "",
            "tables": [],
            "metrics": {},
            "summary": "",
            "metadata": {}
        }
        
        # Extract text content
        result["text_content"] = self._extract_text(pdf_path)
        result["metadata"] = self._extract_metadata(pdf_path)
        
        # Extract tables
        result["tables"] = self._extract_tables(pdf_path)
        
        # Extract financial metrics using pattern matching
        result["metrics"] = self._extract_metrics_pattern(result["text_content"])
        
        # Use LLM for intelligent extraction
        result["llm_extraction"] = self._extract_with_llm(result["text_content"][:8000])
        
        # Generate summary
        result["summary"] = self._generate_summary(result)
        
        self.extracted_data = result
        return result
    
    def _extract_text(self, pdf_path: str) -> str:
        """Extract all text from PDF"""
        text_content = ""
        
        try:
            # Try pdfplumber first (better for formatted text)
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text_content += page.extract_text() or ""
                    text_content += "\n\n"
        except Exception as e:
            print(f"pdfplumber extraction failed: {e}")
            
            # Fallback to PyPDF2
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text_content += page.extract_text() or ""
                        text_content += "\n\n"
            except Exception as e2:
                print(f"PyPDF2 extraction also failed: {e2}")
        
        return text_content
    
    def _extract_metadata(self, pdf_path: str) -> Dict[str, str]:
        """Extract PDF metadata"""
        metadata = {}
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                info = pdf_reader.metadata
                
                if info:
                    metadata = {
                        "title": info.get("/Title", ""),
                        "author": info.get("/Author", ""),
                        "subject": info.get("/Subject", ""),
                        "creator": info.get("/Creator", ""),
                        "pages": len(pdf_reader.pages)
                    }
        except Exception as e:
            print(f"Metadata extraction failed: {e}")
        
        return metadata
    
    def _extract_tables(self, pdf_path: str) -> List[pd.DataFrame]:
        """Extract tables from PDF"""
        tables = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()
                    
                    for table_data in page_tables:
                        if table_data and len(table_data) > 1:
                            # Convert to DataFrame
                            df = pd.DataFrame(table_data[1:], columns=table_data[0])
                            df['source_page'] = page_num + 1
                            tables.append(df)
        except Exception as e:
            print(f"Table extraction failed: {e}")
        
        return tables
    
    def _extract_metrics_pattern(self, text: str) -> Dict[str, any]:
        """
        Extract financial metrics using regex patterns
        """
        metrics = {
            "revenue": [],
            "profit": [],
            "eps": [],
            "cash_flow": [],
            "debt": [],
            "assets": [],
            "equity": [],
            "margins": [],
            "growth_rates": []
        }
        
        # Pattern for currency amounts (e.g., $1.5M, $2.3 billion, €500K)
        currency_pattern = r'[$€£¥]\s*(\d+\.?\d*)\s*(million|billion|trillion|thousand|M|B|T|K)?'
        
        # Pattern for percentages (e.g., 15.5%, 20 percent)
        percentage_pattern = r'(\d+\.?\d*)\s*(%|percent)'
        
        # Pattern for EPS (e.g., EPS of $2.50, earnings per share: $1.75)
        eps_pattern = r'(?:EPS|earnings per share)[:\s]*\$?\s*(\d+\.?\d*)'
        
        # Extract revenue mentions
        revenue_keywords = ['revenue', 'sales', 'total revenue', 'net revenue']
        for keyword in revenue_keywords:
            pattern = rf'{keyword}[:\s]*' + currency_pattern
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                value = float(match.group(1))
                unit = match.group(2) or ""
                metrics["revenue"].append({
                    "value": value,
                    "unit": unit,
                    "context": match.group(0)
                })
        
        # Extract profit/earnings
        profit_keywords = ['net income', 'profit', 'earnings', 'net profit', 'operating income']
        for keyword in profit_keywords:
            pattern = rf'{keyword}[:\s]*' + currency_pattern
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                value = float(match.group(1))
                unit = match.group(2) or ""
                metrics["profit"].append({
                    "value": value,
                    "unit": unit,
                    "context": match.group(0)
                })
        
        # Extract EPS
        eps_matches = re.finditer(eps_pattern, text, re.IGNORECASE)
        for match in eps_matches:
            metrics["eps"].append({
                "value": float(match.group(1)),
                "context": match.group(0)
            })
        
        # Extract margins
        margin_keywords = ['profit margin', 'operating margin', 'net margin', 'gross margin']
        for keyword in margin_keywords:
            pattern = rf'{keyword}[:\s]*' + percentage_pattern
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                metrics["margins"].append({
                    "type": keyword,
                    "value": float(match.group(1)),
                    "context": match.group(0)
                })
        
        # Extract growth rates
        growth_keywords = ['growth', 'increase', 'yoy', 'year-over-year']
        for keyword in growth_keywords:
            pattern = rf'{keyword}[:\s]*' + percentage_pattern
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                metrics["growth_rates"].append({
                    "type": keyword,
                    "value": float(match.group(1)),
                    "context": match.group(0)
                })
        
        return metrics
    
    def _extract_with_llm(self, text: str) -> Dict[str, any]:
        """
        Use OpenAI to intelligently extract financial information
        """
        prompt = f"""Extract key financial metrics and data from the following text.
Focus on:
- Revenue figures
- Profit/earnings
- EPS (Earnings Per Share)
- Cash flow
- Debt levels
- Growth rates
- Any other key financial metrics

Text:
{text}

Provide the output in a structured format with metric names and their values.
Include the time period if mentioned (Q1, Q2, FY2023, etc.)
"""
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a financial data extraction expert. Extract financial metrics accurately and structure them clearly."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            return {
                "extracted_text": response.choices[0].message.content,
                "model_used": config.OPENAI_MODEL
            }
            
        except Exception as e:
            print(f"LLM extraction failed: {e}")
            return {"error": str(e)}
    
    def _generate_summary(self, extraction_result: Dict[str, any]) -> str:
        """Generate a summary of extracted financial data"""
        summary_parts = []
        
        # Document info
        if extraction_result["metadata"]:
            meta = extraction_result["metadata"]
            summary_parts.append(f"Document: {meta.get('title', 'Untitled')} ({meta.get('pages', 0)} pages)")
        
        # Tables found
        summary_parts.append(f"Tables extracted: {len(extraction_result['tables'])}")
        
        # Metrics summary
        metrics = extraction_result["metrics"]
        if metrics["revenue"]:
            summary_parts.append(f"Revenue mentions: {len(metrics['revenue'])}")
        if metrics["profit"]:
            summary_parts.append(f"Profit mentions: {len(metrics['profit'])}")
        if metrics["eps"]:
            summary_parts.append(f"EPS values found: {len(metrics['eps'])}")
        
        return " | ".join(summary_parts)
    
    def export_to_excel(self, output_path: str):
        """Export extracted data to Excel"""
        if not self.extracted_data:
            raise ValueError("No data to export. Run extract_from_pdf first.")
        
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # Export tables
            for i, table in enumerate(self.extracted_data.get("tables", [])):
                sheet_name = f"Table_{i+1}"
                table.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Export metrics summary
            metrics_data = []
            for metric_type, values in self.extracted_data.get("metrics", {}).items():
                for item in values:
                    metrics_data.append({
                        "Metric Type": metric_type,
                        "Value": item.get("value", ""),
                        "Unit": item.get("unit", ""),
                        "Context": item.get("context", "")
                    })
            
            if metrics_data:
                df_metrics = pd.DataFrame(metrics_data)
                df_metrics.to_excel(writer, sheet_name="Metrics", index=False)
        
        print(f"Data exported to {output_path}")


if __name__ == "__main__":
    # Test the extractor
    extractor = FinancialExtractor()
    print("Financial Extractor initialized successfully")
