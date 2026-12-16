import os
from math import gcd

BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _primes(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * len(sieve[i * i::i])
    return [i for i, v in enumerate(sieve) if v]


PRIMES = _primes(1000)
CHUNKS = []
_cur = 1
for _p in PRIMES:
    if _cur > (1 << 62) // _p:
        CHUNKS.append(_cur)
        _cur = 1
    _cur *= _p
CHUNKS.append(_cur)


def is_prime(n):
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES:
        a %= n
        if a < 2:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    c = 1
    while True:
        y, r, q, g = 2, 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g
        c += 1


def _split(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    d = rho(n)
    _split(d, out)
    _split(n // d, out)


_cache = {}


def sigma(n):
    hit = _cache.get(n)
    if hit is not None:
        return hit
    m, fac = n, []
    for chunk in CHUNKS:
        if m == 1:
            break
        g = gcd(m, chunk)
        while g > 1:
            for p in PRIMES:
                if g % p == 0:
                    while m % p == 0:
                        m //= p
                        fac.append(p)
                    while g % p == 0:
                        g //= p
                    break
            else:
                break
    _split(m, fac)
    fac.sort()
    total, i = 1, 0
    while i < len(fac):
        p, e = fac[i], 0
        while i < len(fac) and fac[i] == p:
            i += 1
            e += 1
        total *= (pow(p, e + 1) - 1) // (p - 1)
    _cache[n] = total
    return total


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outp = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = sorted(f for f in os.listdir(inp) if f.endswith(".in"))[0]
    data = open(os.path.join(inp, name), "rb").read().split()
    nums = [int(t) for t in data[1:]]
    res = "\n".join(str(sigma(n)) for n in nums) + "\n"
    os.makedirs(outp, exist_ok=True)
    open(os.path.join(outp, name[:-3] + ".out"), "w").write(res)


if __name__ == "__main__":
    main()
