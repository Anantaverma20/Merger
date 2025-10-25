"""
Financial analysis logic and risk flag generation.
Rule-based system for identifying financial risks.
"""

from typing import List, Dict, Any
from loguru import logger


def generate_risk_flags(
    extracted_data: Dict[str, Any],
    computed_ratios: Dict[str, float]
) -> List[Dict[str, str]]:
    """
    Generate risk flags based on financial data and ratios.
    
    Risk categories:
    - High Leverage (D/E > 2.0)
    - Low Liquidity (Current Ratio < 1.0)
    - Negative Cash Flow
    - Low Profitability (Net Margin < 5%)
    - Poor Returns (ROE < 10%)
    
    Args:
        extracted_data: Extracted financial fields
        computed_ratios: Computed financial ratios
        
    Returns:
        List of risk flags with severity levels
    """
    risk_flags = []
    
    try:
        # Check Debt-to-Equity Ratio
        if "debt_to_equity_ratio" in computed_ratios:
            de_ratio = computed_ratios["debt_to_equity_ratio"]
            if de_ratio > 2.0:
                risk_flags.append({
                    "risk_type": "High Leverage",
                    "severity": "HIGH",
                    "description": f"Debt-to-Equity ratio of {de_ratio} exceeds threshold of 2.0. Company is highly leveraged.",
                    "cited_source": "Computed from balance sheet data"
                })
            elif de_ratio > 1.5:
                risk_flags.append({
                    "risk_type": "Elevated Leverage",
                    "severity": "MEDIUM",
                    "description": f"Debt-to-Equity ratio of {de_ratio} indicates elevated leverage.",
                    "cited_source": "Computed from balance sheet data"
                })
        
        # Check Current Ratio (Liquidity)
        if "current_ratio" in computed_ratios:
            current_ratio = computed_ratios["current_ratio"]
            if current_ratio < 1.0:
                risk_flags.append({
                    "risk_type": "Low Liquidity",
                    "severity": "HIGH",
                    "description": f"Current ratio of {current_ratio} is below 1.0. Company may struggle to meet short-term obligations.",
                    "cited_source": "Computed from current assets and liabilities"
                })
            elif current_ratio < 1.5:
                risk_flags.append({
                    "risk_type": "Moderate Liquidity Risk",
                    "severity": "MEDIUM",
                    "description": f"Current ratio of {current_ratio} indicates limited liquidity buffer.",
                    "cited_source": "Computed from current assets and liabilities"
                })
        
        # Check Operating Cash Flow
        if extracted_data.get("operating_cash_flow"):
            cash_flow = float(extracted_data["operating_cash_flow"])
            if cash_flow < 0:
                risk_flags.append({
                    "risk_type": "Negative Cash Flow",
                    "severity": "CRITICAL",
                    "description": f"Negative operating cash flow of ${cash_flow:,.0f} indicates serious operational issues.",
                    "cited_source": "Cash flow statement"
                })
        
        # Check Net Margin
        if "net_margin" in computed_ratios:
            net_margin = computed_ratios["net_margin"]
            if net_margin < 0:
                risk_flags.append({
                    "risk_type": "Unprofitable",
                    "severity": "HIGH",
                    "description": f"Negative net margin of {net_margin}% indicates unprofitability.",
                    "cited_source": "Income statement"
                })
            elif net_margin < 5:
                risk_flags.append({
                    "risk_type": "Low Profitability",
                    "severity": "MEDIUM",
                    "description": f"Net margin of {net_margin}% is below 5% threshold.",
                    "cited_source": "Income statement"
                })
        
        # Check Return on Equity
        if "roe" in computed_ratios:
            roe = computed_ratios["roe"]
            if roe < 10:
                risk_flags.append({
                    "risk_type": "Poor Returns",
                    "severity": "MEDIUM",
                    "description": f"Return on Equity of {roe}% is below 10% threshold.",
                    "cited_source": "Computed from net income and equity"
                })
        
        # Check Debt Coverage
        if "debt_coverage_ratio" in computed_ratios:
            debt_coverage = computed_ratios["debt_coverage_ratio"]
            if debt_coverage < 1.0:
                risk_flags.append({
                    "risk_type": "Insufficient Debt Coverage",
                    "severity": "HIGH",
                    "description": f"Debt coverage ratio of {debt_coverage} indicates insufficient cash flow to service debt.",
                    "cited_source": "Computed from cash flow and debt"
                })
        
        logger.info(f"Generated {len(risk_flags)} risk flags")
        return risk_flags
        
    except Exception as e:
        logger.error(f"Failed to generate risk flags: {e}")
        return []


def calculate_financial_health_score(
    extracted_data: Dict[str, Any],
    computed_ratios: Dict[str, float],
    risk_flags: List[Dict[str, str]]
) -> float:
    """
    Calculate overall financial health score (0-100).
    
    Args:
        extracted_data: Extracted financial data
        computed_ratios: Computed ratios
        risk_flags: List of risk flags
        
    Returns:
        Financial health score (0-100)
    """
    try:
        base_score = 100.0
        
        # Deduct points for each risk flag
        for flag in risk_flags:
            severity = flag.get("severity", "MEDIUM")
            if severity == "CRITICAL":
                base_score -= 20
            elif severity == "HIGH":
                base_score -= 15
            elif severity == "MEDIUM":
                base_score -= 10
            elif severity == "LOW":
                base_score -= 5
        
        # Ensure score doesn't go below 0
        score = max(0.0, base_score)
        
        logger.info(f"Calculated financial health score: {score}")
        return round(score, 1)
        
    except Exception as e:
        logger.error(f"Failed to calculate financial health score: {e}")
        return 50.0  # Default moderate score

