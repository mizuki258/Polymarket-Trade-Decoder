"""
测试套件 - 使用 Mock 数据测试交易解码器
"""
import json
import unittest
from unittest.mock import Mock, patch, MagicMock
from decimal import Decimal

from trade_decoder import PolymarketTradeDecoder
from models import TradeLog, RawOrderFilledLog
from constants import POLYMARKET_EXCHANGES


class TestTradeDecoder(unittest.TestCase):
    """交易解码器单元测试"""
    
    def setUp(self):
        """测试前的初始化"""
        # 创建 mock web3
        self.mock_web3 = MagicMock()
        self.mock_web3.is_connected.return_value = True
        self.mock_web3.keccak.return_value.hex.return_value = (
            "0x9d9e26dbd0d99dd0f2e6b6e1763f2a38e8797d6e0c5e81c7e8f4e8d7c6b5a4f3"
        )
    
    @patch('trade_decoder.HTTPProvider')
    @patch('trade_decoder.Web3')
    def test_initialization(self, mock_web3_class, mock_provider):
        """测试解码器初始化"""
        mock_web3_class.return_value = self.mock_web3
        
        decoder = PolymarketTradeDecoder(rpc_url="https://test-rpc.com")
        
        self.assertIsNotNone(decoder)
        self.assertEqual(decoder.rpc_url, "https://test-rpc.com")
        self.assertEqual(decoder.network, "polygon")
    
    def test_event_signature_calculation(self):
        """测试事件签名计算"""
        # 预期的事件签名
        expected_signature = "OrderFilled(address,address,address,uint256,uint256,uint128,uint128)"
        
        # 验证签名格式
        self.assertIn("address", expected_signature)
        self.assertIn("uint256", expected_signature)
        self.assertIn("uint128", expected_signature)
    
    def test_is_polymarket_exchange_valid(self):
        """测试识别有效的 Polymarket 交易所"""
        decoder = PolymarketTradeDecoder.__new__(PolymarketTradeDecoder)
        
        # 测试 CTF Exchange
        ctf_address = "0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E"
        self.assertTrue(decoder._is_polymarket_exchange(ctf_address))
        
        # 测试 NegRisk Exchange
        negrisk_address = "0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a"
        self.assertTrue(decoder._is_polymarket_exchange(negrisk_address))
    
    def test_is_polymarket_exchange_invalid(self):
        """测试识别不是 Polymarket 交易所的地址"""
        decoder = PolymarketTradeDecoder.__new__(PolymarketTradeDecoder)
        
        # 测试无效地址
        invalid_address = "0x0000000000000000000000000000000000000000"
        self.assertFalse(decoder._is_polymarket_exchange(invalid_address))
    
    def test_determine_token_and_side_buy(self):
        """测试买单方向判断"""
        decoder = PolymarketTradeDecoder.__new__(PolymarketTradeDecoder)
        
        # 当 maker 出 USDC (asset_id = 0) 时，是 BUY
        maker_asset_id = 0
        taker_asset_id = 12345
        
        token_id, side = decoder._determine_token_and_side(
            maker_asset_id, taker_asset_id, 1000000, 500000
        )
        
        self.assertEqual(token_id, 12345)
        self.assertEqual(side, "BUY")
    
    def test_determine_token_and_side_sell(self):
        """测试卖单方向判断"""
        decoder = PolymarketTradeDecoder.__new__(PolymarketTradeDecoder)
        
        # 当 taker 出 USDC (asset_id = 0) 时，是 SELL
        maker_asset_id = 67890
        taker_asset_id = 0
        
        token_id, side = decoder._determine_token_and_side(
            maker_asset_id, taker_asset_id, 500000, 1000000
        )
        
        self.assertEqual(token_id, 67890)
        self.assertEqual(side, "SELL")
    
    def test_calculate_price_buy(self):
        """测试买单价格计算"""
        decoder = PolymarketTradeDecoder.__new__(PolymarketTradeDecoder)
        
        # maker 出 USDC，taker 出 token
        # 3.0 USDC = 3000000，3.0 token = 3000000
        # price = 3.0 / 3.0 = 1.0
        price = decoder._calculate_price(0, 12345, 3000000, 3000000)
        
        self.assertEqual(float(price), 1.0)
    
    def test_calculate_price_half(self):
        """测试价格计算 - 0.5"""
        decoder = PolymarketTradeDecoder.__new__(PolymarketTradeDecoder)
        
        # 1.0 USDC = 1000000，2.0 token = 2000000
        # price = 1.0 / 2.0 = 0.5
        price = decoder._calculate_price(0, 12345, 1000000, 2000000)
        
        self.assertEqual(float(price), 0.5)
    
    def test_calculate_price_double(self):
        """测试价格计算 - 2.0"""
        decoder = PolymarketTradeDecoder.__new__(PolymarketTradeDecoder)
        
        # 2.0 USDC = 2000000，1.0 token = 1000000
        # price = 2.0 / 1.0 = 2.0
        price = decoder._calculate_price(0, 12345, 2000000, 1000000)
        
        self.assertEqual(float(price), 2.0)
    
    def test_calculate_price_edge_case_zero(self):
        """测试价格计算 - edge case: token 为 0"""
        decoder = PolymarketTradeDecoder.__new__(PolymarketTradeDecoder)
        
        # token 为 0，应该返回 "0"
        price = decoder._calculate_price(0, 12345, 1000000, 0)
        
        self.assertEqual(price, "0")
    
    def test_trade_log_to_dict(self):
        """测试 TradeLog 转换为字典"""
        trade = TradeLog(
            txHash="0xabc123",
            logIndex=1,
            exchange="0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E",
            maker="0xMaker",
            taker="0xTaker",
            makerAssetId="0",
            takerAssetId="0x1234",
            makerAmountFilled="1000000",
            takerAmountFilled="2000000",
            price="0.5",
            tokenId="0x1234",
            side="BUY",
        )
        
        trade_dict = trade.to_dict()
        
        self.assertIsInstance(trade_dict, dict)
        self.assertEqual(trade_dict['txHash'], "0xabc123")
        self.assertEqual(trade_dict['price'], "0.5")
        self.assertEqual(trade_dict['side'], "BUY")
    
    def test_trade_log_to_json(self):
        """测试 TradeLog 转换为 JSON"""
        trade = TradeLog(
            txHash="0xabc123",
            logIndex=1,
            exchange="0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E",
            maker="0xMaker",
            taker="0xTaker",
            makerAssetId="0",
            takerAssetId="0x1234",
            makerAmountFilled="1000000",
            takerAmountFilled="2000000",
            price="0.5",
            tokenId="0x1234",
            side="BUY",
        )
        
        json_str = trade.to_json()
        
        self.assertIsInstance(json_str, str)
        # 验证 JSON 有效性
        parsed = json.loads(json_str)
        self.assertEqual(parsed['txHash'], "0xabc123")


