import random
import hashlib as h


# --- Segédfüggvények (Algoritmusok) ---

def gyorshatvany(alap, kitevo, modulus):
    """Gyorshatványozás (Square-and-multiply) algoritmus."""
    eredmeny = 1
    alap = alap % modulus
    while kitevo > 0:
        if kitevo % 2 == 1:
            eredmeny = (eredmeny * alap) % modulus
        alap = (alap * alap) % modulus
        kitevo //= 2
    return eredmeny


def kiterjesztett_euklideszi(a, b):
    """Visszaadja (g, x, y) értéket, ahol ax + by = gcd(a, b)."""
    if a == 0:
        return b, 0, 1
    else:
        g, y, x = kiterjesztett_euklideszi(b % a, a)
        return g, x - (b // a) * y, y


def mod_inverz(e, fn):
    """Moduláris inverz kiszámítása a kiterjesztett euklideszi algoritmussal."""
    g, x, y = kiterjesztett_euklideszi(e, fn)
    if g != 1:
        raise Exception('A moduláris inverz nem létezik')
    else:
        return x % fn


def gcd(a, b):
    """Legnagyobb közös osztó (Euklideszi algoritmus)."""
    while b:
        a, b = b, a % b
    return a


def kinai_maradek_tetel(c, d, p, q):
    """Dekódolás gyorsítása a Kínai Maradéktétel (CRT) segítségével."""
    # d_p = d mod (p-1), d_q = d mod (q-1)
    dp = d % (p - 1)
    dq = d % (q - 1)

    # q_inv = q^(-1) mod p
    q_inv = mod_inverz(q, p)

    # Részszámítások
    m1 = gyorshatvany(c, dp, p)
    m2 = gyorshatvany(c, dq, q)

    # Garner-féle formula az egyesítéshez
    h_val = (q_inv * (m1 - m2)) % p
    m = m2 + h_val * q
    return m


# --- Fő RSA metódusok ---

def inc(k=128):
    """
    Inicializálás.
    A példa kedvéért statikus prímek, de a struktúra készen áll a generálásra.
    """
    # Nagyobb prímek a biztonság érdekében (vagy maradnak a kicsik teszteléshez)
    p = 999953
    q = 999907
    n = p * q
    fn = (p - 1) * (q - 1)
    return p, q, n, fn


def key_gen(fn):
    """Kulcsgenerálás."""
    e = random.randint(2, fn - 1)
    while gcd(e, fn) != 1:
        e = random.randint(2, fn - 1)

    d = mod_inverz(e, fn)
    return e, d


def enc(m, e, n):
    """Titkosítás gyorshatványozással."""
    return gyorshatvany(m, e, n)


def dec(c, d, p, q):
    """Visszafejtés Kínai Maradéktétellel."""
    return kinai_maradek_tetel(c, d, p, q)


def sign(m, d, p, q):
    """Aláírás készítése: Hash -> CRT alapú hatványozás."""
    # Hash kiszámítása (sha256)
    hv = h.sha256(str(m).encode())
    hash_as_int = int(hv.hexdigest(), 16) % (p * q)
    # Az aláírás valójában egy dekódolási művelet a privát kulccsal
    return kinai_maradek_tetel(hash_as_int, d, p, q)


def verify(m, e, n, S):
    """Aláírás ellenőrzése: S^e mod n == Hash(m)."""
    hv = h.sha256(str(m).encode())
    hash_as_int = int(hv.hexdigest(), 16) % n
    # Ellenőrzés gyorshatványozással
    return gyorshatvany(S, e, n) == hash_as_int


# --- Futtatás és Tesztelés ---

p, q, n, fn = inc()
e, d = key_gen(fn)

m1 = 1234567
print(f"Eredeti üzenet: {m1}")

# Titkosítás és visszafejtés teszt
c = enc(m1, e, n)
decoded = dec(c, d, p, q)
print(f"Visszafejtett üzenet: {decoded} (Siker: {m1 == decoded})")

# Aláírás teszt
S1 = sign(m1, d, p, q)
print(f"Aláírás ellenőrzése (m1): {verify(m1, e, n, S1)}")

# Homomorf tulajdonság elleni védelem tesztje (Hash-elés miatt ez már nem fog működni)
m3 = (m1 * m1) % n
S3 = (S1 * S1) % n
print(f"Manipulált aláírás ellenőrzése (m3): {verify(m3, e, n, S3)}")