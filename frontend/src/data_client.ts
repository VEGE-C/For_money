const API_BASE = '/api/v1';

export async function getValuation(fundCode: string) {
    const response = await fetch(`${API_BASE}/valuation/${fundCode}`);
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to fetch valuation');
    }
    return response.json();
}

export async function getMarketData(symbol: string, type: 'etf' | 'index') {
    const endpoint = type === 'etf' ? 'market/etf' : 'market/index';
    const response = await fetch(`${API_BASE}/${endpoint}/${symbol}`);
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to fetch market data');
    }
    return response.json();
}
