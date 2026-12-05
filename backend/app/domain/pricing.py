"""报价计算 —— 纯函数。

铁律：金额一律由代码计算，模型不参与。

理由很实际 —— 模型会心算错。这个项目里所有对外的钱数都必须走过这里，
因为一旦报错价，后果比任何文案瑕疵都严重。

实现用 Decimal + ROUND_HALF_UP，杜绝两件事：
1. 浮点尾数渗进金额（0.1 * 3 = 0.30000000000000004）
2. Python 的 round() 使用银行家舍入（round(0.125, 2) == 0.12）
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.schemas.client import Pricing, PricingLine

CENT = Decimal("0.01")


@dataclass(frozen=True)
class QuoteItem:
    label: str
    qty: float = 1
    unit_price: float = 0.0


def _dec(value: float) -> Decimal:
    # 先转 str 再进 Decimal，避免把浮点误差带进去
    return Decimal(str(value))


def _money(value: Decimal) -> float:
    return float(value.quantize(CENT, rounding=ROUND_HALF_UP))


def quote(
    items: list[QuoteItem],
    discount_rate: float = 0.0,
    currency: str = "USD",
) -> Pricing:
    lines = [
        PricingLine(
            label=item.label,
            qty=item.qty,
            unit_price=item.unit_price,
            amount=_money(_dec(item.qty) * _dec(item.unit_price)),
        )
        for item in items
    ]

    subtotal = _money(sum((_dec(line.amount) for line in lines), Decimal("0")))

    rate = min(max(discount_rate, 0.0), 1.0)
    discount = _money(_dec(subtotal) * _dec(rate))
    total = _money(_dec(subtotal) - _dec(discount))

    return Pricing(
        lines=lines,
        subtotal=subtotal,
        discount=discount,
        total=total,
        currency=currency,
    )
