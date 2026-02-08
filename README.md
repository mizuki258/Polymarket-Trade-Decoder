# Polymarket Trade Decoder

## 项目概述

一个通用的交易日志解析器，用于解析 Polygon 链上 Polymarket 的交易数据。

## 功能特性

- **交易哈希输入**：接受 Polygon 链上的交易哈希
- **OrderFilled 事件解析**：自动过滤和解析 OrderFilled 交易事件
- **数据标准化**：处理 USDC（6位小数）和 Outcome Token 的数量转换
- **价格计算**：自动计算成交价格
- **方向识别**：识别买卖方向（BUY/SELL）
- **结构化输出**：返回标准 JSON 格式

## 支持的交易所

- **CTF Exchange**: 0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E
- **NegRisk CTF Exchange**: 0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a

## 安装

```bash
pip install -r requirements.txt
```

## 使用示例

```python
from trade_decoder import PolymarketTradeDecoder

# 初始化解码器
decoder = PolymarketTradeDecoder(
    rpc_url="https://polygon-rpc.com",
    network="polygon"
)

# 解析交易
transactions = decoder.decode_transaction("0x916cad...")
for tx in transactions:
    print(tx)
```

## 输出格式

```json
{
  "txHash": "0x916cad...9946",
  "logIndex": 123,
  "exchange": "0xC5d563...f80a",
  "maker": "0x....",
  "taker": "0x....",
  "makerAssetId": "0",
  "takerAssetId": "0x1234...5678",
  "makerAmountFilled": "3000000",
  "takerAmountFilled": "3000000",
  "price": "1.0",
  "tokenId": "0x1234...5678",
  "side": "BUY"
}
```

## 字段说明

- **txHash**: 交易哈希
- **logIndex**: 日志在交易中的索引
- **exchange**: 撮合发生的交易所合约地址
- **maker**: 挂单方地址
- **taker**: 吃单方地址
- **makerAssetId**: maker 给出的资产 ID（0 表示 USDC）
- **takerAssetId**: taker 给出的资产 ID
- **makerAmountFilled**: maker 支付的资产数量
- **takerAmountFilled**: taker 支付的资产数量
- **price**: 成交价格（单位 USDC）
- **tokenId**: OutcomeToken 的 ID
- **side**: 买卖方向（BUY 或 SELL）
