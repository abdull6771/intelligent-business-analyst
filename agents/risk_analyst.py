"""
Agent B: Risk & Sentiment Analyst
Uses NLP to analyze tone, sentiment, and risk factors in financial documents
"""
import re
from typing import Dict, List, Tuple
from collections import Counter
import pandas as pd
from openai import OpenAI
import config

try:
    from textblob import TextBlob
    TEXTBLOB_AVAILABLE = True
except ImportError:
    TEXTBLOB_AVAILABLE = False
    print("TextBlob not available. Install with: pip install textblob")


class RiskAnalyst:
    """
    Analyzes financial documents for:
    - Risk factors and risk level assessment
    - Sentiment analysis (positive, negative, neutral)
    - Tone analysis (confidence, uncertainty, caution)
    - Key concerns and opportunities
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.risk_keywords = config.RISK_KEYWORDS
        self.analysis_result = {}
        
    def analyze(self, text: str, use_llm: bool = True) -> Dict[str, any]:
        """
        Comprehensive risk and sentiment analysis
        
        Args:
            text: Text content to analyze
            use_llm: Whether to use LLM for advanced analysis
            
        Returns:
            Dictionary containing analysis results
        """
        result = {
            "risk_assessment": self._assess_risks(text),
            "sentiment_analysis": self._analyze_sentiment(text),
            "tone_analysis": self._analyze_tone(text),
            "key_concerns": self._extract_concerns(text),
            "opportunities": self._extract_opportunities(text),
            "overall_score": 0.0
        }
        
        # Add LLM-based deep analysis
        if use_llm:
            result["llm_analysis"] = self._llm_deep_analysis(text[:8000])
        
        # Calculate overall risk score
        result["overall_score"] = self._calculate_risk_score(result)
        
        self.analysis_result = result
        return result
    
    def _assess_risks(self, text: str) -> Dict[str, any]:
        """
        Identify and categorize risk factors
        """
        risk_assessment = {
            "risk_mentions": 0,
            "risk_density": 0.0,
            "risk_categories": {},
            "risk_excerpts": []
        }
        
        # Count risk keyword mentions
        text_lower = text.lower()
        word_count = len(text.split())
        
        risk_counts = {}
        for keyword in self.risk_keywords:
            count = text_lower.count(keyword.lower())
            if count > 0:
                risk_counts[keyword] = count
                risk_assessment["risk_mentions"] += count
        
        # Calculate risk density (risks per 1000 words)
        if word_count > 0:
            risk_assessment["risk_density"] = (risk_assessment["risk_mentions"] / word_count) * 1000
        
        # Categorize risks
        risk_categories = {
            "operational": ["disruption", "operational", "supply chain", "production"],
            "financial": ["debt", "liquidity", "credit", "default", "bankruptcy"],
            "market": ["competitive", "market share", "competition", "volatile"],
            "regulatory": ["regulatory", "compliance", "legal", "litigation"],
            "strategic": ["strategy", "execution", "management", "planning"]
        }
        
        for category, keywords in risk_categories.items():
            category_count = sum(text_lower.count(kw.lower()) for kw in keywords)
            if category_count > 0:
                risk_assessment["risk_categories"][category] = category_count
        
        # Extract risk excerpts (sentences containing risk keywords)
        sentences = re.split(r'[.!?]+', text)
        for sentence in sentences[:100]:  # Limit to first 100 sentences
            if any(keyword.lower() in sentence.lower() for keyword in self.risk_keywords[:10]):
                if len(sentence.strip()) > 20:  # Meaningful sentences only
                    risk_assessment["risk_excerpts"].append(sentence.strip()[:200])
                    if len(risk_assessment["risk_excerpts"]) >= 10:
                        break
        
        return risk_assessment
    
    def _analyze_sentiment(self, text: str) -> Dict[str, any]:
        """
        Perform sentiment analysis on the text
        """
        sentiment = {
            "overall": "neutral",
            "polarity": 0.0,
            "subjectivity": 0.0,
            "positive_ratio": 0.0,
            "negative_ratio": 0.0,
            "method": "keyword-based"
        }
        
        # Use TextBlob if available
        if TEXTBLOB_AVAILABLE:
            try:
                blob = TextBlob(text[:5000])  # Analyze first 5000 chars
                sentiment["polarity"] = blob.sentiment.polarity
                sentiment["subjectivity"] = blob.sentiment.subjectivity
                sentiment["method"] = "TextBlob"
                
                # Classify overall sentiment
                if sentiment["polarity"] > 0.1:
                    sentiment["overall"] = "positive"
                elif sentiment["polarity"] < -0.1:
                    sentiment["overall"] = "negative"
                else:
                    sentiment["overall"] = "neutral"
                    
            except Exception as e:
                print(f"TextBlob analysis failed: {e}")
        
        # Keyword-based sentiment as fallback or supplement
        positive_words = ['growth', 'increase', 'strong', 'improved', 'success', 
                         'opportunity', 'gain', 'profit', 'advantage', 'positive',
                         'exceed', 'outperform', 'expansion', 'innovation']
        
        negative_words = ['decline', 'decrease', 'loss', 'weak', 'challenging',
                         'risk', 'threat', 'concern', 'difficult', 'adverse',
                         'underperform', 'deficit', 'downturn', 'uncertainty']
        
        text_lower = text.lower()
        words = text_lower.split()
        
        positive_count = sum(1 for word in words if any(pw in word for pw in positive_words))
        negative_count = sum(1 for word in words if any(nw in word for nw in negative_words))
        
        total_sentiment_words = positive_count + negative_count
        if total_sentiment_words > 0:
            sentiment["positive_ratio"] = positive_count / total_sentiment_words
            sentiment["negative_ratio"] = negative_count / total_sentiment_words
        
        return sentiment
    
    def _analyze_tone(self, text: str) -> Dict[str, any]:
        """
        Analyze the tone of the document (confident, uncertain, cautious, etc.)
        """
        tone = {
            "confidence_level": "medium",
            "uncertainty_indicators": 0,
            "forward_looking": 0,
            "cautious_language": 0,
            "tone_classification": []
        }
        
        text_lower = text.lower()
        
        # Confidence indicators
        confidence_words = ['confident', 'certain', 'expect', 'will', 'committed', 
                          'strong position', 'well-positioned', 'robust']
        confidence_count = sum(text_lower.count(word) for word in confidence_words)
        
        # Uncertainty indicators
        uncertainty_words = ['may', 'might', 'could', 'uncertain', 'potential',
                           'possible', 'subject to', 'depending on', 'if']
        uncertainty_count = sum(text_lower.count(word) for word in uncertainty_words)
        
        # Cautious language
        cautious_words = ['however', 'although', 'despite', 'caution', 'careful',
                        'prudent', 'conservative', 'careful']
        cautious_count = sum(text_lower.count(word) for word in cautious_words)
        
        # Forward-looking statements
        forward_words = ['forecast', 'project', 'anticipate', 'expect', 'plan',
                       'outlook', 'guidance', 'future', 'next year', 'upcoming']
        forward_count = sum(text_lower.count(word) for word in forward_words)
        
        tone["uncertainty_indicators"] = uncertainty_count
        tone["forward_looking"] = forward_count
        tone["cautious_language"] = cautious_count
        
        # Classify tone
        if confidence_count > uncertainty_count * 1.5:
            tone["confidence_level"] = "high"
            tone["tone_classification"].append("confident")
        elif uncertainty_count > confidence_count * 1.5:
            tone["confidence_level"] = "low"
            tone["tone_classification"].append("uncertain")
        
        if cautious_count > 5:
            tone["tone_classification"].append("cautious")
        
        if forward_count > 10:
            tone["tone_classification"].append("forward-looking")
        
        if not tone["tone_classification"]:
            tone["tone_classification"] = ["neutral"]
        
        return tone
    
    def _extract_concerns(self, text: str) -> List[str]:
        """
        Extract key concerns and challenges mentioned in the document
        """
        concern_keywords = ['concern', 'challenge', 'issue', 'problem', 'risk',
                          'threat', 'obstacle', 'difficulty', 'headwind']
        
        concerns = []
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in concern_keywords):
                sentence = sentence.strip()
                if 20 < len(sentence) < 300:  # Reasonable length
                    concerns.append(sentence)
                    if len(concerns) >= 5:
                        break
        
        return concerns
    
    def _extract_opportunities(self, text: str) -> List[str]:
        """
        Extract opportunities and positive outlook mentioned
        """
        opportunity_keywords = ['opportunity', 'growth', 'expansion', 'potential',
                              'initiative', 'strategy', 'investment', 'innovation']
        
        opportunities = []
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in opportunity_keywords):
                sentence = sentence.strip()
                if 20 < len(sentence) < 300:
                    opportunities.append(sentence)
                    if len(opportunities) >= 5:
                        break
        
        return opportunities
    
    def _llm_deep_analysis(self, text: str) -> Dict[str, any]:
        """
        Use OpenAI for deep risk and sentiment analysis
        """
        prompt = f"""Perform a comprehensive risk and sentiment analysis on the following financial text.

