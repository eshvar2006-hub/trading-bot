from bot.client import BinanceClient
from bot.logging_config import get_logger

logger = get_logger(__name__)


def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: float) -> dict:
    logger.info(f"Placing MARKET order: {side} {quantity} {symbol}")
    return client.place_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
    )


def place_limit_order(client: BinanceClient, symbol: str, side: str, quantity: float, price: float) -> dict:
    logger.info(f"Placing LIMIT order: {side} {quantity} {symbol} @ {price}")
    return client.place_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce="GTC",
    )


def place_stop_market_order(client: BinanceClient, symbol: str, side: str, quantity: float, stop_price: float) -> dict:
    logger.info(f"Placing STOP_MARKET order: {side} {quantity} {symbol} stopPrice={stop_price}")
    return client.place_order(
        symbol=symbol,
        side=side,
        type="STOP_MARKET",
        quantity=quantity,
        stopPrice=stop_price,
    )


def print_order_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    print("\n" + "=" * 50)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 50)
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print("=" * 50)


def print_order_response(response: dict):
    print("\n" + "=" * 50)
    print("  ORDER RESPONSE")
    print("=" * 50)
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Symbol       : {response.get('symbol', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Side         : {response.get('side', 'N/A')}")
    print(f"  Type         : {response.get('type', 'N/A')}")
    print(f"  Orig Qty     : {response.get('origQty', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    avg_price = response.get('avgPrice', '0')
    print(f"  Avg Price    : {avg_price if avg_price != '0' else 'N/A (market pending)'}")
    print("=" * 50)
    print("  ✅ Order placed successfully!")
    print("=" * 50 + "\n")
