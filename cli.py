import argparse
import sys
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv

from core.basic_bot import BasicBot
from utils.logger import logger


def parse_arguments():
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot"
    )
    
    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT)"
    )
    
    parser.add_argument(
        "--side",
        type=str,
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL"
    )
    
    parser.add_argument(
        "--order-type",
        type=str,
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT"
    )
    
    parser.add_argument(
        "--quantity",
        type=str,
        required=True,
        help="Order quantity"
    )
    
    parser.add_argument(
        "--price",
        type=str,
        default=None,
        help="Limit price (required for LIMIT and STOP_LIMIT orders)"
    )
    
    parser.add_argument(
        "--stop-price",
        type=str,
        default=None,
        help="Stop price (required for STOP_LIMIT orders)"
    )
    
    return parser.parse_args()


def validate_decimal(value, field_name):
    try:
        decimal_value = Decimal(value)
        if decimal_value <= 0:
            raise ValueError(f"{field_name} must be a positive number")
        return float(decimal_value)
    except InvalidOperation:
        raise ValueError(f"{field_name} must be a valid number")


def validate_inputs(args):
    order_type = args.order_type.upper()
    
    quantity = validate_decimal(args.quantity, "Quantity")
    
    price = None
    stop_price = None
    
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if args.price is None:
            raise ValueError(f"Price is required for {order_type} orders")
        price = validate_decimal(args.price, "Price")
    
    if order_type == "STOP_LIMIT":
        if args.stop_price is None:
            raise ValueError("Stop price is required for STOP_LIMIT orders")
        stop_price = validate_decimal(args.stop_price, "Stop price")
    
    return {
        "symbol": args.symbol.upper(),
        "side": args.side.upper(),
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price
    }


def print_order_result(order):
    print("\n" + "=" * 50)
    print("ORDER EXECUTION RESULT")
    print("=" * 50)
    print(f"Order ID:      {order.get('orderId')}")
    print(f"Symbol:        {order.get('symbol')}")
    print(f"Side:          {order.get('side')}")
    print(f"Type:          {order.get('type')}")
    print(f"Status:        {order.get('status')}")
    print(f"Quantity:      {order.get('origQty')}")
    
    if order.get('price') and float(order.get('price', 0)) > 0:
        print(f"Price:         {order.get('price')}")
    
    if order.get('stopPrice') and float(order.get('stopPrice', 0)) > 0:
        print(f"Stop Price:    {order.get('stopPrice')}")
    
    if order.get('avgPrice') and float(order.get('avgPrice', 0)) > 0:
        print(f"Avg Price:     {order.get('avgPrice')}")
    
    if order.get('executedQty') and float(order.get('executedQty', 0)) > 0:
        print(f"Executed Qty:  {order.get('executedQty')}")
    
    print(f"Time:          {order.get('updateTime')}")
    print("=" * 50 + "\n")


def execute_order(bot, params):
    order_type = params["order_type"]
    
    if order_type == "MARKET":
        return bot.place_market_order(
            symbol=params["symbol"],
            side=params["side"],
            quantity=params["quantity"]
        )
    elif order_type == "LIMIT":
        return bot.place_limit_order(
            symbol=params["symbol"],
            side=params["side"],
            quantity=params["quantity"],
            price=params["price"]
        )
    elif order_type == "STOP_LIMIT":
        return bot.place_stop_limit_order(
            symbol=params["symbol"],
            side=params["side"],
            quantity=params["quantity"],
            price=params["price"],
            stop_price=params["stop_price"]
        )


def main():
    load_dotenv()
    
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        print("Error: BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env file")
        logger.error("Missing API credentials in environment")
        sys.exit(1)
    
    try:
        args = parse_arguments()
        params = validate_inputs(args)
        
        logger.info(f"CLI invoked with params: {params}")
        print(f"\nInitializing trading bot...")
        
        bot = BasicBot(api_key=api_key, api_secret=api_secret, testnet=True)
        
        print(f"Placing {params['order_type']} order: {params['side']} {params['quantity']} {params['symbol']}")
        
        order = execute_order(bot, params)
        print_order_result(order)
        
        logger.info(f"CLI order execution completed successfully")
        
    except ValueError as e:
        print(f"\nValidation Error: {e}")
        logger.error(f"Validation error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        logger.error(f"CLI execution error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
