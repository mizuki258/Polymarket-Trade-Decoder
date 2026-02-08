"""
Polymarket 常量定义
"""

# Polygon 链的 RPC 端点
POLYGON_RPC_URLS = {
    "default": "https://polygon-rpc.com",
    "alchemy": "https://polygon-mainnet.g.alchemy.com/v2/",
    "infura": "https://polygon-mainnet.infura.io/v3/",
}

# Polymarket 交易所合约地址
POLYMARKET_EXCHANGES = {
    "CTF_EXCHANGE": "0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E".lower(),
    "NEGRISK_CTF_EXCHANGE": "0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a".lower(),
}

# OrderFilled 事件签名
# Keccak-256("OrderFilled(address indexed exchange, address indexed maker, address indexed taker, uint256 makerAssetId, uint256 takerAssetId, uint128 makerAmountFilled, uint128 takerAmountFilled)")
ORDER_FILLED_TOPIC = "0x9d9e26dbd0d99dd0f2e6b6e1763f2a38e8797d6e0c5e81c7e8f4e8d7c6b5a4f3"

# 也支持其他可能的事件签名变体（根据合约版本）
# 这是一个通用的事件签名列表
ORDER_FILLED_TOPICS = [
    "0x9d9e26dbd0d99dd0f2e6b6e1763f2a38e8797d6e0c5e81c7e8f4e8d7c6b5a4f3",
]

# USDC 精度（6位小数）
USDC_DECIMALS = 6
USDC_MULTIPLIER = 10 ** USDC_DECIMALS

# 资产类型
ASSET_TYPES = {
    "USDC": 0,  # USDC 或稳定币
    "TOKEN": 1,  # Outcome Token
}

# 成交方向
SIDES = {
    "BUY": "BUY",
    "SELL": "SELL",
}

# 数据验证规则
VALIDATION_RULES = {
    "min_amount": 0,
    "max_amount": 10 ** 30,  # 非常大的数字
    "address_length": 42,  # 0x + 40 hex chars
}
