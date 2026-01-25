import time
import json
import hashlib
import binascii

class Transaction:
    def __init__(self, principal_type, principal_id, app_id, type, payload, auth=None, timestamp=None, gas_limit=None):
        self.principal_type = principal_type  # "APP", "USER", "WALLET"
        self.principal_id = principal_id      # User ID, App ID, or Wallet Address
        self.app_id = app_id                  # Required for USER/APP, optional for WALLET
        self.type = type                      # "TRANSFER", "CALL", "DATA", "DEPLOY"
        self.payload = payload
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.gas_limit = gas_limit # Optional gas limit
        self.auth = auth or {}                # {"app_signature": ..., "wallet_signature": ...}

    def calculate_hash(self):
        """Calculate hash of transaction data (excluding signatures)"""
        # Use formatted timestamp to avoid float precision issues during JSON serialization/deserialization
        ts_str = f"{self.timestamp:.6f}"
        
        tx_string = json.dumps({
            "principal_type": self.principal_type,
            "principal_id": self.principal_id,
            "app_id": self.app_id,
            "type": self.type,
            "payload": self.payload,
            "timestamp": ts_str, # Use string for hash stability
            "gas_limit": self.gas_limit
        }, sort_keys=True)
        return hashlib.sha256(tx_string.encode()).hexdigest()

    def sign_app(self, app_wallet):
        """Sign transaction with App Key"""
        tx_hash = self.calculate_hash()
        self.auth["app_signature"] = app_wallet.sign(tx_hash)

    def sign_wallet(self, wallet):
        """Sign transaction with Wallet Key"""
        tx_hash = self.calculate_hash()
        self.auth["wallet_signature"] = wallet.sign(tx_hash)
        self.auth["public_key"] = wallet.public_key_hex

    def to_dict(self):
        return {
            "principal_type": self.principal_type,
            "principal_id": self.principal_id,
            "app_id": self.app_id,
            "type": self.type,
            "payload": self.payload,
            "timestamp": self.timestamp,
            "gas_limit": self.gas_limit,
            "auth": self.auth,
            "hash": self.calculate_hash()
        }

    def __repr__(self):
        return f"Transaction(type={self.type}, principal={self.principal_type}:{self.principal_id})"
