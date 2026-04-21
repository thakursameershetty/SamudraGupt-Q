import json
import base64
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes

# Try importing Post-Quantum Library
try:
    import oqs 
    HAS_PQC = True
except ImportError:
    HAS_PQC = False
    print("[WARNING] 'liboqs' not found. Using Simulation for Dilithium.")

class CryptoLayer:
    def __init__(self):
        # Classical Keys (ECDSA)
        self.ecdsa_sk = ec.generate_private_key(ec.SECP256R1())
        
        # Post-Quantum Keys (Dilithium)
        if HAS_PQC:
            self.pq_signer = oqs.Signature("Dilithium3")
            self.pq_pk = self.pq_signer.generate_keypair()

    def sign_message(self, message_dict):
        msg_bytes = json.dumps(message_dict, sort_keys=True).encode('utf-8')
        
        # 1. ECDSA Signature
        ecdsa_sig = self.ecdsa_sk.sign(msg_bytes, ec.ECDSA(hashes.SHA256()))
        
        # 2. Dilithium Signature
        pq_sig = b"simulated_dilithium_sig"
        if HAS_PQC:
            pq_sig = self.pq_signer.sign(msg_bytes)
            
        return {
            "ecdsa": base64.b64encode(ecdsa_sig).decode('utf-8'),
            "dilithium": base64.b64encode(pq_sig).decode('utf-8')
        }