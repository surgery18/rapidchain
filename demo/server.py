"""
Web3 Demo - Simple Flask backend demonstrating App/User/Wallet principals
"""
import sys
import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# Add parent directory for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chain.wallet import Wallet
from chain.transaction import Transaction
from wallet_client import WalletClient

app = Flask(__name__, static_folder='.')
CORS(app)

# Configuration - UPDATE THESE after deploying the contract
CONTRACT_ADDRESS = "0x96cb6360f70cab50e12efcd539a19ebfd6560202"
APP_ID = "demo-app"
APP_MNEMONIC = "endless cream use permit drama edit nurse gorilla usage choose enable employ"

# Initialize
client = WalletClient()
app_wallet = None

def init_app():
    global app_wallet
    if APP_MNEMONIC != "YOUR_APP_MNEMONIC_HERE":
        app_wallet = Wallet(APP_MNEMONIC)
        # Also load into client so call_contract works
        client.wallet = app_wallet
        print(f"App wallet loaded: {app_wallet.address}")

# Serve the demo page
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# Get contract info
@app.route('/api/info')
def get_info():
    return jsonify({
        "contract": CONTRACT_ADDRESS,
        "app_id": APP_ID,
        "configured": CONTRACT_ADDRESS != "YOUR_CONTRACT_ADDRESS_HERE"
    })

# Get balance for an address
@app.route('/api/balance/<address>')
def get_balance(address):
    try:
        balance = client.call_contract(CONTRACT_ADDRESS, "balanceOf", [address])
        return jsonify({"balance": balance or 0})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# APP action: Mint tokens (only app can do this)
@app.route('/api/app/mint', methods=['POST'])
def app_mint():
    if not app_wallet:
        return jsonify({"error": "App not configured"}), 500
    
    data = request.json
    target = data.get("target")
    amount = data.get("amount", 100)
    
    try:
        tx = Transaction("APP", app_wallet.address, APP_ID, "CALL", {
            "contract": CONTRACT_ADDRESS,
            "method": "appMint",
            "args": [target, amount]
        })
        tx.sign_app(app_wallet)
        result = client.submit_transaction(tx)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# USER action: Claim tokens (virtual user managed by app)
@app.route('/api/user/claim', methods=['POST'])
def user_claim():
    if not app_wallet:
        return jsonify({"error": "App not configured"}), 500
    
    data = request.json
    user_id = data.get("user_id", "user:guest")
    
    try:
        tx = Transaction("USER", user_id, APP_ID, "CALL", {
            "contract": CONTRACT_ADDRESS,
            "method": "userClaim",
            "args": []
        })
        tx.sign_app(app_wallet)  # App signs for the user!
        result = client.submit_transaction(tx)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Get user balance
@app.route('/api/user/balance')
def get_user_balance():
    user_id = request.args.get("user_id", "user:guest")
    try:
        # Calculate USER principal address: sha256(app_id|user_id)[:20]
        # This MUST match logic in blockchain.py get_principal_hash("USER", ...)
        import hashlib
        principal_hash = hashlib.sha256(f"{APP_ID}|{user_id}".encode()).hexdigest()[:40]
        user_address = "0x" + principal_hash
        
        # Check balance of the derived address
        balance = client.call_contract(CONTRACT_ADDRESS, "balanceOf", [user_address])
        return jsonify({
            "user_id": user_id, 
            "address": user_address,
            "balance": balance or 0
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# WALLET action: Transfer (requires external wallet signing - simulated here)
@app.route('/api/wallet/transfer', methods=['POST'])
def wallet_transfer():
    data = request.json
    # In a real app, this would return unsigned tx for wallet to sign
    # For demo, we show what the transaction would look like
    return jsonify({
        "message": "Wallet transfers require signing in the RapidChain Wallet app",
        "tx_preview": {
            "type": "CALL",
            "contract": CONTRACT_ADDRESS,
            "method": "walletTransfer",
            "args": [data.get("to"), data.get("amount")]
        }
    })

# Get action counts
@app.route('/api/stats')
def get_stats():
    try:
        app_count = client.call_contract(CONTRACT_ADDRESS, "getAppActionCount", [])
        user_count = client.call_contract(CONTRACT_ADDRESS, "getUserActionCount", [])
        wallet_count = client.call_contract(CONTRACT_ADDRESS, "getWalletActionCount", [])
        return jsonify({
            "appActions": app_count or 0,
            "userActions": user_count or 0,
            "walletActions": wallet_count or 0
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_app()
    print("\n=== Web3 Demo Server ===")
    print(f"Contract: {CONTRACT_ADDRESS}")
    print(f"App ID: {APP_ID}")
    print("\nOpen http://localhost:5000 in your browser\n")
    app.run(debug=True, port=5000)
