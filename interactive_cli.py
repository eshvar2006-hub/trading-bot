"""
Interactive CLI for Binance Futures Testnet Trading Bot.
Provides a menu-driven interface with prompts and validation messages.
"""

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

# ── ANSI colors ────────────────────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

def c(color, text): return f"{color}{text}{RESET}"


# ── UI helpers ─────────────────────────────────────────────────────────────────
def banner():
    print(c(CYAN, BOLD + """
╔══════════════════════════════════════════════════════╗
║        PRIMETRADE BOT — Binance Futures Testnet      ║
║              Interactive Trading Terminal            ║
╚══════════════════════════════════════════════════════╝
""" + RESET))


def divider():
    print(c(DIM, "─" * 54))


def prompt(label, hint=""):
    hint_str = c(DIM, f"  ({hint})") if hint else ""
    return input(f"  {c(CYAN, '▶')} {c(BOLD, label)}{hint_str}: ").strip()


def success(msg): print(f"\n  {c(GREEN, '✅ ' + msg)}\n")
def error(msg):   print(f"\n  {c(RED,   '❌ ' + msg)}\n")
def warn(msg):    print(f"\n  {c(YELLOW,'⚠️  ' + msg)}\n")
def info(msg):    print(f"  {c(CYAN,   'ℹ  ' + msg)}")


# ── Menu ───────────────────────────────────────────────────────────────────────
def show_main_menu():
    print(c(BOLD, "\n  SELECT ORDER TYPE:\n"))
    print(f"  {c(GREEN,  '[1]')} MARKET      — Execute immediately at market price")
    print(f"  {c(YELLOW, '[2]')} LIMIT       — Execute at your specified price")
    print(f"  {c(CYAN,   '[3]')} STOP-MARKET — Trigger market order at stop price")
    print(f"  {c(DIM,    '[4]')} Exit\n")
    divider()


def get_order_type_from_menu():
    while True:
        choice = prompt("Choice", "1/2/3/4")
        if choice == "1": return "MARKET"
        if choice == "2": return "LIMIT"
        if choice == "3": return "STOP_MARKET"
        if choice == "4":
            print(c(DIM, "\n  Goodbye.\n"))
            sys.exit(0)
        error("Invalid choice. Enter 1, 2, 3, or 4.")


def get_side():
    print(c(BOLD, "\n  SELECT SIDE:\n"))
    print(f"  {c(GREEN, '[1]')} BUY  / Long")
    print(f"  {c(RED,   '[2]')} SELL / Short\n")
    while True:
        choice = prompt("Choice", "1/2")
        if choice == "1": return "BUY"
        if choice == "2": return "SELL"
        error("Invalid choice. Enter 1 or 2.")


def get_validated(label, validator, hint=""):
    while True:
        raw = prompt(label, hint)
        if not raw:
            error("This field cannot be empty.")
            continue
        try:
            return validator(raw)
        except ValueError as e:
            error(str(e))


# ── Main flow ──────────────────────────────────────────────────────────────────
def run():
    banner()

    # Load credentials
    api_key    =os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret =os.environ.get("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        error("BINANCE_API_KEY and BINANCE_API_SECRET must be set as environment variables.")
        info("Set them with:")
        print(c(DIM, "    set BINANCE_API_KEY=your_key"))
        print(c(DIM, "    set BINANCE_API_SECRET=your_secret\n"))
        sys.exit(1)

    info(f"Connected to Binance Futures Testnet")
    info(f"API Key: {c(DIM, api_key[:8] + '••••••••')}\n")

    while True:
        show_main_menu()
        order_type = get_order_type_from_menu()
        side       = get_side()

        print()
        symbol   = get_validated("Symbol",   validate_symbol,   "e.g. BTCUSDT")
        quantity = get_validated("Quantity", validate_quantity, "e.g. 0.001")

        price      = None
        stop_price = None

        if order_type == "LIMIT":
            price = get_validated("Limit Price", validate_price, "e.g. 78000")

        if order_type == "STOP_MARKET":
            stop_price = get_validated("Stop Price", validate_stop_price, "e.g. 75000")

        # Confirm
        print()
        divider()
        print(c(BOLD, "  CONFIRM ORDER:\n"))
        print(f"  Type     : {c(YELLOW, order_type)}")
        print(f"  Side     : {c(GREEN if side == 'BUY' else RED, side)}")
        print(f"  Symbol   : {symbol}")
        print(f"  Quantity : {quantity}")
        if price:      print(f"  Price    : {price}")
        if stop_price: print(f"  Stop     : {stop_price}")
        divider()

        confirm = prompt("Place this order?", "y/n").lower()
        if confirm != "y":
            warn("Order cancelled.")
            continue

        # Place order
        print_order_summary(symbol, side, order_type, quantity, price, stop_price)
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
            error(f"Order failed: {e}")
            logger.error(f"Order failed: {e}")

        # Another order?
        divider()
        again = prompt("Place another order?", "y/n").lower()
        if again != "y":
            print(c(GREEN, "\n  Thanks for using PrimeTrade Bot. Goodbye!\n"))
            break


if __name__ == "__main__":
    run()
