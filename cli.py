#!/usr/bin/env python3
"""
Polymarket 交易日志解码器 - 命令行工具

用法:
  python cli.py decode <tx_hash>              # 解码单笔交易
  python cli.py batch <file>                  # 批量解码（JSON 文件）
  python cli.py analyze <file>                # 分析解码结果
  python cli.py --help                        # 显示帮助信息
"""
import sys
import json
import argparse
import logging
from pathlib import Path
from typing import List

from trade_decoder import PolymarketTradeDecoder
from models import TradeLog


def setup_logging(verbose: bool = False):
    """设置日志"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )


def decode_command(args):
    """解码单笔交易"""
    print(f"\n解码交易: {args.tx_hash}")
    print("-" * 60)
    
    try:
        decoder = PolymarketTradeDecoder(rpc_url=args.rpc_url)
        trades = decoder.decode_transaction(args.tx_hash)
        
        if not trades:
            print("❌ 未找到 OrderFilled 事件")
            return 1
        
        print(f"✓ 找到 {len(trades)} 条交易记录\n")
        
        for i, trade in enumerate(trades, 1):
            print(f"交易 {i}:")
            print(json.dumps(trade.to_dict(), indent=2))
            print()
        
        # 保存结果
        if args.output:
            decoder.save_results(trades, args.output)
            print(f"✓ 已保存到: {args.output}")
        
        return 0
        
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return 1


def batch_command(args):
    """批量解码交易"""
    print(f"\n批量解码交易列表: {args.file}")
    print("-" * 60)
    
    try:
        # 读取交易列表
        with open(args.file, 'r') as f:
            data = json.load(f)
        
        # 支持两种格式：
        # 1. 直接的哈希数组: ["0x...", "0x..."]
        # 2. 对象数组: [{"hash": "0x...", ...}]
        if isinstance(data, list):
            if isinstance(data[0], dict):
                tx_hashes = [item.get('hash') or item.get('txHash') for item in data]
            else:
                tx_hashes = data
        else:
            print(f"❌ 无效的文件格式")
            return 1
        
        decoder = PolymarketTradeDecoder(rpc_url=args.rpc_url)
        all_trades = []
        
        for i, tx_hash in enumerate(tx_hashes, 1):
            print(f"\n[{i}/{len(tx_hashes)}] 处理: {tx_hash}")
            try:
                trades = decoder.decode_transaction(tx_hash)
                all_trades.extend(trades)
                print(f"  ✓ 找到 {len(trades)} 条记录")
            except Exception as e:
                print(f"  ❌ 失败: {str(e)}")
        
        print(f"\n总共: {len(all_trades)} 条交易")
        
        # 保存结果
        if args.output:
            decoder.save_results(all_trades, args.output)
            print(f"✓ 已保存到: {args.output}")
        
        return 0
        
    except FileNotFoundError:
        print(f"❌ 文件不存在: {args.file}")
        return 1
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return 1


def analyze_command(args):
    """分析解码结果"""
    print(f"\n分析交易数据: {args.file}")
    print("-" * 60)
    
    try:
        # 读取交易数据
        with open(args.file, 'r') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            print("❌ 文件格式应该是列表")
            return 1
        
        trades = data
        print(f"\n总交易数: {len(trades)}")
        
        # 统计买卖方向
        buy_count = sum(1 for t in trades if t.get('side') == 'BUY')
        sell_count = sum(1 for t in trades if t.get('side') == 'SELL')
        
        print(f"\n买卖统计:")
        print(f"  买单 (BUY):  {buy_count} ({buy_count/len(trades)*100:.1f}%)")
        print(f"  卖单 (SELL): {sell_count} ({sell_count/len(trades)*100:.1f}%)")
        
        # 统计交易所
        exchanges = {}
        for trade in trades:
            exchange = trade.get('exchange')
            exchanges[exchange] = exchanges.get(exchange, 0) + 1
        
        print(f"\n交易所分布:")
        for exchange, count in sorted(exchanges.items(), key=lambda x: x[1], reverse=True):
            print(f"  {exchange}: {count} ({count/len(trades)*100:.1f}%)")
        
        # 价格统计
        prices = []
        for trade in trades:
            try:
                price = float(trade.get('price', 0))
                if price > 0:
                    prices.append(price)
            except (ValueError, TypeError):
                pass
        
        if prices:
            print(f"\n价格统计:")
            print(f"  最高: {max(prices):.8f} USDC")
            print(f"  最低: {min(prices):.8f} USDC")
            print(f"  平均: {sum(prices)/len(prices):.8f} USDC")
            print(f"  中位数: {sorted(prices)[len(prices)//2]:.8f} USDC")
        
        # 根据 Token 分组
        tokens = {}
        for trade in trades:
            token = trade.get('tokenId')
            tokens[token] = tokens.get(token, 0) + 1
        
        print(f"\nToken 统计: {len(tokens)} 个不同的 Token")
        top_tokens = sorted(tokens.items(), key=lambda x: x[1], reverse=True)[:5]
        for token, count in top_tokens:
            print(f"  {token}: {count} 条")
        
        return 0
        
    except FileNotFoundError:
        print(f"❌ 文件不存在: {args.file}")
        return 1
    except json.JSONDecodeError:
        print(f"❌ JSON 格式错误")
        return 1
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return 1


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Polymarket 交易日志解码器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 解码单笔交易
  python cli.py decode 0x916cad...
  
  # 解码并保存结果
  python cli.py decode 0x916cad... -o result.json
  
  # 批量解码
  python cli.py batch transactions.json
  
  # 分析结果
  python cli.py analyze result.json
  
  # 使用自定义 RPC
  python cli.py decode 0x916cad... --rpc https://my-rpc.com
  
  # 显示详细日志
  python cli.py decode 0x916cad... -v
        """
    )
    
    # 全局选项
    parser.add_argument(
        '--rpc',
        default='https://polygon-rpc.com',
        help='Polygon RPC URL (默认: https://polygon-rpc.com)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='显示详细日志'
    )
    
    # 子命令
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # decode 命令
    decode_parser = subparsers.add_parser('decode', help='解码单笔交易')
    decode_parser.add_argument('tx_hash', help='交易哈希')
    decode_parser.add_argument('-o', '--output', help='输出文件')
    decode_parser.set_defaults(func=decode_command)
    
    # batch 命令
    batch_parser = subparsers.add_parser('batch', help='批量解码交易')
    batch_parser.add_argument('file', help='交易列表 JSON 文件')
    batch_parser.add_argument('-o', '--output', help='输出文件')
    batch_parser.set_defaults(func=batch_command)
    
    # analyze 命令
    analyze_parser = subparsers.add_parser('analyze', help='分析交易数据')
    analyze_parser.add_argument('file', help='交易数据 JSON 文件')
    analyze_parser.set_defaults(func=analyze_command)
    
    # 解析参数
    args = parser.parse_args()
    
    # 设置日志
    setup_logging(args.verbose)
    
    # 如果没有指定命令，显示帮助
    if not args.command:
        parser.print_help()
        return 1
    
    # 执行命令
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
