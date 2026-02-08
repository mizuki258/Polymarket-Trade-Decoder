"""
交易日志解码器 - 使用示例和测试
"""
import json
from trade_decoder import PolymarketTradeDecoder
from models import TradeLog


def example_decode_transaction():
    """示例 1: 解码单笔交易"""
    print("=" * 60)
    print("示例 1: 解码单笔交易")
    print("=" * 60)
    
    try:
        # 初始化解码器
        decoder = PolymarketTradeDecoder()
        
        # 使用实际的交易哈希
        # 注意：这里使用的是示例哈希，需要替换为真实的交易哈希
        tx_hash = "0x916cad92c73f2f08d33bcc17f667c2b6b5946"
        
        print(f"解析交易: {tx_hash}")
        trades = decoder.decode_transaction(tx_hash)
        
        if trades:
            print(f"\n找到 {len(trades)} 条 OrderFilled 事件\n")
            for i, trade in enumerate(trades, 1):
                print(f"交易 {i}:")
                print(json.dumps(trade.to_dict(), indent=2))
                print()
        else:
            print("未找到 OrderFilled 事件")
        
        return trades
        
    except Exception as e:
        print(f"错误: {str(e)}")
        return []


def example_create_manual_trade():
    """示例 2: 手动创建 TradeLog 对象"""
    print("=" * 60)
    print("示例 2: 手动创建 TradeLog 对象（演示数据结构）")
    print("=" * 60)
    
    # 根据题目示例数据创建一个 TradeLog
    trade = TradeLog(
        txHash="0xabc123...def",
        logIndex=2,
        exchange="0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E",
        maker="0xMakerAddr123...",
        taker="0xTakerAddr456...",
        makerAssetId="0",  # maker 出 USDC
        takerAssetId="0x1234...5678",  # taker 出 Outcome Token
        makerAmountFilled="3000000",  # 3.000000 USDC
        takerAmountFilled="3000000",  # 3.000000 token
        price="1.0",  # (3.0 USDC) / (3.0 token) = 1.0
        tokenId="0x1234...5678",
        side="BUY",  # maker 买入 token
    )
    
    print(json.dumps(trade.to_dict(), indent=2))
    return trade


def example_batch_decode():
    """示例 3: 批量解码多笔交易"""
    print("=" * 60)
    print("示例 3: 批量解码多笔交易")
    print("=" * 60)
    
    try:
        decoder = PolymarketTradeDecoder()
        
        # 示例交易哈希列表（需要替换为真实哈希）
        tx_hashes = [
            "0x0000000000000000000000000000000000000000000000000000000000000001",
            "0x0000000000000000000000000000000000000000000000000000000000000002",
            "0x0000000000000000000000000000000000000000000000000000000000000003",
        ]
        
        all_trades = []
        for tx_hash in tx_hashes:
            print(f"\n处理交易: {tx_hash}")
            try:
                trades = decoder.decode_transaction(tx_hash)
                all_trades.extend(trades)
                print(f"  找到 {len(trades)} 条记录")
            except Exception as e:
                print(f"  处理失败: {str(e)}")
        
        print(f"\n总共解析: {len(all_trades)} 条交易记录")
        
        # 保存所有结果
        if all_trades:
            decoder.save_results(all_trades, "batch_trades.json")
        
        return all_trades
        
    except Exception as e:
        print(f"错误: {str(e)}")
        return []


def example_analyze_trades():
    """示例 4: 分析交易数据"""
    print("=" * 60)
    print("示例 4: 分析交易数据")
    print("=" * 60)
    
    # 创建示例交易数据
    trades = [
        TradeLog(
            txHash="0x1111...",
            logIndex=0,
            exchange="0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E",
            maker="0xMaker1",
            taker="0xTaker1",
            makerAssetId="0",
            takerAssetId="0xToken1",
            makerAmountFilled="1000000",
            takerAmountFilled="2000000",
            price="0.5",
            tokenId="0xToken1",
            side="BUY",
        ),
        TradeLog(
            txHash="0x2222...",
            logIndex=0,
            exchange="0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a",
            maker="0xMaker2",
            taker="0xTaker2",
            makerAssetId="0xToken2",
            takerAssetId="0",
            makerAmountFilled="1000000",
            takerAmountFilled="500000",
            price="2.0",
            tokenId="0xToken2",
            side="SELL",
        ),
    ]
    
    print(f"总交易数: {len(trades)}")
    
    # 统计买卖方向
    buy_trades = [t for t in trades if t.side == "BUY"]
    sell_trades = [t for t in trades if t.side == "SELL"]
    print(f"买单: {len(buy_trades)}")
    print(f"卖单: {len(sell_trades)}")
    
    # 统计交易所
    exchanges = {}
    for trade in trades:
        if trade.exchange not in exchanges:
            exchanges[trade.exchange] = 0
        exchanges[trade.exchange] += 1
    
    print("\n交易所分布:")
    for exchange, count in exchanges.items():
        print(f"  {exchange}: {count} 条")
    
    # 价格统计
    prices = [float(t.price) for t in trades]
    print(f"\n价格统计:")
    print(f"  最高: {max(prices)}")
    print(f"  最低: {min(prices)}")
    print(f"  平均: {sum(prices) / len(prices):.4f}")
    
    return trades


def print_usage():
    """打印使用说明"""
    print("\n" + "=" * 60)
    print("Polymarket 交易日志解码器 - 使用说明")
    print("=" * 60 + "\n")
    
    print("""
快速开始:

1. 安装依赖:
   pip install -r requirements.txt

2. 初始化解码器:
   from trade_decoder import PolymarketTradeDecoder
   decoder = PolymarketTradeDecoder()

3. 解码交易:
   trades = decoder.decode_transaction("0x...")
   
4. 输出结果:
   for trade in trades:
       print(trade.to_dict())

说明:
- 解码器自动连接到 Polygon RPC
- 支持两种交易所合约: CTF_EXCHANGE 和 NEGRISK_CTF_EXCHANGE
- 自动过滤 OrderFilled 事件
- 自动计算价格和确定买卖方向

API 文档:
- decode_transaction(tx_hash): 解码单笔交易
- save_results(trades, output_file): 保存结果到 JSON 文件

""")


def main():
    """运行所有示例"""
    print("\n")
    print_usage()
    
    # 运行示例 2（演示数据结构）
    manual_trade = example_create_manual_trade()
    
    # 运行示例 4（分析数据）
    print("\n")
    analyzed_trades = example_analyze_trades()
    
    # 注意：示例 1 和 3 需要真实的交易哈希，所以注释掉
    # 如果要测试，请替换为实际的交易哈希
    # example_decode_transaction()
    # example_batch_decode()
    
    print("\n" + "=" * 60)
    print("所有示例完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
