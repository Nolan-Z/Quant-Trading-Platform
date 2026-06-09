"""LLM Deep Analysis: user-triggered only, natural language output, no scores."""

from anthropic import AsyncAnthropic

from app.config import settings
from app.models.evaluation import Evaluation
from app.models.trade import Trade

client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)


async def run_deep_analysis(eval_: Evaluation, trade: Trade) -> str:
    """Generate natural language analysis based on deterministic scores."""

    prompt = f"""你是A股量化交易分析师。基于以下确定性评分结果，用自然语言分析这笔交易。

## 交易信息
- 方向: {trade.direction}
- 价格: {trade.price}
- 数量: {trade.quantity}
- 金额: {trade.amount}
- 信号原因: {trade.signal_reason or '无'}

## 确定性评分结果
- 技术分(Z-Score): {eval_.technical_score}/100
  详情: {eval_.technical_detail}
- 风险分(Kelly偏离): {eval_.risk_score}/100
  详情: {eval_.risk_detail}
- 行为分: {eval_.behavioral_score}/100
  详情: {eval_.behavioral_detail}
- 归因分: {eval_.attribution_score}/100
  详情: {eval_.attribution_detail}
- 一致性分(余弦相似度): {eval_.consistency_score}/100
  详情: {eval_.consistency_detail}
- 综合分: {eval_.overall_score}/100
- 等级: {eval_.grade}

请用300-500字回答:
1. 这笔交易做对了什么 (引用具体数据)
2. 这笔交易做错了什么 (引用具体数据)
3. 如果重来一次，具体怎么改

注意: 不要输出任何数值评分，评分已由规则引擎完成。只输出自然语言分析。"""

    message = await client.messages.create(
        model="claude-sonnet-4-6-20250514",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text
