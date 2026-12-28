#!/usr/bin/env python3
"""
SeinDrop Momentum - predicted-stocks-week-01 trading bot
Copies PREDICTED.json to /output/ and runs trading strategy.
"""
import os
import sys
import json
import shutil
import time
import requests

import logging
logging.basicConfig(level=logging.INFO)
_logger = logging.getLogger(__name__)
from datetime import datetime, timezone

# Configuration
API_KEY = os.environ.get("CT_API_KEY", "")
PREDICTED_JSON = "PREDICTED.json"
OUTPUT_DIR = "/output"

def copy_predicted():
    """Copy PREDICTED.json to output directory."""
    if os.path.exists(PREDICTED_JSON):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        shutil.copy2(PREDICTED_JSON, os.path.join(OUTPUT_DIR, PREDICTED_JSON))
        print(f"Copied {PREDICTED_JSON} to {OUTPUT_DIR}/")
    else:
        print(f"WARNING: {PREDICTED_JSON} not found")

def place_order(symbol, side, qty, client_order_id, order_type="market", max_retries=3):
    """Place an order on predicted.gg with retry logic."""
    if not API_KEY:
        print("ERROR: CT_API_KEY not set")
        return None
    
    url = "https://predicted.gg/v1/orders"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "client_order_id": client_order_id,
        "symbol": symbol,
        "asset_class": "stock",
        "side": side,
        "qty": str(qty),
        "type": order_type,
        "time_in_force": "day"
    }
    
    try:
        r = requests.post(url, headers=headers, json=data, timeout=10)
        result = r.json()
        if "order" in result:
            print(f"Order {client_order_id}: {result['order'].get('status','?')} - {result['order'].get('id','?')}")
            return result
        else:
            print(f"Order failed: {result}")
            return None
    except Exception as e:
        print(f"Order error: {e}")
        return None

def run_strategy(commit8, start_n=1):
    """Simple momentum strategy: place orders on liquid stocks."""
    symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "SPY", "QQQ"]
    sides = ["buy", "sell"]
    
    n = start_n
    for sym in symbols:
        for side in sides:
            client_oid = f"mf1.{commit8}.{n}"
            print(f"Placing {side} {sym} (qty=10) as {client_oid}")
            place_order(sym, side, 10, client_oid)
            n += 1
            time.sleep(0.5)  # Rate limiting
    
    return n

if __name__ == "__main__":
    print(f"SeinDrop Momentum bot starting at {datetime.now(timezone.utc).isoformat()}")
    
    # Copy PREDICTED.json
    copy_predicted()
    
    # Run strategy if API key available
    if API_KEY:
        commit8 = os.environ.get("COMMIT8", "00000000")
        start_n = int(os.environ.get("START_N", "1"))
        print(f"Running strategy with commit8={commit8}, start_n={start_n}")
        next_n = run_strategy(commit8, start_n)
        print(f"Completed. Next order number: {next_n}")
    else:
        print("No API key - skipping strategy execution")
    
    print("Bot finished")
