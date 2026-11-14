import numpy as np

Y0, MU, T = 0.78, 3.5821656, 0.6

def key_stream(length):
    y, z = Y0, np.zeros(length, dtype=np.int8)
    for i in range(length):
        y = MU * y * (1 - y)
        z[i] = 1 if y >= T else 0
    return z

def encrypt(bits):
    return np.bitwise_xor(np.asarray(bits, dtype=np.int8), key_stream(len(bits)))

def decrypt(bits):
    return encrypt(bits)