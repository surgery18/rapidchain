"""
RapidChain Wallet - PyWebView Application
Modern desktop wallet with web-based UI
"""
import webview
import os
import sys

# Add parent directory to path to import wallet_client
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api import WalletAPI
from bridge import WalletBridgeServer


def main():
    """Initialize and run the PyWebView wallet application."""
    # Create the API instance
    api = WalletAPI()
    
    # Start the wallet bridge server for external app connections
    bridge = WalletBridgeServer(port=8545)
    bridge.set_wallet_api(api)
    bridge.start()
    
    # Store bridge reference in API
    api._bridge = bridge
    
    # Get the path to the web directory
    web_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web')
    index_path = os.path.join(web_dir, 'index.html')
    
    # Create the main window
    window = webview.create_window(
        title='RapidChain Wallet',
        url=index_path,
        js_api=api,
        width=1280,
        height=820,
        min_size=(1000, 700),
        background_color='#0f0f1a',
        text_select=True
    )
    
    # Store window reference in API for callbacks
    api._window = window
    
    # Start the webview (blocks until window is closed)
    webview.start(debug=False)
    
    # Cleanup
    bridge.stop()


if __name__ == '__main__':
    main()

