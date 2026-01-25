"""
Wallet Bridge Server - HTTP API for external app communication
Runs alongside the wallet to allow dApps to request connections and sign transactions.
"""
import threading
import json
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

# Global state for connection management
_bridge_state = {
    "connected_apps": {},  # origin -> {app_name, connected_at, address}
    "pending_requests": [],  # [{id, type, data, origin, status}]
    "wallet_api": None,  # Reference to WalletAPI instance
    "on_request_callback": None  # Callback to notify wallet UI
}

def get_bridge_state():
    return _bridge_state

class WalletBridgeHandler(BaseHTTPRequestHandler):
    """HTTP handler for wallet bridge requests."""
    
    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def do_OPTIONS(self):
        """Handle CORS preflight."""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests."""
        path = urlparse(self.path).path
        
        if path == '/status':
            # Check if wallet is available
            self._send_json({
                "available": True,
                "wallet": "RapidChain Wallet",
                "version": "1.0.0"
            })
        
        elif path == '/connection':
            # Check connection status for an origin
            origin = self.headers.get('Origin', 'unknown')
            connected = origin in _bridge_state["connected_apps"]
            data = {"connected": connected}
            if connected:
                data["address"] = _bridge_state["connected_apps"][origin].get("address")
            self._send_json(data)
        
        else:
            self._send_json({"error": "Not found"}, 404)
    
    def do_POST(self):
        """Handle POST requests."""
        path = urlparse(self.path).path
        origin = self.headers.get('Origin', 'unknown')
        
        # Read body
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode() if content_length > 0 else '{}'
        try:
            data = json.loads(body)
        except:
            data = {}
        
        if path == '/connect':
            # Request wallet connection
            app_name = data.get('app_name', 'Unknown App')
            request_id = f"conn_{int(time.time() * 1000)}"
            
            # Add to pending requests
            request = {
                "id": request_id,
                "type": "CONNECT",
                "origin": origin,
                "app_name": app_name,
                "status": "pending",
                "created_at": time.time()
            }
            _bridge_state["pending_requests"].append(request)
            
            # Notify wallet UI
            if _bridge_state["on_request_callback"]:
                _bridge_state["on_request_callback"](request)
            
            self._send_json({
                "request_id": request_id,
                "status": "pending",
                "message": "Please approve the connection in your wallet"
            })
        
        elif path == '/sign':
            # Request transaction signing
            if origin not in _bridge_state["connected_apps"]:
                self._send_json({"error": "Not connected. Please connect wallet first."}, 403)
                return
            
            request_id = f"sign_{int(time.time() * 1000)}"
            
            request = {
                "id": request_id,
                "type": "SIGN_TRANSACTION",
                "origin": origin,
                "data": data,
                "status": "pending",
                "created_at": time.time()
            }
            _bridge_state["pending_requests"].append(request)
            
            # Notify wallet UI
            if _bridge_state["on_request_callback"]:
                _bridge_state["on_request_callback"](request)
            
            self._send_json({
                "request_id": request_id,
                "status": "pending",
                "message": "Please confirm the transaction in your wallet"
            })
        
        elif path == '/request_status':
            # Check status of a pending request
            request_id = data.get('request_id')
            for req in _bridge_state["pending_requests"]:
                if req["id"] == request_id:
                    response = {"status": req["status"]}
                    if req["status"] == "approved":
                        response["result"] = req.get("result")
                    elif req["status"] == "rejected":
                        response["error"] = req.get("error", "User rejected the request")
                    self._send_json(response)
                    return
            
            self._send_json({"error": "Request not found"}, 404)
        
        elif path == '/disconnect':
            # Disconnect the app
            if origin in _bridge_state["connected_apps"]:
                del _bridge_state["connected_apps"][origin]
            self._send_json({"disconnected": True})
        
        else:
            self._send_json({"error": "Not found"}, 404)
    
    def log_message(self, format, *args):
        # Suppress HTTP logs
        pass


class WalletBridgeServer:
    """Manages the wallet bridge HTTP server."""
    
    def __init__(self, port=8545):
        self.port = port
        self.server = None
        self.thread = None
    
    def start(self):
        """Start the bridge server in a background thread."""
        def run_server():
            self.server = HTTPServer(('127.0.0.1', self.port), WalletBridgeHandler)
            print(f"Wallet Bridge started on http://127.0.0.1:{self.port}")
            self.server.serve_forever()
        
        self.thread = threading.Thread(target=run_server, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Stop the bridge server."""
        if self.server:
            self.server.shutdown()
            print("Wallet Bridge stopped")
    
    def set_wallet_api(self, api):
        """Set reference to WalletAPI for transaction handling."""
        _bridge_state["wallet_api"] = api
    
    def set_request_callback(self, callback):
        """Set callback for when new requests arrive."""
        _bridge_state["on_request_callback"] = callback
    
    def approve_request(self, request_id, result=None):
        """Approve a pending request."""
        for req in _bridge_state["pending_requests"]:
            if req["id"] == request_id:
                req["status"] = "approved"
                req["result"] = result
                
                # If it's a connect request, add to connected apps
                if req["type"] == "CONNECT":
                    api = _bridge_state["wallet_api"]
                    address = api.client.wallet.address if api and api.client.wallet else "unknown"
                    _bridge_state["connected_apps"][req["origin"]] = {
                        "app_name": req.get("app_name", "Unknown"),
                        "connected_at": time.time(),
                        "address": address
                    }
                    req["result"] = {"address": address}
                
                return True
        return False
    
    def reject_request(self, request_id, error="User rejected"):
        """Reject a pending request."""
        for req in _bridge_state["pending_requests"]:
            if req["id"] == request_id:
                req["status"] = "rejected"
                req["error"] = error
                return True
        return False
    
    def get_pending_requests(self):
        """Get all pending requests."""
        return [r for r in _bridge_state["pending_requests"] if r["status"] == "pending"]
    
    def cleanup_old_requests(self, max_age_seconds=300):
        """Remove old requests."""
        cutoff = time.time() - max_age_seconds
        _bridge_state["pending_requests"] = [
            r for r in _bridge_state["pending_requests"] 
            if r["created_at"] > cutoff
        ]
