from fastapi import APIRouter, HTTPException, Query
from backend.market_provider import MarketDataService
from backend.valuation_engine import valuation_service
from typing import Optional

router = APIRouter()

@router.get("/valuation/{fund_code}")
async def get_fund_valuation(
    fund_code: str, 
    name: Optional[str] = Query(None, description="Fund name (optional)"),
    use_ai: bool = Query(False, description="Use AI prediction model")
):
    """
    Get estimated valuation for a fund.
    """
    try:
        # If name is not provided, maybe fetch from DB/API?
        # For now, just pass empty string or assume client provides it.
        result = await valuation_service.get_valuation(fund_code, name or "", use_ai=use_ai)
        if "error" in result:
             raise HTTPException(status_code=404, detail=result["error"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/market/etf/{symbol}")
async def get_etf_price(symbol: str):
    """
    Get real-time price for an ETF.
    """
    price = await MarketDataService.get_etf_real_time_price(symbol)
    if price is None:
        raise HTTPException(status_code=404, detail="ETF not found or error fetching data")
    return {"symbol": symbol, "price": price}

@router.get("/market/index/{symbol}")
async def get_index_price(symbol: str, source: str = "akshare"):
    """
    Get real-time price for an index.
    """
    price = await MarketDataService.get_index_price(symbol, source)
    if price is None:
        raise HTTPException(status_code=404, detail="Index not found or error fetching data")
    return {"symbol": symbol, "price": price}
