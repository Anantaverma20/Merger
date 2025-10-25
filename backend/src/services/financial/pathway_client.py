"""
Pathway client for financial data normalization and ratio computation.
Computes 5 key financial ratios from extracted data.
"""

from typing import Dict, Optional, Any
from loguru import logger


def compute_financial_ratios(extracted_data: Dict[str, Any]) -> Dict[str, float]:
    """
    Compute 5 key financial ratios from extracted financial data.
    
    Ratios computed:
    1. Debt-to-Equity Ratio = Total Debt / Shareholders Equity
    2. Net Margin = Net Income / Revenue
    3. ROE (Return on Equity) = Net Income / Shareholders Equity
    4. Debt Coverage Ratio = Operating Cash Flow / Total Debt
    5. Current Ratio = Current Assets / Current Liabilities
    
    Args:
        extracted_data: Dictionary of extracted financial fields
        
    Returns:
        Dictionary containing computed ratios
    """
    try:
        logger.info("Computing financial ratios from extracted data")
        
        ratios = {}
        
        # 1. Debt-to-Equity Ratio
        if extracted_data.get("total_debt") and extracted_data.get("shareholders_equity"):
            debt = float(extracted_data["total_debt"])
            equity = float(extracted_data["shareholders_equity"])
            if equity != 0:
                ratios["debt_to_equity_ratio"] = round(debt / equity, 2)
        
        # 2. Net Margin
        if extracted_data.get("net_income") and extracted_data.get("revenue"):
            net_income = float(extracted_data["net_income"])
            revenue = float(extracted_data["revenue"])
            if revenue != 0:
                ratios["net_margin"] = round((net_income / revenue) * 100, 2)
        
        # 3. ROE (Return on Equity)
        if extracted_data.get("net_income") and extracted_data.get("shareholders_equity"):
            net_income = float(extracted_data["net_income"])
            equity = float(extracted_data["shareholders_equity"])
            if equity != 0:
                ratios["roe"] = round((net_income / equity) * 100, 2)
        
        # 4. Debt Coverage Ratio
        if extracted_data.get("operating_cash_flow") and extracted_data.get("total_debt"):
            cash_flow = float(extracted_data["operating_cash_flow"])
            debt = float(extracted_data["total_debt"])
            if debt != 0:
                ratios["debt_coverage_ratio"] = round(cash_flow / debt, 2)
        
        # 5. Current Ratio
        if extracted_data.get("current_assets") and extracted_data.get("current_liabilities"):
            current_assets = float(extracted_data["current_assets"])
            current_liabilities = float(extracted_data["current_liabilities"])
            if current_liabilities != 0:
                ratios["current_ratio"] = round(current_assets / current_liabilities, 2)
        
        logger.success(f"Computed {len(ratios)} financial ratios")
        return ratios
        
    except Exception as e:
        logger.error(f"Failed to compute financial ratios: {e}")
        return {}


def normalize_financial_data(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize financial data to consistent format.
    
    Args:
        raw_data: Raw extracted financial data
        
    Returns:
        Normalized financial data
    """
    normalized = {}
    
    for key, value in raw_data.items():
        if value is not None:
            try:
                # Convert to float if it's a numeric value
                if isinstance(value, (int, float, str)):
                    normalized[key] = float(value) if str(value).replace('.', '').replace('-', '').isdigit() else value
                else:
                    normalized[key] = value
            except (ValueError, TypeError):
                normalized[key] = value
    
    return normalized

