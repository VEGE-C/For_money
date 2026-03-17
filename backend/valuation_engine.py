from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from backend.market_provider import MarketDataService
from backend.strategy_mappings import ETF_LINKING_MAPPING, INDEX_MAPPING

class ValuationStrategy(ABC):
    @abstractmethod
    async def calculate(self, fund_code: str, fund_info: Dict[str, Any]) -> float:
        pass

class RealTimePriceStrategy(ValuationStrategy):
    """
    Strategy 1: Direct Real-Time Price (for ETFs/LOFs)
    """
    async def calculate(self, fund_code: str, fund_info: Dict[str, Any]) -> float:
        # Only try real-time price if it looks like an ETF (starts with 159 or 51)
        if fund_code.startswith('159') or fund_code.startswith('51'):
            price = await MarketDataService.get_etf_real_time_price(fund_code)
            if price:
                return price
        return 0.0

class IndexBasedStrategy(ValuationStrategy):
    """
    Strategy 2: Index-Based Valuation (for ETF Feeder Funds / Index Funds)
    """
    async def calculate(self, fund_code: str, fund_info: Dict[str, Any]) -> float:
        # Check mapping first
        target_etf = ETF_LINKING_MAPPING.get(fund_code)
        if target_etf:
            # If linked to an ETF, get ETF price
            # Note: This is simplified. Real calculation might involve NAV adjustment.
            # Ideally: Current ETF Price * (Yesterday Fund NAV / Yesterday ETF Price)
            # For now, just return ETF price as proxy (needs adjustment logic)
            price = await MarketDataService.get_etf_real_time_price(target_etf)
            return price
        
        # If no ETF, try index
        # index_code = fund_info.get("tracking_index")
        # if index_code:
        #     return await MarketDataService.get_index_price(index_code)
            
        return 0.0

class HoldingsBasedStrategy(ValuationStrategy):
    """
    Strategy 3: Holdings-Based Valuation (for Active Funds)
    """
    async def calculate(self, fund_code: str, fund_info: Dict[str, Any]) -> float:
        # 1. Get holdings (e.g., top 10 stocks) from fund_info or DB
        holdings = fund_info.get("holdings", []) # List of {symbol: '600519', weight: 0.1}
        if not holdings:
            return 0.0
        
        # 2. Get real-time prices for holdings
        symbols = [h['symbol'] for h in holdings]
        prices = await MarketDataService.get_multiple_stocks_price(symbols)
        
        # 3. Calculate weighted change
        # This requires Yesterday's NAV. 
        # Est. NAV = Yesterday NAV * (1 + sum(weight * change_pct))
        # Simplified: just return weighted sum of price changes? 
        # Let's assume we return an Estimated Change Percentage for now, or need Yesterday NAV.
        
        # Placeholder logic
        return 0.0

class AIValuationStrategy(ValuationStrategy):
    """
    Strategy 4: AI Prediction Valuation (Mock/Experimental)
    """
    async def calculate(self, fund_code: str, fund_info: Dict[str, Any]) -> float:
        # Mock logic for demonstration:
        import random
        # In a real implementation, this would call a model loaded from disk or an external ML service
        # e.g., model.predict(historical_features)
        
        # Simulating a "predicted" NAV based on some random fluctuation around 1.0
        # This is just a placeholder to show the architecture supports AI strategy integration
        last_nav = 1.0 
        prediction = last_nav * (1 + random.uniform(-0.02, 0.02))
        return round(prediction, 4)

class FundValuationService:
    def __init__(self):
        self.strategies = {
            "real_time": RealTimePriceStrategy(),
            "index": IndexBasedStrategy(),
            "holdings": HoldingsBasedStrategy(),
            "ai_predict": AIValuationStrategy(),
        }

    async def get_valuation(self, fund_code: str, fund_name: str = "", use_ai: bool = False) -> Dict[str, Any]:
        """
        Main entry point for valuation.
        """
        if use_ai:
            strategy_key = "ai_predict"
        else:
            strategy_key = self._determine_strategy(fund_code, fund_name)
            
        strategy = self.strategies.get(strategy_key)
        
        if not strategy:
            return {"error": "No suitable strategy found"}
            
        # Mock fund info for now (should fetch from DB/API)
        fund_info = {"name": fund_name} 
        
        estimated_value = await strategy.calculate(fund_code, fund_info)
        
        return {
            "fund_code": fund_code,
            "strategy": strategy_key,
            "estimated_value": estimated_value,
            "timestamp": "now" 
        }

    def _determine_strategy(self, fund_code: str, fund_name: str) -> str:
        # Logic to choose strategy based on code/name
        if fund_code in ETF_LINKING_MAPPING:
            return "index"
        
        # Heuristic: ETF codes usually start with 159/510 etc.
        if fund_code.startswith("159") or fund_code.startswith("51"):
            return "real_time"
            
        # Check fund name keywords for index funds
        if "ETF联接" in fund_name or "指数" in fund_name:
            return "index"
            
        # If none of the above, default to holdings
        # BUT, if fund_name is empty (which it currently is in the API call), this fallback is triggered too easily.
        # We need to fetch fund name if not provided.
        
        return "holdings" # Default to holdings or benchmark

# Singleton instance
valuation_service = FundValuationService()
