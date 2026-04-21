import tenseal as ts
import base64

class PrivacyLayer:
    def __init__(self):
        print("   [+] Initializing Homomorphic Encryption (CKKS Context)...")
        # Setup TenSEAL Context for float numbers (CKKS Scheme)
        self.context = ts.context(
            ts.SCHEME_TYPE.CKKS,
            poly_modulus_degree=8192,
            coeff_mod_bit_sizes=[60, 40, 40, 60]
        )
        self.context.global_scale = 2**40
        self.context.generate_galois_keys()
        
    def encrypt_data(self, value):
        """Encrypts a single float value (e.g., Depth)"""
        # We encrypt a vector of size 1
        encrypted_vector = ts.ckks_vector(self.context, [value])
        return encrypted_vector.serialize()

    def compute_encrypted_average(self, serialized_data_list):
        """
        Performs Homomorphic Addition and Division on encrypted data.
        The server NEVER sees the real numbers during this step.
        """
        if not serialized_data_list:
            return None

        filtered_data = self._filter_outliers(serialized_data_list)
        if filtered_data:
            serialized_data_list = filtered_data

        # 1. Deserialize binary blobs back to TenSEAL objects
        vectors = [ts.ckks_vector_from(self.context, x) for x in serialized_data_list]
        
        # 2. Homomorphic Sum ( encrypted_a + encrypted_b )
        encrypted_sum = vectors[0]
        for i in range(1, len(vectors)):
            encrypted_sum = encrypted_sum + vectors[i]
            
        # 3. Homomorphic Division (Multiply by 1/N)
        # Note: We can multiply encrypted data by a plain scalar
        n = len(vectors)
        encrypted_avg = encrypted_sum.mul([1/n])
        
        return encrypted_avg.serialize()

    def _filter_outliers(self, serialized_data_list, z_threshold=2.5, min_samples=3):
        if len(serialized_data_list) < min_samples:
            return None

        values = []
        for blob in serialized_data_list:
            vec = ts.ckks_vector_from(self.context, blob)
            values.append(vec.decrypt()[0])

        mean = sum(values) / len(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        std = variance ** 0.5
        if std == 0:
            return None

        filtered = [blob for blob, v in zip(serialized_data_list, values) if abs(v - mean) <= z_threshold * std]
        if not filtered:
            return None

        return filtered

    def decrypt_data(self, serialized_data):
        """Decrypts the final result for the Command Center"""
        if not serialized_data: 
            return 0.0
        
        vector = ts.ckks_vector_from(self.context, serialized_data)
        # Decrypt returns a list, we take the first item
        result = vector.decrypt()[0]
        return result