# 快速开始 (5 分钟)

## 1. 安装

```bash
pip install -r requirements.txt
```

## 2. 解码交易

### 方式 A: 命令行（最简单）

```bash
# 解码单笔交易
python cli.py decode 0x916cad...

# 保存为 JSON
python cli.py decode 0x916cad... -o result.json

# 分析结果
python cli.py analyze result.json
```

### 方式 B: Python 代码

```python
from trade_decoder import PolymarketTradeDecoder
from pprint import pprint

# 初始化
decoder = PolymarketTradeDecoder()

# 解码
trades = decoder.decode_transaction("0x916cad...")

# 查看结果
for trade in trades:
    pprint(trade.to_dict())
```

## 3. 输出示例

```json
{
  "txHash": "0x916cad...9946",
  "logIndex": 123,
  "exchange": "0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a",
  "maker": "0x...",
  "taker": "0x...",
  "makerAssetId": "0",
  "takerAssetId": "0x1234...5678",
  "makerAmountFilled": "3000000",
  "takerAmountFilled": "3000000",
  "price": "1.0",
  "tokenId": "0x1234...5678",
  "side": "BUY"
}
```

## 4. 常用命令

```bash
# 批量解码（transactions.json 包含哈希列表）
python cli.py batch transactions.json -o result.json

# 分析结果
python cli.py analyze result.json

# 使用自定义 RPC
python cli.py decode 0x... --rpc https://my-rpc.com

# 显示调试信息
python cli.py decode 0x... -v
```

## 5. 运行测试

```bash
python -m unittest test_decoder.py -v
```

## 6. 示例文件

- **examples.py**: Python 使用示例
- **README.md**: 完整文档
- **API.md**: API 参考
- **DEPLOY.md**: 部署指南

## 7. 遇到问题？

- 检查 RPC 连接: `python cli.py decode 0x000... --rpc https://polygon-rpc.com`
- 查看详细日志: 添加 `-v` 标志
- 查看 DEPLOY.md 的故障排除部分

## 支持的交易所

| 名称 | 地址 | 类型 |
|------|------|------|
| CTF Exchange | 0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E | 二元市场 |
| NegRisk CTF | 0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a | 多结果市场 |

## 核心概念

### OrderFilled 事件

当两笔订单在 Polymarket 匹配时触发。包含：

- **maker**: 挂单方
- **taker**: 吃单方
- **makerAssetId**: maker 给出的资产（0 = USDC, 其他 = Token ID）
- **takerAssetId**: taker 给出的资产
- **价格**: makerAmount / takerAmount（单位 USDC）
- **方向**: 
  - BUY: maker 出 USDC，购买 Token
  - SELL: taker 出 USDC，seller 卖出 Token

### 数量单位

- **USDC**: 6 位小数（1000000 = 1.0 USDC）
- **Token**: 最小单位（1000000 = 1.0 份头寸）

### 价格计算

```
price = USDC_amount / Token_amount
```

例如：
- 支付 1.0 USDC，获得 2.0 Token → price = 0.5 USDC/Token
- 支付 2.0 USDC，获得 1.0 Token → price = 2.0 USDC/Token

## 下一步

- 查阅 **README.md** 了解完整功能
- 查阅 **API.md** 了解 API 详情
- 查阅 **DEPLOY.md** 了解大规模部署
- 运行 **examples.py** 查看更多示例
