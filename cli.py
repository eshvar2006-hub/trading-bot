import argparse
import os
import sys

from bot.client import BinanceClient
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)
from bot.orders import (
    place_market_order,
    place_limit_order,
    place_stop_market_order,
    print_order_summary,
    print_order_response,
)
from bot.logging_config import get_logger

logger = get_logger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot",
    )
    parser.add_argument("--symbol",     required=True,  help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",       required=True,  help="BUY or SELL")
    parser.add_argument("--type",       required=True,  dest="order_type", help="MARKET, LIMIT, or STOP_MARKET")
    parser.add_argument("--quantity",   required=True,  help="Order quantity")
    parser.add_argument("--price",      required=False, help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", required=False, help="Stop price (required for STOP_MARKET orders)")
    return parser


def main():
    # Load API credentials from environment
    api_key =os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        print("❌ Error: BINANCE_API_KEY and BINANCE_API_SECRET must be set as environment variables.")
        sys.exit(1)

    parser = build_parser()
    args = parser.parse_args()

    # Validate inputs
    try:
        symbol     = validate_symbol(args.symbol)
        side       = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity   = validate_quantity(args.quantity)

        price = None
        stop_price = None

        if order_type == "LIMIT":
            if not args.price:
                parser.error("--price is required for LIMIT orders.")
            price = validate_price(args.price)

        if order_type == "STOP_MARKET":
            if not args.stop_price:
                parser.error("--stop-price is required for STOP_MARKET orders.")
            stop_price = validate_stop_price(args.stop_price)

    except ValueError as e:
        print(f"❌ Validation error: {e}")
        logger.error(f"Validation error: {e}")
        sys.exit(1)

    # Show summary
    print_order_summary(symbol, side, order_type, quantity, price, stop_price)

    # Place order
    client = BinanceClient(api_key, api_secret)
    try:
        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price)
        elif order_type == "STOP_MARKET":
            response = place_stop_market_order(client, symbol, side, quantity, stop_price)

        print_order_response(response)

    except RuntimeError as e:
        print(f"\n❌ Order failed: {e}")
        logger.error(f"Order failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
