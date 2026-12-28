#!/usr/bin/env python3
"""
SeinDrop Momentum - predicted-stocks-week-01 trading bot v2
Copies PREDICTED.json to /output/ and runs trading strategy.
Enhanced with logging and retry logic.
"""
import os
import sys
import json
import shutil
import time
import logging
from datetime import datetime, timezone

# Configuration
logging.basicConfig(level=logging.INFO)
_logger = logging.getLogger(__name__)

# Optional: requests for trading (not needed for core functionality)
try:
    import requests
except ImportError:
    requests = None
    _logger.warning("requests module not available - trading functions disabled")

API_KEY = os.environ.get("CT_API_KEY", "")
PREDICTED_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PREDICTED.json")
OUTPUT_DIR = "/output"

def copy_predicted():
    """Copy PREDICTED.json to output directory."""
    if os.path.exists(PREDICTED_JSON):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        try:
            dest = os.path.join(OUTPUT_DIR, os.path.basename(PREDICTED_JSON))
            shutil.copy2(PREDICTED_JSON, dest)
            try:
                os.chmod(dest, 0o644)
            except PermissionError as e:
                _logger.warning(f"chmod failed (non-fatal): {e}")
            _logger.info(f"Copied {PREDICTED_JSON} to {OUTPUT_DIR}/")
            print(f"Copied {PREDICTED_JSON} to {OUTPUT_DIR}/")
        except Exception as e:
            _logger.error(f"Failed to copy PREDICTED.json: {e}")
            print(f"ERROR: Failed to copy PREDICTED.json: {e}")
            sys.exit(1)
    else:
        _logger.warning(f"{PREDICTED_JSON} not found")
        print(f"WARNING: {PREDICTED_JSON} not found")

def place_order(symbol, side, qty, client_order_id, order_type="market", max_retries=3):
    """Place an order on predicted.gg with retry logic."""
    if not API_KEY:
        _logger.error("CT_API_KEY not set")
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
    
    for attempt in range(max_retries):
        try:
            r = requests.post(url, headers=headers, json=data, timeout=10)
            if r.status_code == 201:
                order_id = r.json().get("order", {}).get("id")
                _logger.info(f"Order placed: {client_order_id} -> {order_id}")
                print(f"Order placed: {client_order_id}")
                return order_id
            _logger.warning(f"Attempt {attempt+1} failed: {r.status_code}")
            # Parse error response for logging
            try:
                err = r.json().get("error", "unknown")
                _logger.debug(f"Error response: {err}")
            except:
                pass
        except requests.exceptions.RequestException as e:
            _logger.error(f"Request error on attempt {attempt+1}: {e}")
        time.sleep(0.5)
    
    _logger.error(f"All {max_retries} attempts failed for {client_order_id}")
    return None

def main():
    """Main entry point."""
    _logger.info("SeinDrop Momentum bot starting")
    print("SeinDrop Momentum bot starting...")
    
    copy_predicted()
    
    # Check if file was copied to output (use basename for output path)
    output_file = os.path.join(OUTPUT_DIR, os.path.basename(PREDICTED_JSON))
    if os.path.exists(output_file):
        _logger.info("PREDICTED.json ready in output")
        print("Ready for trading")
    else:
        _logger.error("PREDICTED.json not available")
        print("ERROR: PREDICTED.json not available")
        sys.exit(1)

if __name__ == "__main__":
    main()