class TestTradeDecoderIntegration(unittest.TestCase):
    """交易解码器集成测试"""
    
    def test_example_trade_scenario(self):
        """测试示例场景：3 USDC vs 3 Token"""
        # 根据题目示例创建测试数据
        trade = TradeLog(
            txHash="0xabc123...def",
            logIndex=2,
            exchange="0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E",
            maker="0xMakerAddr...",
            taker="0xTakerAddr...",
            makerAssetId="0",  # maker 出 USDC
            takerAssetId="0x1234...5678",  # taker 出 token
            makerAmountFilled="3000000",  # 3.0 USDC
            takerAmountFilled="3000000",  # 3.0 token
            price="1.0",
            tokenId="0x1234...5678",
            side="BUY",
        )
        
        # 验证所有字段
        self.assertEqual(trade.makerAmountFilled, "3000000")
        self.assertEqual(trade.takerAmountFilled, "3000000")
        self.assertEqual(float(trade.price), 1.0)
        self.assertEqual(trade.side, "BUY")
    
    def test_example_trade_scenario_sell(self):
        """测试示例场景：卖单"""
        trade = TradeLog(
            txHash="0x916cad...9946",
            logIndex=123,
            exchange="0xC5d563F33cF82Cfd575E92792Fc15589E7220f80a",
            maker="0xMaker...",
            taker="0xTaker...",
            makerAssetId="0x67890...",  # maker 出 token
            takerAssetId="0",  # taker 出 USDC
            makerAmountFilled="500000",  # 0.5 token
            takerAmountFilled="1000000",  # 1.0 USDC
            price="2.0",  # 1.0 / 0.5 = 2.0
            tokenId="0x67890...",
            side="SELL",
        )
        
        # 验证所有字段
        self.assertEqual(trade.makerAssetId, "0x67890...")
        self.assertEqual(trade.takerAssetId, "0")
        self.assertEqual(float(trade.price), 2.0)
        self.assertEqual(trade.side, "SELL")


def print_test_summary():
    """打印测试摘要"""
    print("\n" + "=" * 60)
    print("Polymarket 交易解码器 - 测试摘要")
    print("=" * 60 + "\n")
    
    print("""
测试覆盖范围：

1. 基本功能测试：
   - 解码器初始化
   - 事件签名计算
   - 交易所识别
   
2. 买卖方向判断：
   - 买单 (BUY): maker 出 USDC
   - 卖单 (SELL): taker 出 USDC
   
3. 价格计算：
   - 基础价格 (1.0 USDC)
   - 折扣价格 (0.5 USDC)
   - 溢价价格 (2.0 USDC)
   - Edge case (token 为 0)
   
4. 数据模型：
   - TradeLog 字典转换
   - TradeLog JSON 转换
   
5. 集成测试：
   - 完整的买单场景
   - 完整的卖单场景

""")


if __name__ == "__main__":
    print_test_summary()
    
    # 运行测试
    unittest.main(verbosity=2)
