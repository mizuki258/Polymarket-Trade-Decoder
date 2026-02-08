"""
Polymarket 交易日志解码器

一个通用的交易日志解析器，用于解析 Polygon 链上 Polymarket 的交易数据。

主要特性:
- 支持 OrderFilled 事件解析
- 自动计算成交价格
- 支持买卖方向识别
- 结构化的 JSON 输出

使用示例:
    from trade_decoder import PolymarketTradeDecoder
    
    decoder = PolymarketTradeDecoder()
    trades = decoder.decode_transaction("0x...")
    
    for trade in trades:
        print(trade.to_dict())
"""

from .trade_decoder import PolymarketTradeDecoder
from .models import TradeLog, RawOrderFilledLog, TransactionReceipt
from .constants import (
    POLYGON_RPC_URLS,
    POLYMARKET_EXCHANGES,
    USDC_DECIMALS,
)

__version__ = "1.0.0"
__author__ = "Polymarket Trade Decoder"
__license__ = "MIT"

__all__ = [
    "PolymarketTradeDecoder",
    "TradeLog",
    "RawOrderFilledLog",
    "TransactionReceipt",
    "POLYGON_RPC_URLS",
    "POLYMARKET_EXCHANGES",
    "USDC_DECIMALS",
]
