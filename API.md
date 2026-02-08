# Polymarket 交易日志解码器 API 文档

## 概览

Polymarket 交易日志解码器是一个 Python 库，用于解析 Polygon 链上 Polymarket 交易所的交易事件。

## 核心类

### PolymarketTradeDecoder

主要的解码器类，提供交易日志解析功能。

#### 构造方法

```python
PolymarketTradeDecoder(rpc_url: str = None, network: str = "polygon")
```

**参数:**

- `rpc_url` (str, optional): Polygon RPC URL。如果不提供，使用默认的公共 RPC：`https://polygon-rpc.com`
- `network` (str): 网络名称，默认为 "polygon"

**异常:**

- `ConnectionError`: 如果无法连接到 RPC 端点

**示例:**

```python
# 使用默认 RPC
decoder = PolymarketTradeDecoder()

# 使用自定义 RPC
decoder = PolymarketTradeDecoder(
    rpc_url="https://polygon-mainnet.g.alchemy.com/v2/YOUR_API_KEY",
    network="polygon"
)
```

#### 方法

##### decode_transaction

```python
decode_transaction(tx_hash: str) -> List[TradeLog]
```

解码单笔交易中的所有 OrderFilled 事件。

**参数:**

- `tx_hash` (str): 交易哈希（可以带或不带 0x 前缀）

**返回:**

- `List[TradeLog]`: TradeLog 对象列表

**异常:**

- 可能的异常：
  - `ConnectionError`: RPC 连接失败
  - `ValueError`: 无效的交易哈希格式
  - 其他与 RPC 交互相关的异常

**示例:**

```python
trades = decoder.decode_transaction("0x916cad...")

for trade in trades:
    print(f"交易哈希: {trade.txHash}")
    print(f"价格: {trade.price}")
    print(f"方向: {trade.side}")
```

##### save_results

```python
save_results(trades: List[TradeLog], output_file: str = None) -> str
```

将解析结果保存到 JSON 文件。

**参数:**

- `trades` (List[TradeLog]): TradeLog 对象列表
- `output_file` (str, optional): 输出文件路径。如果不提供，生成自动命名的文件

**返回:**

- `str`: 实际的输出文件路径

**示例:**

```python
output_path = decoder.save_results(trades, "my_trades.json")
print(f"已保存到: {output_path}")
```

## 数据模型

### TradeLog

代表单笔交易的日志。

**属性:**

| 属性 | 类型 | 说明 |
|------|------|------|
| txHash | str | 交易哈希 |
| logIndex | int | 日志在交易中的索引 |
| exchange | str | 撮合发生的交易所合约地址 |
| maker | str | 挂单方地址 |
| taker | str | 吃单方地址 |
| makerAssetId | str | maker 给出的资产 ID（0 表示 USDC） |
| takerAssetId | str | taker 给出的资产 ID |
| makerAmountFilled | str | maker 支付的资产数量（最小单位） |
| takerAmountFilled | str | taker 支付的资产数量（最小单位） |
| price | str | 成交价格（USDC） |
| tokenId | str | Outcome Token 的资产 ID |
| side | str | 买卖方向（"BUY" 或 "SELL"） |

**方法:**

```python
# 转换为字典
trade_dict = trade.to_dict()

# 转换为 JSON 字符串
trade_json = trade.to_json()
```

**示例:**

```python
trade = TradeLog(
    txHash="0xabc123...def",
    logIndex=2,
    exchange="0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E",
    maker="0xMaker...",
    taker="0xTaker...",
    makerAssetId="0",
    takerAssetId="0x1234...5678",
    makerAmountFilled="3000000",
    takerAmountFilled="3000000",
    price="1.0",
    tokenId="0x1234...5678",
    side="BUY"
)

print(trade.to_dict())
```

## 常用使用场景

### 场景 1: 解析单笔交易

```python
from trade_decoder import PolymarketTradeDecoder

decoder = PolymarketTradeDecoder()
trades = decoder.decode_transaction("0x916cad...")

for trade in trades:
    print(f"成交价格: {trade.price}")
    print(f"买卖方向: {trade.side}")
```

### 场景 2: 批量处理多笔交易

```python
tx_hashes = [
    "0x0001...",
    "0x0002...",
    "0x0003...",
]

all_trades = []
for tx_hash in tx_hashes:
    trades = decoder.decode_transaction(tx_hash)
    all_trades.extend(trades)

decoder.save_results(all_trades, "all_trades.json")
```

