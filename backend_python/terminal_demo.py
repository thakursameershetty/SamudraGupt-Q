import time
import random
from quantum_layer import QuantumLayer
from privacy_layer import PrivacyLayer
from ai_layer import AISecurityAgent
from crypto_layer import CryptoLayer

def print_header(text):
    print(f"\n{'='*50}\n[+] {text}\n{'='*50}")

def run_lite_simulation():
    print_header("INITIALIZING SAMUDRAGUPT-Q TERMINAL DEMO")
    
    # 1. Initialize Layers
    print("[SYSTEM] Booting AI Security Agent...")
    ai_agent = AISecurityAgent()
    
    print("[SYSTEM] Booting Quantum Layer...")
    quantum = QuantumLayer()
    
    print("[SYSTEM] Booting Privacy Layer (TenSEAL)...")
    privacy = PrivacyLayer()
    
    print("[SYSTEM] Booting Crypto Layer...")
    crypto = CryptoLayer()
    
    time.sleep(1)

    # 2. Secure Drone Connection Phase
    print_header("PHASE 1: SECURE DRONE DEPLOYMENT")
    print("-> Connecting Drone: NEON-WOLF-01")
    
    key, chsh, is_secure = quantum.run_e91_protocol()
    print(f"-> E91 Quantum Entanglement Established.")
    print(f"-> CHSH Bell Value: {chsh:.4f} (Secure: {is_secure})")
    print(f"-> Quantum Key Fragment: {key[:32]}...")

    sig = crypto.sign_message({"status": "deployed", "id": "NEON-WOLF-01"})
    print(f"-> Hybrid Signature Generated.")
    print(f"   ECDSA: {sig['ecdsa'][:20]}...")
    print(f"   Dilithium: {sig['dilithium'][:20]}...")
    
    time.sleep(2)

    # 3. Privacy-Preserving Computation
    print_header("PHASE 2: HOMOMORPHIC SENSOR AGGREGATION")
    simulated_depths = [450.5, 452.1, 449.8] # 3 drones reading depth
    print(f"-> Raw Drone Depths: {simulated_depths}")
    
    print("-> Encrypting data at the edge...")
    encrypted_blobs = [privacy.encrypt_data(d) for d in simulated_depths]
    print(f"-> Transmitting Ciphertext (First blob size: {len(encrypted_blobs[0])} bytes)")
    
    print("-> Untrusted Server performing Blind Aggregation...")
    encrypted_average = privacy.compute_encrypted_average(encrypted_blobs)
    
    print("-> Command Center Decrypting Result...")
    final_avg = privacy.decrypt_data(encrypted_average)
    print(f"-> FLEET AVERAGE DEPTH: {final_avg:.2f} meters")
    
    time.sleep(2)

    # 4. AI Attack Simulation
    print_header("PHASE 3: AI THREAT DETECTION (KINETIC STRIKE)")
    print("-> SIMULATING DRONE CAPTURE (G-Force Spike to 28.5G)")
    
    test_qber = 0.02
    test_latency = 45.0
    test_force = 28.5 # High G-Force
    
    print(f"-> Telemetry Sent to AI: QBER={test_qber}, Latency={test_latency}ms, Force={test_force}G")
    action = ai_agent.predict(test_qber, test_latency, test_force)
    
    print("\n-> AI COMMANDER DECISION:")
    if action == 2:
        print("   [ACTION 2] KINETIC STRIKE DETECTED. EXECUTING PROTOCOL OMEGA (ISOLATE).")
    elif action == 1:
        print("   [ACTION 1] ANOMALY DETECTED. ROTATING QUANTUM KEYS.")
    else:
        print("   [ACTION 0] SYSTEM SECURE. CONTINUE OPERATIONS.")

if __name__ == "__main__":
    run_lite_simulation()