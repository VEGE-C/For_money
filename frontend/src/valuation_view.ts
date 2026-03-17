import { getValuation } from './data_client';

export function setupValuationUI() {
    const btn = document.getElementById('check-btn');
    const input = document.getElementById('fund-code') as HTMLInputElement;
    const resultDiv = document.getElementById('valuation-result');

    if (!btn || !input || !resultDiv) return;

    btn.addEventListener('click', async () => {
        const code = input.value.trim();
        if (!code) return;

        resultDiv.innerHTML = '加载中...';
        try {
            const data = await getValuation(code);
            // 翻译策略名称
            let strategyName = data.strategy;
            if (strategyName === 'real_time') strategyName = '实时价格 (ETF)';
            else if (strategyName === 'index') strategyName = '指数映射';
            else if (strategyName === 'holdings') strategyName = '持仓穿透';

            resultDiv.innerHTML = `
                <div class="success">
                    <p><strong>基金代码:</strong> ${data.fund_code}</p>
                    <p><strong>估值策略:</strong> ${strategyName}</p>
                    <p><strong>预估净值/价格:</strong> ${data.estimated_value}</p>
                </div>
            `;
        } catch (err: any) {
            resultDiv.innerHTML = `<div class="error">查询失败: ${err.message}</div>`;
        }
    });
}
