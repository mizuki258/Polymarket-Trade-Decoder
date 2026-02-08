"""
数据模型定义
"""
from dataclasses import dataclass, asdict
from typing import Optional
from decimal import Decimal


@dataclass
class TradeLog:
    """单笔交易日志结构"""
    
    txHash: str  # 交易哈希
    logIndex: int  # 日志索引
    exchange: str  # 交易所地址
    maker: str  # 挂单方地址
    taker: str  # 吃单方地址
    makerAssetId: str  # maker 资产 ID
    takerAssetId: str  # taker 资产 ID
    makerAmountFilled: str  # maker 成交数量
    takerAmountFilled: str  # taker 成交数量
    price: str  # 成交价格
    tokenId: str  # Outcome Token ID
    side: str  # 买卖方向（BUY/SELL）
    
    def to_dict(self):
        """转换为字典"""
        return asdict(self)
    
    def to_json(self):
        """转换为 JSON 格式（字符串）"""
        import json
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class RawOrderFilledLog:
    """原始 OrderFilled 日志数据"""
    
    address: str  # 合约地址
    topics: list  # 日志 topics
    data: str  # 日志数据（十六进制）
    blockNumber: int  # 区块号
    transactionHash: str  # 交易哈希
    transactionIndex: int  # 交易索引
    blockHash: str  # 区块哈希
    logIndex: int  # 日志索引
    removed: bool  # 是否被移除
    
    @classmethod
    def from_dict(cls, raw_log: dict):
        """从 RPC 响应字典创建对象"""
        return cls(
            address=raw_log.get('address', ''),
            topics=raw_log.get('topics', []),
            data=raw_log.get('data', ''),
            blockNumber=raw_log.get('blockNumber', 0),
            transactionHash=raw_log.get('transactionHash', ''),
            transactionIndex=raw_log.get('transactionIndex', 0),
            blockHash=raw_log.get('blockHash', ''),
            logIndex=raw_log.get('logIndex', 0),
            removed=raw_log.get('removed', False),
        )


@dataclass
class TransactionReceipt:
    """交易收据数据"""
    
    transactionHash: str
    blockNumber: int
    blockHash: str
    gasUsed: int
    logs: list
    status: int  # 1 = success, 0 = failed
    
    @classmethod
    def from_dict(cls, raw_receipt: dict):
        """从 RPC 响应字典创建对象"""
        logs = [RawOrderFilledLog.from_dict(log) for log in raw_receipt.get('logs', [])]
        return cls(
            transactionHash=raw_receipt.get('transactionHash', ''),
            blockNumber=raw_receipt.get('blockNumber', 0),
            blockHash=raw_receipt.get('blockHash', ''),
            gasUsed=raw_receipt.get('gasUsed', 0),
            logs=logs,
            status=raw_receipt.get('status', 0),
        )