Provide:
1. Overall risk level (Low/Medium/High)
2. Top 3-5 risk factors identified
3. Overall sentiment (Positive/Negative/Neutral)
4. Management tone and confidence level
5. Key concerns that investors should be aware of
6. Any red flags or warning signs

Text:
{text}

Structure your response clearly with these sections.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert financial risk analyst with deep experience in analyzing company reports and identifying risks."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=1500
            )
            
            return {
                "analysis": response.choices[0].message.content,
                "model": config.OPENAI_MODEL
            }
            
        except Exception as e:
            print(f"LLM analysis failed: {e}")
            return {"error": str(e)}
    
    def _calculate_risk_score(self, analysis: Dict[str, any]) -> float:
        """
        Calculate overall risk score from 0 (low risk) to 10 (high risk)
        """
        score = 5.0  # Start with neutral
        
        # Adjust based on risk density
        risk_density = analysis["risk_assessment"].get("risk_density", 0)
        if risk_density > 20:
            score += 2
        elif risk_density > 10:
            score += 1
        
        # Adjust based on sentiment
        sentiment_polarity = analysis["sentiment_analysis"].get("polarity", 0)
        if sentiment_polarity < -0.2:
            score += 1.5
        elif sentiment_polarity > 0.2:
            score -= 1.5
        
        # Adjust based on tone
        confidence = analysis["tone_analysis"].get("confidence_level", "medium")
        if confidence == "low":
            score += 1
        elif confidence == "high":
            score -= 1
        
        # Ensure score is between 0 and 10
        score = max(0, min(10, score))
        
        return round(score, 2)
    
    def generate_report(self) -> str:
        """
        Generate a formatted risk analysis report
        """
        if not self.analysis_result:
            return "No analysis performed yet."
        
        report = []
        report.append("=" * 60)
        report.append("RISK & SENTIMENT ANALYSIS REPORT")
        report.append("=" * 60)
        report.append("")
        
        # Overall Risk Score
        score = self.analysis_result.get("overall_score", 0)
        risk_level = "LOW" if score < 4 else "MEDIUM" if score < 7 else "HIGH"
        report.append(f"Overall Risk Score: {score}/10 ({risk_level})")
        report.append("")
        
        # Risk Assessment
        risk = self.analysis_result.get("risk_assessment", {})
        report.append(f"Risk Mentions: {risk.get('risk_mentions', 0)}")
        report.append(f"Risk Density: {risk.get('risk_density', 0):.2f} per 1000 words")
        
        if risk.get("risk_categories"):
            report.append("\nRisk Categories:")
            for category, count in risk["risk_categories"].items():
                report.append(f"  - {category.title()}: {count} mentions")
        
        # Sentiment
        sentiment = self.analysis_result.get("sentiment_analysis", {})
        report.append(f"\nOverall Sentiment: {sentiment.get('overall', 'neutral').upper()}")
        report.append(f"Polarity: {sentiment.get('polarity', 0):.2f}")
        report.append(f"Positive Ratio: {sentiment.get('positive_ratio', 0):.2%}")
        report.append(f"Negative Ratio: {sentiment.get('negative_ratio', 0):.2%}")
        
        # Tone
        tone = self.analysis_result.get("tone_analysis", {})
        report.append(f"\nTone Analysis:")
        report.append(f"  Confidence Level: {tone.get('confidence_level', 'medium').upper()}")
        report.append(f"  Classifications: {', '.join(tone.get('tone_classification', []))}")
        
        # Key Concerns
        concerns = self.analysis_result.get("key_concerns", [])
        if concerns:
            report.append("\nKey Concerns:")
            for i, concern in enumerate(concerns[:3], 1):
                report.append(f"  {i}. {concern}")
        
        report.append("\n" + "=" * 60)
        
        return "\n".join(report)


if __name__ == "__main__":
    # Test the analyst
    analyst = RiskAnalyst()
    
    test_text = """
    The company faces significant challenges in the current market environment.
    Revenue declined by 15% due to increased competition and regulatory headwinds.
    However, management remains confident in the long-term strategy and expects
    growth to resume in Q3. There are concerns about rising costs and supply chain
    disruptions, but new initiatives show promise for future expansion.
    """
    
    result = analyst.analyze(test_text, use_llm=False)
    print(analyst.generate_report())
