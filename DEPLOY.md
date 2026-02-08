# Polymarket 交易日志解码器 - 部署和运行指南

## 快速开始（5分钟）

### 1. 环境要求

- Python 3.7+
- pip (Python 包管理工具)
- 互联网连接（用于连接 Polygon RPC）

### 2. 安装

```bash
# 克隆或下载项目
cd polymarket

# 安装依赖
pip install -r requirements.txt
```

### 3. 基本使用

#### 方式 A: 使用命令行工具

```bash
# 解码单笔交易
python cli.py decode 0x916cad...

# 保存结果到文件
python cli.py decode 0x916cad... -o result.json

# 批量解码
python cli.py batch transactions.json

# 分析结果
python cli.py analyze result.json
```

#### 方式 B: 使用 Python 代码

```python
from trade_decoder import PolymarketTradeDecoder

# 初始化
decoder = PolymarketTradeDecoder()

# 解码交易
trades = decoder.decode_transaction("0x916cad...")

# 处理结果
for trade in trades:
    print(f"价格: {trade.price}")
    print(f"方向: {trade.side}")

# 保存结果
decoder.save_results(trades, "output.json")
```

## 配置

### RPC 端点配置

默认使用公共 RPC：`https://polygon-rpc.com`

可以指定其他 RPC：

```python
# Python 代码
decoder = PolymarketTradeDecoder(rpc_url="https://my-rpc.com")
```

```bash
# 命令行
python cli.py decode 0x... --rpc https://my-rpc.com
```

### 推荐的 RPC 提供商

#### 免费/限制方案

1. **Polygon RPC** (默认)
   - URL: https://polygon-rpc.com
   - 速率限制: 有

2. **QuickNode**
   - URL: https://polygon-mainnet.quiknode.pro/...
   - 需要注册

3. **Infura**
   - URL: https://polygon-mainnet.infura.io/v3/YOUR_KEY
   - 需要 API 密钥

#### 商业方案

- **Alchemy**: https://www.alchemy.com/
- **Ankr**: https://www.ankr.com/
- **BlockPI**: https://blockpi.io/

## 使用示例

### 示例 1: 解码单笔交易

```bash
python cli.py decode 0x916cad...

输出:
解码交易: 0x916cad...
------------------------------------------------------------
✓ 找到 1 条交易记录

交易 1:
{
  "txHash": "0x916cad...",
  "logIndex": 123,
  "exchange": "0xC5d563...f80a",
  "maker": "0x...",
  "taker": "0x...",
  "makerAssetId": "0",
  "takerAssetId": "0x1234...",
  "makerAmountFilled": "1000000",
  "takerAmountFilled": "500000",
  "price": "2.0",
  "tokenId": "0x1234...",
  "side": "BUY"
}
```

### 示例 2: 批量解码

创建 `transactions.json`:

```json
[
  "0x0001...",
  "0x0002...",
  "0x0003..."
]
```

运行:

```bash
python cli.py batch transactions.json -o result.json
```

### 示例 3: 批量解码（对象格式）

创建 `transactions.json`:

```json
[
  {
    "hash": "0x0001...",
    "timestamp": 1234567890
  },
  {
    "hash": "0x0002...",
    "timestamp": 1234567891
  }
]
```

运行:

```bash
python cli.py batch transactions.json -o result.json
```

### 示例 4: 分析结果

```bash
python cli.py analyze result.json

输出:
分析交易数据: result.json
------------------------------------------------------------

总交易数: 10

买卖统计:
  买单 (BUY):  7 (70.0%)
  卖单 (SELL): 3 (30.0%)

交易所分布:
  0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E: 6 (60.0%)
  0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a: 4 (40.0%)

价格统计:
  最高: 2.50000000 USDC
  最低: 0.10000000 USDC
  平均: 1.23456789 USDC
  中位数: 1.00000000 USDC

Token 统计: 5 个不同的 Token
  0x1234...: 4 条
  0x5678...: 3 条
  0xabcd...: 2 条
  0xef01...: 1 条
```

## 运行测试

```bash
# 运行所有测试
python -m pytest test_decoder.py -v

# 或使用 unittest
python -m unittest test_decoder.py -v

# 运行特定测试
python -m unittest test_decoder.TestTradeDecoder.test_calculate_price_buy -v
```

## 示例脚本

### 脚本 1: 定期监控特定交易

```python
import time
from trade_decoder import PolymarketTradeDecoder

decoder = PolymarketTradeDecoder()
monitored_txs = ["0x0001...", "0x0002...", "0x0003..."]

while True:
    for tx_hash in monitored_txs:
        trades = decoder.decode_transaction(tx_hash)
        if trades:
            print(f"交易 {tx_hash}: {len(trades)} 条记录")
            for trade in trades:
                print(f"  - 价格: {trade.price}, 方向: {trade.side}")
    
    time.sleep(60)  # 每 60 秒检查一次
```

