import random
import math
import hashlib as h


# Inc
def inc(k=128):
    """while True:
        p = random.getrandbits(k)
        if MRT(p):
            break
    while True:
        q = random.getrandbits(k)
        if MRT(p):
            break"""
    p = 999953
    q = 999907
    return p, q, p * q, (p - 1) * (q - 1)


def key_gen(fn):
    e = random.randint(2, fn)
    while math.gcd(e, fn) != 1:  # kibovitett euklideszi
        e = random.randint(2, fn)

    d = pow(e, -1, fn)  # kibovitett

    return e, d


def enc(m, e, n):
    return pow(m, e, n)  # gyors hatvany


def dec(c, d, n):
    return pow(c, d, n)  # kinai maradek tetel


def sign(m, d, n):
    # h(m1)*h(m2) != h(m1*m2)
    # a gond azvolt: m1^d * m2^d = (m1*m2)^d
    hv = h.sha256(m.to_bytes(32))
    hash_as_int = int(hv.hexdigest(), 16) % n
    return pow(hash_as_int, d, n)  # Kinai maradek tetel


def verify(m, e, n, S):
    hv = h.sha256(m.to_bytes(32))
    hash_as_int = int(hv.hexdigest(), 16) % n
    return pow(S, e, n) == hash_as_int  # gyorshatvanyt


p, q, n, fn = inc()

e, d = key_gen(fn)

m1 = 1234567
S1 = sign(m1, d, n)  # m1 ^ d mod n
# m1, S1
print(verify(m1, e, n, S1))
m3 = m1 * m1 % n
S3 = S1 * S1 % n
print(verify(m3, e, n, S3))