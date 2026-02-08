"""
交易日志解码器 - 核心实现
"""
import json
import logging
from typing import List, Optional, Tuple
from decimal import Decimal
from web3 import Web3
from web3.providers import HTTPProvider

from constants import (
    POLYGON_RPC_URLS,
    POLYMARKET_EXCHANGES,
    USDC_DECIMALS,
    USDC_MULTIPLIER,
)
from models import TradeLog, TransactionReceipt, RawOrderFilledLog


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PolymarketTradeDecoder:
    """
    Polymarket 交易日志解码器
    
    用于解析 Polygon 链上 Polymarket 交易所的 OrderFilled 事件
    """
    
    # OrderFilled 事件的 ABI 定义
    ORDER_FILLED_ABI = {
        "type": "event",
        "name": "OrderFilled",
        "inputs": [
            {
                "name": "exchange",
                "type": "address",
                "indexed": True
            },
            {
                "name": "maker",
                "type": "address",
                "indexed": True
            },
            {
                "name": "taker",
                "type": "address",
                "indexed": True
            },
            {
                "name": "makerAssetId",
                "type": "uint256",
                "indexed": False
            },
            {
                "name": "takerAssetId",
                "type": "uint256",
                "indexed": False
            },
            {
                "name": "makerAmountFilled",
                "type": "uint128",
                "indexed": False
            },
            {
                "name": "takerAmountFilled",
                "type": "uint128",
                "indexed": False
            }
        ]
    }
    
    def __init__(self, rpc_url: str = None, network: str = "polygon"):
        """
        初始化解码器
        
        Args:
            rpc_url: Polygon RPC URL
            network: 网络名称（默认 polygon）
        """
        if rpc_url is None:
            rpc_url = POLYGON_RPC_URLS.get("default")
        
        self.web3 = Web3(HTTPProvider(rpc_url))
        self.network = network
        self.rpc_url = rpc_url
        
        # 验证连接
        if not self.web3.is_connected():
            raise ConnectionError(f"无法连接到 RPC: {rpc_url}")
        
        logger.info(f"已连接到 {network} 网络，RPC: {rpc_url}")
        
        # 计算 OrderFilled 事件签名
        self.order_filled_topic = self._calculate_event_signature()
        logger.info(f"OrderFilled 事件签名: {self.order_filled_topic}")
    
    def _calculate_event_signature(self) -> str:
        """
        计算 OrderFilled 事件的签名哈希
        
        Returns:
            事件签名哈希（topic）
        """
        # OrderFilled(address indexed exchange, address indexed maker, address indexed taker, uint256 makerAssetId, uint256 takerAssetId, uint128 makerAmountFilled, uint128 takerAmountFilled)
        signature = "OrderFilled(address,address,address,uint256,uint256,uint128,uint128)"
        topic = self.web3.keccak(text=signature).hex()
        return topic
    
    def decode_transaction(self, tx_hash: str) -> List[TradeLog]:
        """
        解码单笔交易中的所有 OrderFilled 事件
        
        Args:
            tx_hash: 交易哈希
            
        Returns:
            TradeLog 对象列表
        """
        # 规范化交易哈希
        if not tx_hash.startswith("0x"):
            tx_hash = "0x" + tx_hash
        
        logger.info(f"开始解析交易: {tx_hash}")
        
        try:
            # 获取交易收据
            receipt = self._get_transaction_receipt(tx_hash)
            if not receipt:
                logger.warning(f"无法获取交易收据: {tx_hash}")
                return []
            
            if receipt['status'] != 1:
                logger.warning(f"交易失败: {tx_hash}")
                return []
            
            # 过滤和解析 OrderFilled 事件
            trades = self._parse_order_filled_events(receipt)
            
            logger.info(f"成功解析 {len(trades)} 条交易记录")
            return trades
            
        except Exception as e:
            logger.error(f"解析交易出错 {tx_hash}: {str(e)}")
            raise
    
    def _get_transaction_receipt(self, tx_hash: str) -> Optional[dict]:
        """
        获取交易收据
        
        Args:
            tx_hash: 交易哈希
            
        Returns:
            交易收据字典，如果不存在返回 None
        """
        try:
            receipt = self.web3.eth.get_transaction_receipt(tx_hash)
            return receipt
        except Exception as e:
            logger.error(f"获取交易收据失败: {str(e)}")
            return None
    
    def _parse_order_filled_events(self, receipt: dict) -> List[TradeLog]:
        """
        从交易收据中解析 OrderFilled 事件
        
        Args:
            receipt: 交易收据
            
        Returns:
            TradeLog 对象列表
        """
        trades = []
        tx_hash = receipt['transactionHash']
        
        if not receipt['logs']:
            logger.info(f"交易 {tx_hash} 中没有日志")
            return trades
        
        for log in receipt['logs']:
            # 检查是否是 Polymarket 交易所的日志
            if not self._is_polymarket_exchange(log['address']):
                continue
            
            # 检查是否是 OrderFilled 事件
            if not self._is_order_filled_event(log):
                continue
            
            try:
                trade = self._decode_order_filled_log(log)
                trades.append(trade)
            except Exception as e:
                logger.warning(f"解析日志失败 (index {log['logIndex']}): {str(e)}")
                continue
        
        return trades
    
    def _is_polymarket_exchange(self, address: str) -> bool:
        """
        检查地址是否是 Polymarket 交易所
        
        Args:
            address: 合约地址
            
        Returns:
            是否是 Polymarket 交易所
        """
        normalized_address = address.lower()
        for exchange_addr in POLYMARKET_EXCHANGES.values():
            if normalized_address == exchange_addr:
                return True
        return False
    
    def _is_order_filled_event(self, log: dict) -> bool:
        """
        检查日志是否是 OrderFilled 事件
        
        Args:
            log: 日志条目
            
        Returns:
            是否是 OrderFilled 事件
        """
        topics = log.get('topics', [])
        if not topics:
            return False
        
        # 检查第一个 topic 是否是 OrderFilled 事件签名
        return topics[0].lower() == self.order_filled_topic.lower()
    
    def _decode_order_filled_log(self, log: dict) -> TradeLog:
        """
        解码单个 OrderFilled 日志
        
        Args:
            log: 日志条目
            
        Returns:
            TradeLog 对象
        """
        # 提取 indexed 参数（来自 topics）
        topics = log['topics']
        exchange = Web3.to_checksum_address("0x" + topics[1][-40:])
        maker = Web3.to_checksum_address("0x" + topics[2][-40:])
        taker = Web3.to_checksum_address("0x" + topics[3][-40:])
        
        # 解析 data 字段（非 indexed 参数）
        data = log['data']
        # data 包含：makerAssetId, takerAssetId, makerAmountFilled, takerAmountFilled
        # 每个参数是 32 字节（64 个十六进制字符）
        
        maker_asset_id = int(data[2:66], 16)
        taker_asset_id = int(data[66:130], 16)
        maker_amount = int(data[130:194], 16)
        taker_amount = int(data[194:258], 16)
        
        # 确定 tokenId 和 side
        token_id, side = self._determine_token_and_side(
            maker_asset_id, taker_asset_id, maker_amount, taker_amount
        )
        
        # 计算价格
        price = self._calculate_price(
            maker_asset_id, taker_asset_id, maker_amount, taker_amount
        )
        
        # 构建 TradeLog 对象
        return TradeLog(
            txHash=log['transactionHash'],
            logIndex=log['logIndex'],
            exchange=exchange,
            maker=maker,
            taker=taker,
            makerAssetId=hex(maker_asset_id),
            takerAssetId=hex(taker_asset_id),
            makerAmountFilled=str(maker_amount),
            takerAmountFilled=str(taker_amount),
            price=price,
            tokenId=hex(token_id),
            side=side,
        )
    
    def _determine_token_and_side(
        self,
        maker_asset_id: int,
        taker_asset_id: int,
        maker_amount: int,
        taker_amount: int
    ) -> Tuple[int, str]:
        """
        确定 Outcome Token ID 和交易方向
        
        Args:
            maker_asset_id: maker 的资产 ID
            taker_asset_id: taker 的资产 ID
            maker_amount: maker 的成交数量
            taker_amount: taker 的成交数量
            
        Returns:
            (token_id, side) 元组
        """
        # 根据 Polymarket 约定：
        # - 资产 ID 为 0 表示 USDC
        # - 非零资产 ID 表示 Outcome Token
        
        if maker_asset_id == 0:
            # maker 出 USDC，taker 出 Token -> BUY
            token_id = taker_asset_id
            side = "BUY"
        else:
            # taker 出 USDC，maker 出 Token -> SELL
            token_id = maker_asset_id
            side = "SELL"
        
        return token_id, side
    
    def _calculate_price(
        self,
        maker_asset_id: int,
        taker_asset_id: int,
        maker_amount: int,
        taker_amount: int
    ) -> str:
        """
        计算成交价格
        
        Args:
            maker_asset_id: maker 的资产 ID
            taker_asset_id: taker 的资产 ID
            maker_amount: maker 的成交数量
            taker_amount: taker 的成交数量
            
        Returns:
            价格字符串（USDC）
        """
        # 确定 USDC 数量和 Token 数量
        if maker_asset_id == 0:
            usdc_amount = Decimal(maker_amount)
            token_amount = Decimal(taker_amount)
        else:
            usdc_amount = Decimal(taker_amount)
            token_amount = Decimal(maker_amount)
        
        # 处理 edge case
        if token_amount == 0:
            return "0"
        
        # 计算价格: price = USDC / Token
        # 两者都以最小单位计数，所以直接除法
        price = usdc_amount / token_amount
        
        # 格式化为字符串（避免浮点精度问题）
        # 根据实际位数调整小数位
        price_str = str(price)
        
        # 如果是很长的小数，进行舍入（一般显示 4-6 位小数）
        try:
            price_decimal = Decimal(price_str)
            # 保留最多 8 位有效小数
            quantized_price = price_decimal.quantize(Decimal('0.00000001'))
            return str(quantized_price)
        except:
            return price_str
    
    def save_results(self, trades: List[TradeLog], output_file: str = None) -> str:
        """
        保存解析结果到文件
        
        Args:
            trades: TradeLog 对象列表
            output_file: 输出文件路径
            
        Returns:
            输出文件路径
        """
        if output_file is None:
            import time
            output_file = f"trades_{int(time.time())}.json"
        
        # 转换为字典列表
        trade_dicts = [trade.to_dict() for trade in trades]
        
        # 保存为 JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(trade_dicts, f, indent=2, ensure_ascii=False)
        
        logger.info(f"已保存 {len(trades)} 条交易记录到 {output_file}")
        return output_file


def main():
    """示例使用"""
    try:
        # 初始化解码器
        decoder = PolymarketTradeDecoder()
        
        # 示例交易哈希（需要替换为实际的交易哈希）
        tx_hash = "0x0000000000000000000000000000000000000000000000000000000000000000"
        
        # 解析交易
        trades = decoder.decode_transaction(tx_hash)
        
        # 输出结果
        for trade in trades:
            print(json.dumps(trade.to_dict(), indent=2))
        
        # 保存结果
        if trades:
            decoder.save_results(trades)
        else:
            print("未找到 OrderFilled 事件")
            
    except Exception as e:
        logger.error(f"发生错误: {str(e)}")
        raise


if __name__ == "__main__":
    main()