### 场景 3: 分析交易数据

```python
# 按方向统计
buy_trades = [t for t in trades if t.side == "BUY"]
sell_trades = [t for t in trades if t.side == "SELL"]

print(f"买单: {len(buy_trades)}")
print(f"卖单: {len(sell_trades)}")

# 价格分析
prices = [float(t.price) for t in trades]
print(f"平均价格: {sum(prices) / len(prices):.4f}")
print(f"最高价格: {max(prices)}")
print(f"最低价格: {min(prices)}")
```

### 场景 4: 按交易所分类

```python
from collections import defaultdict

trades_by_exchange = defaultdict(list)
for trade in trades:
    trades_by_exchange[trade.exchange].append(trade)

for exchange, exchange_trades in trades_by_exchange.items():
    print(f"{exchange}: {len(exchange_trades)} 条交易")
```

## 字段详解

### 数量字段说明

对于 Polymarket，交易数量以最小单位计数：

- **USDC**: 6 位小数精度，例如 `3000000` 表示 3.0 USDC
- **Outcome Token**: 与 USDC 对标，例如 `3000000` 表示 3.0 份头寸

### 资产 ID

- **0**: USDC（稳定币）
- **非零值**: Outcome Token ID（某个市场的特定头寸）

### 价格计算

```
price = USDC_filled / Token_filled
```

由于两者都以最小单位计数（USDC 是 10^-6，Token 也是相同的精度），所以直接除法即可得到以 USDC 为单位的价格。

### 买卖方向

- **BUY**: makerAssetId = 0，表示 maker 用 USDC 购买 Outcome Token
- **SELL**: takerAssetId = 0，表示 taker 用 USDC 购买 Outcome Token，maker 卖出 Token

## 支持的交易所

###  CTF Exchange

- **地址**: `0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E`
- **用途**: 普通二元市场（YES/NO）

### NegRisk CTF Exchange

- **地址**: `0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a`
- **用途**: 多结果和负风险市场

## 日志和调试

解码器使用 Python 的标准 logging 模块。可以配置日志级别：

```python
import logging

# 设置为 DEBUG 级别获得更详细的信息
logging.basicConfig(level=logging.DEBUG)

decoder = PolymarketTradeDecoder()
```

日志输出示例：
```
2024-02-08 10:30:45,123 - INFO - 已连接到 polygon 网络，RPC: https://polygon-rpc.com
2024-02-08 10:30:45,456 - INFO - OrderFilled 事件签名: 0x9d9e...
2024-02-08 10:30:46,789 - INFO - 开始解析交易: 0x916cad...
2024-02-08 10:30:47,012 - INFO - 成功解析 2 条交易记录
```

## 错误处理

### 常见错误和解决方案

**错误: ConnectionError: 无法连接到 RPC**

```python
# 解决方案：检查 RPC URL 和网络连接
try:
    decoder = PolymarketTradeDecoder(rpc_url="https://polygon-rpc.com")
except ConnectionError as e:
    print(f"连接失败: {e}")
    # 尝试其他 RPC
    decoder = PolymarketTradeDecoder(
        rpc_url="https://polygon-mainnet.g.alchemy.com/v2/YOUR_KEY"
    )
```

**错误: 无法获取交易收据**

```python
# 解决方案：确保交易哈希有效且存在
trades = decoder.decode_transaction("0x" + tx_hash)  # 确保带 0x
if not trades:
    print("未找到交易或没有 OrderFilled 事件")
```

## 性能考虑

- **RPC 请求**: 每次 `decode_transaction` 调用会进行一次 RPC 请求
- **批量操作**: 对于批量处理，考虑使用异步调用或批量 RPC 接口
- **缓存**: 可以在应用层面缓存已解析的交易

## 扩展和自定义

### 添加自定义事件处理

```python
class CustomDecoder(PolymarketTradeDecoder):
    def _parse_order_filled_events(self, receipt):
        trades = super()._parse_order_filled_events(receipt)
        
        # 自定义处理逻辑
        for trade in trades:
            # 添加自定义字段等
            pass
        
        return trades
```

## 版本信息

- **Python**: >= 3.7
- **依赖**: web3.py, requests

## 许可证

MIT License

## 支持

如有问题，请：

1. 检查日志输出
2. 验证 RPC 连接
3. 确认交易哈希有效
4. 查看示例代码
