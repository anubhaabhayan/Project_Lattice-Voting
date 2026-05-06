import numpy as np

# System parameters according to constraints
N = 1024
Q = 8380417
NOISE_STD = 3.2
DELTA = Q // 100

def _poly_add(a, b):
    return (a + b) % Q

def _poly_sub(a, b):
    return (a - b) % Q

def _poly_mul(a, b):
    """
    Multiply two polynomials a and b in Z_q[X]/(X^n+1)
    """
    # np.convolve multiplies polynomials efficiently
    c = np.convolve(a, b)
    
    # Reduction mod (X^n + 1)
    res = np.zeros(N, dtype=np.int64)
    for i in range(len(c)):
        if i >= N:
            res[i - N] = (res[i - N] - c[i]) % Q
        else:
            res[i] = (res[i] + c[i]) % Q
            
    return res % Q

def _sample_uniform():
    return np.random.randint(0, Q, size=N, dtype=np.int64)

def _sample_small():
    """Small polynomial with coefficients from {-1, 0, 1}"""
    return np.random.randint(-1, 2, size=N, dtype=np.int64)

def _sample_error():
    """Discrete Gaussian error polynomial"""
    return np.round(np.random.normal(0, NOISE_STD, size=N)).astype(np.int64) % Q

def generate_keys():
    """
    Generates Public Key and Secret Key pair.
    pk = (A, B) where B = -A * S + E (mod Q)
    sk = S
    """
    s = _sample_small()  # Secret key
    a = _sample_uniform()
    e = _sample_error()
    
    # B = -A*S + E (mod Q)
    _as = _poly_mul(a, s)
    b = _poly_add(-_as, e) % Q
    
    pk = (a, b)
    sk = s
    return pk, sk

def encrypt(pk, message: int):
    """
    Encrypt a bit (0 or 1) into ciphertext pair (U, V).
    U = A*R + E1
    V = B*R + E2 + message*Delta
    """
    if message not in [0, 1]:
        raise ValueError("Vote must be 0 or 1")
        
    a, b = pk
    r = _sample_small()
    e1 = _sample_error()
    e2 = _sample_error()
    
    # U = A*R + E1 (mod Q)
    u = _poly_add(_poly_mul(a, r), e1)
    
    # V = B*R + E2 + m*Delta (mod Q)
    v = _poly_add(_poly_mul(b, r), e2)
    v[0] = (v[0] + message * DELTA) % Q
    
    return (u, v)

def homomorphic_add(cipher1, cipher2):
    """
    Homomorphically adds two encrypted votes.
    (U1+U2, V1+V2)
    """
    u1, v1 = cipher1
    u2, v2 = cipher2
    
    u_sum = _poly_add(u1, u2)
    v_sum = _poly_add(v1, v2)
    
    return (u_sum, v_sum)

def decrypt(sk, cipher):
    """
    Decrypts the homomorphically tallied ciphertext.
    Returns the integer vote count.
    V + U*S (mod Q) ~= message*Delta
    """
    u, v = cipher
    s = sk
    
    # Decrypt V + U*S
    us = _poly_mul(u, s)
    res = _poly_add(v, us)
    
    # The message is embedded in the constant term: res[0]
    val = res[0]
    
    # Handle wrap-around modulo Q
    if val > Q // 2:
        val -= Q
        
    # Scale back down by Delta to get integer count
    decrypted_message = round(val / DELTA)
    return max(0, int(decrypted_message))
