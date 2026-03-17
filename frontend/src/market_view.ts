import { getMarketData } from './data_client';

export function setupMarketDataUI() {
    const btn = document.getElementById('market-btn');
    const symbolInput = document.getElementById('market-symbol') as HTMLInputElement;
    const typeSelect = document.getElementById('market-type') as HTMLSelectElement;
    const resultDiv = document.getElementById('market-result');

    if (!btn || !symbolInput || !typeSelect || !resultDiv) return;

    btn.addEventListener('click', async () => {
        const symbol = symbolInput.value.trim();
        const type = typeSelect.value as 'etf' | 'index';
        if (!symbol) return;

        resultDiv.innerHTML = '加载中...';
        try {
            const data = await getMarketData(symbol, type);
            resultDiv.innerHTML = `
                <div class="success">
                    <p><strong>代码:</strong> ${data.symbol}</p>
                    <p><strong>最新价格:</strong> ${data.price}</p>
                </div>
            `;
        } catch (err: any) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${err.message}</div>`;
        }
    });
}
