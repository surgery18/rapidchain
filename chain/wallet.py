import hashlib
import binascii
from ecdsa import SigningKey, SECP256k1, VerifyingKey
from mnemonic import Mnemonic

class Wallet:
    def __init__(self, mnemonic_phrase=None):
        self.mnemo = Mnemonic("english")
        if mnemonic_phrase:
            self.mnemonic = mnemonic_phrase
        else:
            self.mnemonic = self.mnemo.generate(strength=128)
        
        self.seed = self.mnemo.to_seed(self.mnemonic)
        # Derive private key from seed (simplified derivation for demo)
        # In real world, use BIP32/BIP44. Here we just use the first 32 bytes of seed.
        self.private_key = SigningKey.from_string(self.seed[:32], curve=SECP256k1)
        self.public_key = self.private_key.get_verifying_key()
        self.address = self.get_address()

    @property
    def public_key_hex(self):
        return binascii.hexlify(self.public_key.to_string()).decode()

    def get_address(self):
        # Ethereum-style address: last 20 bytes of Keccak-256 (SHA3-256) of public key
        # Note: Ethereum uses Keccak-256, Python's hashlib.sha3_256 is NIST SHA3-256.
        # They are slightly different, but for this "basic blockchain", SHA3-256 is sufficient.
        public_key_bytes = self.public_key.to_string()
        sha3_hash = hashlib.sha3_256(public_key_bytes).digest()
        address_bytes = sha3_hash[-20:]
        return "0x" + binascii.hexlify(address_bytes).decode()

    def sign(self, message):
        """Sign a message (string)"""
        message_bytes = message.encode()
        signature = self.private_key.sign(message_bytes)
        return binascii.hexlify(signature).decode()

    @staticmethod
    def verify(message, signature, public_key_hex):
        """Verify a signature"""
        try:
            public_key_bytes = binascii.unhexlify(public_key_hex)
            public_key = VerifyingKey.from_string(public_key_bytes, curve=SECP256k1)
            signature_bytes = binascii.unhexlify(signature)
            return public_key.verify(signature_bytes, message.encode())
        except Exception as e:
            print(f"Verification failed: {e}")
            return False

    def __repr__(self):
        return f"Wallet(address={self.address[:10]}...)"
