import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from binance.client import Client
from binance.exceptions import BinanceAPIException

from utils.logger import logger


FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"


class BasicBot:
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        self.client = None
        self._initialize_client()

    def _initialize_client(self) -> None:
        try:
            logger.info("Initializing Binance Futures client")
            
            self.client = Client(self.api_key, self.api_secret)
            
            if self.testnet:
                self.client.FUTURES_URL = FUTURES_TESTNET_URL
                self.client.FUTURES_TESTNET = True
            
            self._validate_connection()
            
            logger.info("Binance Futures client initialized successfully")
            
        except BinanceAPIException as e:
            logger.error(f"Binance API error during initialization: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize client: {str(e)}")
            raise

    def _validate_connection(self) -> None:
        try:
            self.client.futures_ping()
            logger.info("Connection to Binance Futures validated")
        except BinanceAPIException as e:
            logger.error(f"Connection validation failed: {e.message}")
            raise

    def get_account_balance(self) -> list:
        try:
            logger.info("Fetching account balance")
            balances = self.client.futures_account_balance()
            logger.info(f"Retrieved {len(balances)} balance entries")
            return balances
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch account balance: {e.message}")
            raise

    def get_symbol_price(self, symbol: str) -> dict:
        try:
            logger.info(f"Fetching price for {symbol}")
            price = self.client.futures_symbol_ticker(symbol=symbol)
            logger.info(f"Price for {symbol}: {price['price']}")
            return price
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch price for {symbol}: {e.message}")
            raise

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        self._validate_order_params(symbol, side, quantity)
        
        try:
            logger.info(f"Placing MARKET order: {side} {quantity} {symbol}")
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type="MARKET",
                quantity=quantity
            )
            
            logger.info(f"MARKET order placed successfully: orderId={order['orderId']}, status={order['status']}")
            logger.info(f"Order response: {order}")
            
            return order
            
        except BinanceAPIException as e:
            logger.error(f"Failed to place MARKET order: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error placing MARKET order: {str(e)}")
            raise

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> dict:
        self._validate_order_params(symbol, side, quantity)
        self._validate_price(price)
        
        try:
            logger.info(f"Placing LIMIT order: {side} {quantity} {symbol} @ {price}")
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type="LIMIT",
                timeInForce="GTC",
                quantity=quantity,
                price=price
            )
            
            logger.info(f"LIMIT order placed successfully: orderId={order['orderId']}, status={order['status']}")
            logger.info(f"Order response: {order}")
            
            return order
            
        except BinanceAPIException as e:
            logger.error(f"Failed to place LIMIT order: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error placing LIMIT order: {str(e)}")
            raise

    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float) -> dict:
        self._validate_order_params(symbol, side, quantity)
        self._validate_price(price)
        self._validate_price(stop_price)
        
        try:
            logger.info(f"Placing STOP_LIMIT order: {side} {quantity} {symbol} @ {price}, stop @ {stop_price}")
            
            order = self.client.futures_create_order(
                symbol=symbol.upper(),
                side=side.upper(),
                type="STOP",
                timeInForce="GTC",
                quantity=quantity,
                price=price,
                stopPrice=stop_price
            )
            
            logger.info(f"STOP_LIMIT order placed successfully: orderId={order['orderId']}, status={order['status']}")
            logger.info(f"Order response: {order}")
            
            return order
            
        except BinanceAPIException as e:
            logger.error(f"Failed to place STOP_LIMIT order: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error placing STOP_LIMIT order: {str(e)}")
            raise

    def _validate_order_params(self, symbol: str, side: str, quantity: float) -> None:
        if not symbol or not isinstance(symbol, str):
            logger.error("Invalid symbol provided")
            raise ValueError("Symbol must be a non-empty string")
        
        side_upper = side.upper() if isinstance(side, str) else ""
        if side_upper not in ("BUY", "SELL"):
            logger.error(f"Invalid side provided: {side}")
            raise ValueError("Side must be 'BUY' or 'SELL'")
        
        if not isinstance(quantity, (int, float)) or quantity <= 0:
            logger.error(f"Invalid quantity provided: {quantity}")
            raise ValueError("Quantity must be a positive number")

    def _validate_price(self, price: float) -> None:
        if not isinstance(price, (int, float)) or price <= 0:
            logger.error(f"Invalid price provided: {price}")
            raise ValueError("Price must be a positive number")
