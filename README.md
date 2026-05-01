# Binance Futures Testnet Trading Bot

A clean Python CLI application that places **Market**, **Limit**, and **Stop-Market** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API client (signing, requests)
│   ├── orders.py          # Order placement logic + output formatting
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Structured file + console logging
├── cli.py                 # CLI entry point (argparse)
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in (GitHub login supported)
3. Generate your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Environment Variables

**Linux / macOS:**
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_secret_key_here"
```

**Windows (Command Prompt):**
```cmd
set BINANCE_API_KEY=your_api_key_here
set BINANCE_API_SECRET=your_secret_key_here
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_secret_key_here"
```

---

## How to Run

### Market Order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit Order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
```

### Stop-Market Order (Bonus)
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 55000
```

---

## Example Output

```
==================================================
  ORDER REQUEST SUMMARY
==================================================
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
==================================================

==================================================
  ORDER RESPONSE
==================================================
  Order ID     : 3951920431
  Symbol       : BTCUSDT
  Status       : FILLED
  Side         : BUY
  Type         : MARKET
  Orig Qty     : 0.01
  Executed Qty : 0.01
  Avg Price    : 43250.10
==================================================
  ✅ Order placed successfully!
==================================================
```

---

## Logging

All API requests, responses, and errors are saved to **`trading_bot.log`** in the project root.

Log format:
```
2024-01-15 10:30:45 | INFO     | bot.client | POST https://testnet.binancefuture.com/fapi/v1/order | params: {...}
2024-01-15 10:30:46 | INFO     | bot.client | Response: {'orderId': 123, 'status': 'FILLED', ...}
```

---

## Assumptions

- Only **USDT-M** futures are supported (linear contracts).
- Credentials are passed via environment variables (not hardcoded).
- `LIMIT` orders use `timeInForce=GTC` (Good Till Cancelled) by default.
- Quantity precision must match Binance's symbol requirements (e.g., 0.001 BTC minimum for BTCUSDT).
- The bot does not manage positions or account state — it only places single orders.
