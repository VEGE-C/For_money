import akshare as ak
import yfinance as yf
import pandas as pd
import asyncio
import logging
from datetime import datetime, timedelta
from cachetools import TTLCache, cached
from backend.system_config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

# Caching for real-time data
real_time_cache = TTLCache(maxsize=1000, ttl=settings.CACHE_TTL_REALTIME)
index_cache = TTLCache(maxsize=100, ttl=settings.CACHE_TTL_INDEX)

class MarketDataService:
    """
    Handles fetching market data from various sources (AkShare, yFinance).
    Implements caching and error handling.
    """
    
    @staticmethod
    async def get_etf_real_time_price(symbol: str) -> float:
        """
        Get real-time price for an ETF (A-share).
        Using AkShare for A-share ETF data.
        """
        try:
            # Check cache first (manual check if needed, but @cached handles it if method is cached)
            # Since this is async and static, cachetools decorators might need adjustments or use synchronous wrapper.
            # For simplicity, we'll use a synchronous approach wrapped in asyncio for now, or use async cache.
            # Here we just use the synchronous call inside an executor if it blocks, but akshare is sync.
            
            # Optimization: run sync akshare in thread pool
            loop = asyncio.get_event_loop()
            price = await loop.run_in_executor(None, MarketDataService._fetch_etf_price_sync, symbol)
            return price
        except Exception as e:
            logger.error(f"Error fetching ETF price for {symbol}: {e}")
            return None

    @staticmethod
    @cached(cache=real_time_cache)
    def _fetch_etf_price_sync(symbol: str) -> float:
        """
        Synchronous method to fetch ETF price.
        """
        try:
            # Try to fetch specific stock info first which is much lighter
            # stock_zh_a_spot_em is too heavy (fetches all stocks)
            
            # Using stock_bid_ask_em for specific symbol real-time data
            # This is often more stable for single queries
            try:
                df = ak.stock_bid_ask_em(symbol=symbol)
                if not df.empty:
                    # Usually returns a dataframe with bid/ask levels
                    # We can take the latest price from another interface if this doesn't have it directly
                    # Or use stock_zh_a_spot_em as fallback
                    pass
            except:
                pass

            # Use a more specific interface if possible, or fallback to the general one
            # Note: ak.stock_zh_a_spot_em() fetches ALL stocks, which is heavy and prone to timeouts
            
            # Alternative: stock_individual_info_em (Individual stock info)
            # This might not have real-time price in all versions
            
            # Let's try stock_zh_a_hist_min_em for latest price? No, that's history.
            
            # Better approach: stock_zh_a_spot_em with error handling
            # If 017811 is an OTC fund (Open-ended Fund), it won't be in stock_zh_a_spot_em!
            # 017811 is likely an OTC fund code.
            # If it's an OTC fund, we should use fund_open_fund_info_em or similar.
            
            # Check if it is an ETF (usually starts with 159 or 51)
            if symbol.startswith('159') or symbol.startswith('51'):
                 df = ak.stock_zh_a_spot_em()
                 row = df[df['代码'] == symbol]
                 if not row.empty:
                     return float(row.iloc[0]['最新价'])
            else:
                  # It's an OTC fund, fetching real-time estimation or net value
                  # fund_open_fund_info_em
                  # Or maybe fund_etf_fund_daily_em for ETFs
                  
                  # For OTC funds, we usually don't have "Real-time Price" in the same sense as ETFs
                  # We might be looking for "Real-time Valuation"
                  
                  # Let's try to fetch fund net value
                  try:
                      # Correct API parameter is 'symbol' or 'fund', checking akshare documentation
                      # fund_open_fund_info_em(fund="017811", indicator="单位净值走势")
                      # Based on recent akshare updates, it might be 'symbol'
                      df = ak.fund_open_fund_info_em(symbol=symbol, indicator="单位净值走势")
                      if not df.empty:
                          # This returns history, get the last available NAV
                          return float(df.iloc[-1]['单位净值'])
                  except Exception as nav_e:
                       logger.error(f"Failed to fetch NAV for OTC fund {symbol}: {nav_e}")

                  # Fallback for now: return None if not an ETF/LOF
                  pass
                  
            return None
        except Exception as e:
            logger.error(f"AkShare error for {symbol}: {e}")
            return None

    @staticmethod
    async def get_index_price(symbol: str, source: str = 'akshare') -> float:
        """
        Get real-time index price.
        """
        try:
            loop = asyncio.get_event_loop()
            if source == 'yfinance':
                 return await loop.run_in_executor(None, MarketDataService._fetch_yfinance_price_sync, symbol)
            else:
                 return await loop.run_in_executor(None, MarketDataService._fetch_index_price_sync, symbol)
        except Exception as e:
            logger.error(f"Error fetching index price for {symbol}: {e}")
            return None

    @staticmethod
    @cached(cache=index_cache)
    def _fetch_index_price_sync(symbol: str) -> float:
        try:
            # Example: stock_zh_index_spot_em for A-share indices
            df = ak.stock_zh_index_spot_em(symbol=symbol) # This might return all or specific
            # AkShare API changes frequently, need robust check.
            # If symbol is like 'sh000300'
            
            # Alternative: stock_zh_index_spot()
            df = ak.stock_zh_index_spot()
            row = df[df['代码'] == symbol]
            if not row.empty:
                return float(row.iloc[0]['最新价'])
            return None
        except Exception as e:
            logger.error(f"AkShare index error for {symbol}: {e}")
            return None

    @staticmethod
    @cached(cache=real_time_cache)
    def _fetch_yfinance_price_sync(symbol: str) -> float:
        try:
            ticker = yf.Ticker(symbol)
            # fast_info is faster than history
            price = ticker.fast_info.last_price
            return price
        except Exception as e:
            logger.error(f"yFinance error for {symbol}: {e}")
            return None
            
    @staticmethod
    async def get_multiple_stocks_price(symbols: list[str]) -> dict[str, float]:
        """
        Fetch prices for multiple stocks (for holdings valuation).
        Optimization: Use batch request if possible.
        """
        # For now, parallelize individual requests
        tasks = [MarketDataService.get_etf_real_time_price(s) for s in symbols] # Assuming A-share stocks
        results = await asyncio.gather(*tasks)
        return {sym: price for sym, price in zip(symbols, results) if price is not None}