### 脚本 2: 导出为 CSV

```python
import csv
from trade_decoder import PolymarketTradeDecoder

decoder = PolymarketTradeDecoder()
trades = decoder.decode_transaction("0x...")

with open("trades.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=[
        'txHash', 'logIndex', 'exchange', 'maker', 'taker',
        'price', 'side', 'makerAmountFilled', 'takerAmountFilled'
    ])
    writer.writeheader()
    for trade in trades:
        writer.writerow(trade.to_dict())
```

### 脚本 3: 实时分析

```python
from trade_decoder import PolymarketTradeDecoder
from collections import defaultdict

decoder = PolymarketTradeDecoder()

# 监控一系列交易
all_trades = []
tx_hashes = ["0x0001...", "0x0002...", ... ]

for tx_hash in tx_hashes:
    trades = decoder.decode_transaction(tx_hash)
    all_trades.extend(trades)

# 按 Token 分组统计
token_stats = defaultdict(lambda: {"buy": 0, "sell": 0, "volume": 0})
for trade in all_trades:
    token = trade.tokenId
    token_stats[token][trade.side.lower()] += 1
    token_stats[token]["volume"] += float(trade.takerAmountFilled)

# 输出统计
for token, stats in sorted(token_stats.items(), 
                          key=lambda x: x[1]["volume"], 
                          reverse=True):
    print(f"{token}:")
    print(f"  买: {stats['buy']}, 卖: {stats['sell']}, 体积: {stats['volume']}")
```

## 性能优化

### 1. 批量请求

避免频繁的单笔请求，改用批量模式：

```python
# ❌ 不好
for tx_hash in tx_hashes:
    trades = decoder.decode_transaction(tx_hash)  # 每次都是一个请求

# ✓ 好
all_trades = []
for tx_hash in tx_hashes:
    trades = decoder.decode_transaction(tx_hash)
    all_trades.extend(trades)
# 或使用 cli.py batch
```

### 2. 使用高性能 RPC

```python
# 使用商业 RPC 以获得更好的性能
decoder = PolymarketTradeDecoder(
    rpc_url="https://polygon-mainnet.g.alchemy.com/v2/YOUR_KEY"
)
```

### 3. 缓存结果

```python
import json

# 保存解析过的结果
decoder.save_results(trades, "cached_trades.json")

# 稍后直接加载，而不是重新解析
with open("cached_trades.json", "r") as f:
    cached_trades = json.load(f)
```

## 故障排除

### 问题 1: ConnectionError: 无法连接到 RPC

**原因**: RPC 端点不可用或网络连接问题

**解决方案**:
```python
# 尝试其他 RPC
decoder = PolymarketTradeDecoder(
    rpc_url="https://polygon-mainnet.g.alchemy.com/v2/YOUR_KEY"
)

# 或在命令行指定
python cli.py decode 0x... --rpc https://other-rpc.com
```

### 问题 2: "未找到 OrderFilled 事件"

**原因**: 交易不包含 OrderFilled 事件或不是 Polymarket 交易

**解决方案**:
- 验证交易哈希是否正确
- 检查交易是否成功（status = 1）
- 确认交易涉及的是 Polymarket 交易所合约

### 问题 3: 价格计算出现小数位问题

**原因**: 浮点精度问题

**解决方案**: 使用 Decimal 类或将结果作为字符串保存

```python
from decimal import Decimal

price = Decimal(trade.price)
# 现在可以精确计算
```

## 调试模式

启用详细日志：

```bash
# 命令行
python cli.py decode 0x... -v

# Python 代码
import logging
logging.basicConfig(level=logging.DEBUG)

decoder = PolymarketTradeDecoder()
```

## 生产部署

### 使用 Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENTRYPOINT ["python", "cli.py"]
```

构建和运行:

```bash
docker build -t polymarket-decoder .
docker run polymarket-decoder decode 0x...
```

### 作为 Web 服务

```python
from flask import Flask, request, jsonify
from trade_decoder import PolymarketTradeDecoder

app = Flask(__name__)
decoder = PolymarketTradeDecoder()

@app.route('/decode', methods=['POST'])
def decode():
    data = request.json
    tx_hash = data.get('txHash')
    
    try:
        trades = decoder.decode_transaction(tx_hash)
        return jsonify([t.to_dict() for t in trades])
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    app.run(debug=False, port=5000)
```

## 许可证

MIT License

## 支持

如有问题，请查看：
- API.md - 完整 API 文档
- README.md - 项目概述
- examples.py - 使用示例
