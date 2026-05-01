"""
Lightweight Flask Web UI for Binance Futures Testnet Trading Bot.
Run with: python app.py
Then open: http://localhost:5000
"""

import os
from flask import Flask, request, jsonify, render_template_string
from bot.client import BinanceClient
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price, validate_stop_price,
)
from bot.orders import (
    place_market_order, place_limit_order, place_stop_market_order,
)
from bot.logging_config import get_logger

logger = get_logger(__name__)
app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PrimeTrade Bot</title>
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Syne:wght@600;800&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #080c10; --surface: #0d1117; --panel: #111820;
    --border: #1e2d3d; --accent: #00ff88; --accent2: #00c4ff;
    --red: #ff4560; --yellow: #ffd166; --text: #e0e8f0; --muted: #4a6070;
  }
  * { margin:0; padding:0; box-sizing:border-box; }
  body {
    background: var(--bg); color: var(--text);
    font-family: 'Share Tech Mono', monospace; min-height: 100vh;
    background-image: linear-gradient(rgba(0,255,136,.03) 1px, transparent 1px),
                      linear-gradient(90deg, rgba(0,255,136,.03) 1px, transparent 1px);
    background-size: 40px 40px;
  }
  .wrap { max-width: 780px; margin: 0 auto; padding: 40px 20px; }
  header { text-align: center; margin-bottom: 40px; }
  header h1 { font-family: 'Syne', sans-serif; font-size: 2rem; font-weight: 800;
    background: linear-gradient(90deg, var(--accent), var(--accent2));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
  header p { color: var(--muted); margin-top: 6px; font-size: .85rem; }

  .card { background: var(--panel); border: 1px solid var(--border);
    border-radius: 12px; padding: 28px; margin-bottom: 24px; }
  .card h2 { font-family: 'Syne', sans-serif; font-size: 1rem; color: var(--accent2);
    margin-bottom: 20px; letter-spacing: .1em; text-transform: uppercase; }

  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .full { grid-column: 1/-1; }

  label { display: block; font-size: .75rem; color: var(--muted);
    margin-bottom: 6px; letter-spacing: .08em; text-transform: uppercase; }
  input, select {
    width: 100%; background: var(--surface); border: 1px solid var(--border);
    color: var(--text); font-family: 'Share Tech Mono', monospace;
    font-size: .9rem; padding: 10px 14px; border-radius: 6px; outline: none;
    transition: border-color .2s;
  }
  input:focus, select:focus { border-color: var(--accent2); }
  select option { background: var(--surface); }

  .side-btns { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .side-btn {
    padding: 10px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--surface); color: var(--muted); cursor: pointer;
    font-family: 'Share Tech Mono', monospace; font-size: .9rem;
    transition: all .2s; text-align: center;
  }
  .side-btn.buy.active  { background: rgba(0,255,136,.15); border-color: var(--accent); color: var(--accent); }
  .side-btn.sell.active { background: rgba(255,69,96,.15);  border-color: var(--red);    color: var(--red); }
  .side-btn:hover { border-color: var(--muted); }

  .price-fields { display: none; }
  .price-fields.show { display: block; }

  button[type=submit] {
    width: 100%; padding: 14px; border-radius: 8px; border: none;
    font-family: 'Syne', sans-serif; font-size: 1rem; font-weight: 700;
    cursor: pointer; margin-top: 8px; letter-spacing: .05em;
    transition: opacity .2s, transform .1s;
  }
  button[type=submit]:hover { opacity: .88; transform: translateY(-1px); }
  button[type=submit].buy-btn  { background: var(--accent); color: #080c10; }
  button[type=submit].sell-btn { background: var(--red);    color: #fff; }

  #result { display: none; }
  .result-box { border-radius: 8px; padding: 20px; font-size: .85rem; line-height: 1.8; }
  .result-box.success { background: rgba(0,255,136,.08); border: 1px solid var(--accent); }
  .result-box.error   { background: rgba(255,69,96,.08);  border: 1px solid var(--red); }
  .result-box .tag { color: var(--muted); }
  .result-box .val { color: var(--accent); }
  .result-box.error .val { color: var(--red); }
  .status-badge { display: inline-block; padding: 2px 10px; border-radius: 20px;
    font-size: .75rem; background: rgba(0,255,136,.2); color: var(--accent); margin-left: 8px; }

  .log-box { background: var(--surface); border: 1px solid var(--border);
    border-radius: 8px; padding: 16px; font-size: .78rem; color: var(--muted);
    max-height: 200px; overflow-y: auto; line-height: 1.7; }
  .log-box .log-success { color: var(--accent); }
  .log-box .log-error   { color: var(--red); }
  .log-box .log-info    { color: var(--accent2); }

  .spinner { display: none; text-align: center; padding: 10px; color: var(--accent2); }
  @keyframes spin { to { transform: rotate(360deg); } }
  .spinner::before { content: '⟳'; display: inline-block; animation: spin 1s linear infinite; font-size: 1.5rem; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>⚡ PrimeTrade Bot</h1>
    <p>Binance Futures Testnet — USDT-M Perpetuals</p>
  </header>

  <div class="card">
    <h2>Place Order</h2>
    <form id="orderForm">
      <div class="grid">
        <!-- Symbol -->
        <div class="full">
          <label>Symbol</label>
          <input type="text" id="symbol" placeholder="BTCUSDT" value="BTCUSDT" required>
        </div>

        <!-- Side -->
        <div class="full">
          <label>Side</label>
          <div class="side-btns">
            <div class="side-btn buy active" onclick="setSide('BUY')">▲ BUY / LONG</div>
            <div class="side-btn sell" onclick="setSide('SELL')">▼ SELL / SHORT</div>
          </div>
          <input type="hidden" id="side" value="BUY">
        </div>

        <!-- Order Type -->
        <div class="full">
          <label>Order Type</label>
          <select id="orderType" onchange="updateFields()">
            <option value="MARKET">MARKET</option>
            <option value="LIMIT">LIMIT</option>
            <option value="STOP_MARKET">STOP MARKET</option>
          </select>
        </div>

        <!-- Quantity -->
        <div class="full">
          <label>Quantity</label>
          <input type="number" id="quantity" placeholder="0.001" step="0.001" min="0.001" required>
        </div>

        <!-- Limit Price -->
        <div class="full price-fields" id="limitField">
          <label>Limit Price (USDT)</label>
          <input type="number" id="price" placeholder="78000" step="0.1">
        </div>

        <!-- Stop Price -->
        <div class="full price-fields" id="stopField">
          <label>Stop Price (USDT)</label>
          <input type="number" id="stopPrice" placeholder="75000" step="0.1">
        </div>

        <!-- API Keys -->
        <div>
          <label>API Key</label>
          <input type="password" id="apiKey" placeholder="Your testnet API key" required>
        </div>
        <div>
          <label>API Secret</label>
          <input type="password" id="apiSecret" placeholder="Your testnet API secret" required>
        </div>

        <div class="full">
          <button type="submit" id="submitBtn" class="buy-btn">PLACE BUY ORDER</button>
        </div>
      </div>
    </form>
  </div>

  <!-- Result -->
  <div class="card" id="result">
    <h2>Order Response</h2>
    <div class="spinner" id="spinner"></div>
    <div id="resultBox"></div>
  </div>

  <!-- Log -->
  <div class="card">
    <h2>Session Log</h2>
    <div class="log-box" id="logBox">
      <span class="log-info">— Waiting for orders —</span>
    </div>
  </div>
</div>

<script>
  let currentSide = 'BUY';

  function setSide(side) {
    currentSide = side;
    document.getElementById('side').value = side;
    document.querySelectorAll('.side-btn').forEach(b => b.classList.remove('active'));
    document.querySelector('.side-btn.' + side.toLowerCase()).classList.add('active');
    const btn = document.getElementById('submitBtn');
    btn.className = side === 'BUY' ? 'buy-btn' : 'sell-btn';
    btn.textContent = `PLACE ${side} ORDER`;
  }

  function updateFields() {
    const type = document.getElementById('orderType').value;
    document.getElementById('limitField').classList.toggle('show', type === 'LIMIT');
    document.getElementById('stopField').classList.toggle('show', type === 'STOP_MARKET');
  }

  function addLog(msg, type='info') {
    const log = document.getElementById('logBox');
    const line = document.createElement('div');
    line.className = 'log-' + type;
    line.textContent = new Date().toLocaleTimeString() + ' | ' + msg;
    log.appendChild(line);
    log.scrollTop = log.scrollHeight;
  }

  document.getElementById('orderForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const resultDiv = document.getElementById('result');
    const resultBox = document.getElementById('resultBox');
    const spinner   = document.getElementById('spinner');

    resultDiv.style.display = 'block';
    spinner.style.display = 'block';
    resultBox.innerHTML = '';

    const payload = {
      symbol:     document.getElementById('symbol').value.trim().toUpperCase(),
      side:       currentSide,
      order_type: document.getElementById('orderType').value,
      quantity:   document.getElementById('quantity').value,
      price:      document.getElementById('price').value,
      stop_price: document.getElementById('stopPrice').value,
      api_key:    document.getElementById('apiKey').value.trim(),
      api_secret: document.getElementById('apiSecret').value.trim(),
    };

    addLog(`Placing ${payload.order_type} ${payload.side} ${payload.quantity} ${payload.symbol}...`);

    try {
      const res  = await fetch('/place_order', { method:'POST',
        headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
      const data = await res.json();
      spinner.style.display = 'none';

      if (data.success) {
        const r = data.response;
        resultBox.innerHTML = `
          <div class="result-box success">
            <div><span class="tag">Order ID    </span> <span class="val">${r.orderId}</span> <span class="status-badge">${r.status}</span></div>
            <div><span class="tag">Symbol      </span> <span class="val">${r.symbol}</span></div>
            <div><span class="tag">Side        </span> <span class="val">${r.side}</span></div>
            <div><span class="tag">Type        </span> <span class="val">${r.type}</span></div>
            <div><span class="tag">Orig Qty    </span> <span class="val">${r.origQty}</span></div>
            <div><span class="tag">Executed Qty</span> <span class="val">${r.executedQty}</span></div>
            <div><span class="tag">Avg Price   </span> <span class="val">${r.avgPrice && r.avgPrice !== '0' ? r.avgPrice : 'Pending'}</span></div>
          </div>`;
        addLog(`✅ Order placed! ID: ${r.orderId} | Status: ${r.status}`, 'success');
      } else {
        resultBox.innerHTML = `<div class="result-box error"><span class="val">❌ ${data.error}</span></div>`;
        addLog(`❌ ${data.error}`, 'error');
      }
    } catch (err) {
      spinner.style.display = 'none';
      resultBox.innerHTML = `<div class="result-box error"><span class="val">❌ Network error: ${err.message}</span></div>`;
      addLog(`❌ Network error: ${err.message}`, 'error');
    }
  });
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/place_order", methods=["POST"])
def place_order():
    data = request.get_json()
    try:
        symbol     = validate_symbol(data.get("symbol", ""))
        side       = validate_side(data.get("side", ""))
        order_type = validate_order_type(data.get("order_type", ""))
        quantity   = validate_quantity(data.get("quantity", ""))
        api_key    = data.get("api_key", "").strip()
        api_secret = data.get("api_secret", "").strip()

        if not api_key or not api_secret:
            return jsonify({"success": False, "error": "API key and secret are required."})

        price = stop_price = None
        if order_type == "LIMIT":
            price = validate_price(data.get("price", ""))
        if order_type == "STOP_MARKET":
            stop_price = validate_stop_price(data.get("stop_price", ""))

        client = BinanceClient(api_key, api_secret)

        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            response = place_limit_order(client, symbol, side, quantity, price)
        elif order_type == "STOP_MARKET":
            response = place_stop_market_order(client, symbol, side, quantity, stop_price)

        return jsonify({"success": True, "response": response})

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)})
    except RuntimeError as e:
        return jsonify({"success": False, "error": str(e)})
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return jsonify({"success": False, "error": "Unexpected server error."})


if __name__ == "__main__":
    print("\n🚀 PrimeTrade Bot UI starting...")
    print("   Open your browser at: http://localhost:5000\n")
    app.run(debug=False, port=5000)
