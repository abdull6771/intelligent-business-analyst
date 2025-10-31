"""
Router Agent - Determines the appropriate task type and routing strategy
"""
import re
from typing import List, Dict, Tuple
from openai import OpenAI
import config

class RouterAgent:
    """
    Routes incoming requests to the appropriate specialized agent
    based on the task type and content analysis
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.task_types = config.TASK_TYPES
        
    def analyze_request(self, user_query: str, document_preview: str = "") -> Dict[str, any]:
        """
        Analyze the user request and document to determine task routing
        
        Args:
            user_query: User's request or question
            document_preview: Preview of the document content (first 1000 chars)
            
        Returns:
            Dictionary containing task_type, confidence, and reasoning
        """
        prompt = f"""You are a routing agent for a financial analysis system. 
Analyze the following user request and document preview to determine which type of analysis is needed.

Available task types:
1. financial_summary - Extract and summarize financial metrics, performance data, quarterly results
2. risk_analysis - Analyze risks, sentiment, tone, threats, and uncertainties in the document
3. kpi_extraction - Extract specific KPIs and create visualizations and dashboards

User Query: {user_query}

Document Preview: {document_preview[:1000] if document_preview else "No document provided"}

Respond in the following format:
TASK_TYPE: [one of: financial_summary, risk_analysis, kpi_extraction]
CONFIDENCE: [0.0 to 1.0]
REASONING: [brief explanation]
AGENTS_NEEDED: [comma-separated list of agents: FinancialExtractor, RiskAnalyst, KPIVisualizer]
"""
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert routing agent for financial analysis tasks."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content
            return self._parse_routing_response(result_text)
            
        except Exception as e:
            print(f"Error in routing analysis: {e}")
            return self._default_routing(user_query)
    
    def _parse_routing_response(self, response: str) -> Dict[str, any]:
        """Parse the LLM response into structured data"""
        lines = response.strip().split('\n')
        result = {
            "task_type": "financial_summary",
            "confidence": 0.5,
            "reasoning": "",
            "agents_needed": ["FinancialExtractor"]
        }
        
        for line in lines:
            if line.startswith("TASK_TYPE:"):
                task = line.split(":", 1)[1].strip()
                if task in self.task_types:
                    result["task_type"] = task
                    
            elif line.startswith("CONFIDENCE:"):
                try:
                    conf = float(line.split(":", 1)[1].strip())
                    result["confidence"] = min(max(conf, 0.0), 1.0)
                except ValueError:
                    pass
                    
            elif line.startswith("REASONING:"):
                result["reasoning"] = line.split(":", 1)[1].strip()
                
            elif line.startswith("AGENTS_NEEDED:"):
                agents_str = line.split(":", 1)[1].strip()
                result["agents_needed"] = [a.strip() for a in agents_str.split(",") if a.strip()]
        
        return result
    
    def _default_routing(self, user_query: str) -> Dict[str, any]:
        """Fallback routing based on keyword matching"""
        query_lower = user_query.lower()
        
        # Check for risk-related keywords
        risk_keywords = ["risk", "threat", "sentiment", "tone", "uncertainty", "challenge"]
        if any(keyword in query_lower for keyword in risk_keywords):
            return {
                "task_type": "risk_analysis",
                "confidence": 0.6,
                "reasoning": "Query contains risk-related keywords",
                "agents_needed": ["RiskAnalyst", "FinancialExtractor"]
            }
        
        # Check for KPI/visualization keywords
        kpi_keywords = ["kpi", "dashboard", "chart", "visualiz", "graph", "metric", "performance"]
        if any(keyword in query_lower for keyword in kpi_keywords):
            return {
                "task_type": "kpi_extraction",
                "confidence": 0.6,
                "reasoning": "Query contains KPI/visualization keywords",
                "agents_needed": ["KPIVisualizer", "FinancialExtractor"]
            }
        
        # Default to financial summary
        return {
            "task_type": "financial_summary",
            "confidence": 0.5,
            "reasoning": "Default routing - general financial analysis",
            "agents_needed": ["FinancialExtractor"]
        }
    
    def route_multi_task(self, user_query: str, document_preview: str = "") -> List[Dict[str, any]]:
        """
        Determine if multiple tasks are needed and route accordingly
        
        Returns:
            List of routing decisions for each required task
        """
        # Check if comprehensive analysis is requested
        comprehensive_keywords = ["complete", "full", "comprehensive", "all", "everything"]
        query_lower = user_query.lower()
        
        if any(keyword in query_lower for keyword in comprehensive_keywords):
            # Route to all agents
            return [
                {
                    "task_type": "financial_summary",
                    "confidence": 0.9,
                    "reasoning": "Comprehensive analysis requested - financial metrics",
                    "agents_needed": ["FinancialExtractor"]
                },
                {
                    "task_type": "risk_analysis",
                    "confidence": 0.9,
                    "reasoning": "Comprehensive analysis requested - risk assessment",
                    "agents_needed": ["RiskAnalyst"]
                },
                {
                    "task_type": "kpi_extraction",
                    "confidence": 0.9,
                    "reasoning": "Comprehensive analysis requested - KPI visualization",
                    "agents_needed": ["KPIVisualizer"]
                }
            ]
        else:
            # Single task routing
            return [self.analyze_request(user_query, document_preview)]
    
    def get_execution_plan(self, routing_decisions: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Create an execution plan based on routing decisions
        
        Returns:
            Execution plan with ordered steps and dependencies
        """
        all_agents = set()
        tasks = []
        
        for decision in routing_decisions:
            all_agents.update(decision["agents_needed"])
            tasks.append(decision["task_type"])
        
        # Define execution order based on dependencies
        execution_order = []
        if "FinancialExtractor" in all_agents:
            execution_order.append("FinancialExtractor")
        if "RiskAnalyst" in all_agents:
            execution_order.append("RiskAnalyst")
        if "KPIVisualizer" in all_agents:
            execution_order.append("KPIVisualizer")
        
        return {
            "tasks": tasks,
            "agents": list(all_agents),
            "execution_order": execution_order,
            "parallel_possible": len(all_agents) > 1
        }


if __name__ == "__main__":
    # Test the router agent
    router = RouterAgent()
    
    test_queries = [
        "Analyze the financial performance from the quarterly report",
        "What are the main risks mentioned in this annual report?",
        "Create a KPI dashboard showing revenue and profit trends",
        "Give me a comprehensive analysis of this company report"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        result = router.analyze_request(query)
        print(f"Task Type: {result['task_type']}")
        print(f"Confidence: {result['confidence']}")
        print(f"Agents: {result['agents_needed']}")
        print(f"Reasoning: {result['reasoning']}")
