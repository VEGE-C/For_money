from mcp.server.fastapi import FastAPIServer
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource
from backend.valuation_engine import valuation_service
from backend.market_provider import MarketDataService

# Initialize MCP Server
mcp = FastAPIServer("FundValuationMCP")

@mcp.tool()
async def get_fund_valuation(fund_code: str) -> str:
    """
    根据基金代码获取预估净值。
    """
    try:
        # Improved: Try to guess strategy even without name, or fetch name first
        # For now, we rely on the mapping table or code pattern
        # Passing "ETF联接" as a hint if we suspect it might be one, or let the user provide it.
        # But here we only have fund_code.
        
        # Ideally, we should fetch fund info (name) from AkShare first if not in mapping.
        # However, for simplicity/speed, we rely on the mapping table heavily.
        
        result = await valuation_service.get_valuation(fund_code, "")
        if "error" in result:
            return f"错误: {result['error']}"
        return f"{fund_code} 的预估净值: {result['estimated_value']} (估值策略: {result['strategy']})"
    except Exception as e:
        return f"计算估值时发生错误: {str(e)}"

@mcp.tool()
async def get_market_data(symbol: str, type: str = "etf") -> str:
    """
    获取实时市场数据。type 可选 'etf' 或 'index'。
    """
    try:
        if type == "index":
            price = await MarketDataService.get_index_price(symbol)
        else:
            price = await MarketDataService.get_etf_real_time_price(symbol)
            
        if price is None:
            return f"无法获取 {symbol} 的价格数据"
        return f"{symbol} 的当前价格: {price}"
    except Exception as e:
        return f"获取市场数据时发生错误: {str(e)}"

# Expose the MCP app
mcp_app = mcp
