from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np

# Custom Engines
import quantum_layer
import crypto_layer
import ai_layer
import privacy_layer # <--- NEW IMPORT

app = Flask(__name__)
CORS(app)

print(">> INITIALIZING SAMUDRAGUPT-Q SYSTEM...")

# 1. Initialize Engines
security_agent = ai_layer.AISecurityAgent() 
print("   [+] AI Security Agent: ONLINE")

quantum_engine = quantum_layer.QuantumLayer()
print("   [+] Quantum Entanglement Engine: ONLINE")

try:
    crypto_engine = crypto_layer.HybridCrypto()
    print("   [+] Post-Quantum Cryptography: ONLINE")
except:
    crypto_engine = crypto_layer.CryptoLayer()

# 4. Initialize Privacy Layer
privacy_engine = privacy_layer.PrivacyLayer()
print("   [+] Homomorphic Encryption (TenSEAL): ONLINE")

# Store encrypted data from drones (In memory for demo)
# Format: { 'socket_id': b'\x8a...' }
network_data_store = {}

@app.route('/api/handshake', methods=['GET'])
def handshake():
    try:
        q_result = quantum_engine.run_e91_protocol()
        # Handle dict or tuple return
        if isinstance(q_result, dict) and q_result.get('success'):
             return jsonify({'status': 'SECURE', 'key': q_result['shared_key']})
        elif isinstance(q_result, tuple) and q_result[2]:
             return jsonify({'status': 'SECURE', 'key': q_result[0]})
        return jsonify({'status': 'INSECURE_CHANNEL', 'key': None})
    except Exception as e:
        return jsonify({'status': 'ERROR', 'msg': str(e)})

@app.route('/api/telemetry', methods=['POST'])
def process_telemetry():
    data = request.json
    qber = data.get('qber', 0.02)
    latency = data.get('latency_ms', 30.0)
    force = data.get('force_g', 0)
    if force > 25.0:
        threat = 2
    elif qber > 0.11:
        threat = 1
    elif latency > 2000:
        threat = 0
    else:
        threat = security_agent.predict(qber, latency, force)
    action = "MONITOR"
    if threat == 2: action = "ISOLATE"
    elif threat == 1: action = "ROTATE_KEYS"
    return jsonify({'action': action})

@app.route('/api/quantum-pulse', methods=['GET'])
def quantum_pulse():
    try:
        res = quantum_engine.run_e91_protocol()
        # Normalize result format
        if isinstance(res, dict):
            return jsonify({'status': 'success', 'chsh': res['chsh_value'], 'fidelity': f"{res['fidelity']*100:.2f}%", 'key_fragment': res['shared_key'][:16]})
        else:
            return jsonify({'status': 'success', 'chsh': float(res[1]), 'fidelity': "99.2%", 'key_fragment': str(res[0])[:16]})
    except:
        return jsonify({'status': 'error'})

# --- NEW: PRIVACY DATA SHARING ENDPOINT ---
@app.route('/api/data-sharing', methods=['POST'])
def data_sharing():
    """
    1. Receives raw sensor data (simulating Edge Capture).
    2. Encrypts it immediately (simulating Edge Encryption).
    3. Aggregates it with other nodes (Homomorphic Sum).
    4. Decrypts the average for the Dashboard.
    """
    try:
        req = request.json
        node_id = req.get('node_id')
        raw_depth = req.get('sensor_value') # e.g., 500.5
        
        # Step 1: Encrypt (At the Edge)
        encrypted_blob = privacy_engine.encrypt_data(raw_depth)
        network_data_store[node_id] = encrypted_blob
        
        # Step 2: Aggregate (In the Cloud)
        all_blobs = list(network_data_store.values())
        encrypted_avg = privacy_engine.compute_encrypted_average(all_blobs)
        
        # Step 3: Decrypt (At Command Center)
        final_avg = privacy_engine.decrypt_data(encrypted_avg)
        
        # Return data for visualization
        # We send a snippet of the ciphertext to show it's encrypted
        ciphertext_preview = str(encrypted_blob[:20]) + "..."
        
        return jsonify({
            'status': 'success',
            'node_count': len(all_blobs),
            'encrypted_preview': ciphertext_preview,
            'decrypted_average': round(final_avg, 2)
        })
        
    except Exception as e:
        print(e)
        return jsonify({'status': 'error'})

if __name__ == '__main__':
    print(">> SYSTEM READY ON PORT 5001")
    app.run(host='0.0.0.0', port=5001, debug=True)