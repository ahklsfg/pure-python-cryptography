"""Number-theory operations for RSA."""

from secrets import randbelow, randbits

__all__ = [
    "egcd",
    "modinv",
    "modexp",
    "is_probable_prime",
    "gen_prime",
    "crt",
]


def _small_primes(limit):
    """Generate trial divisors with the sieve of Eratosthenes."""
    sieve = [True] * limit
    sieve[:2] = [False, False]
    for candidate in range(2, limit):
        if sieve[candidate]:
            for multiple in range(candidate * candidate, limit, candidate):
                sieve[multiple] = False
    return tuple(number for number, prime in enumerate(sieve) if prime)


_TRIAL_PRIMES = _small_primes(400)


def egcd(a, b):
    """Return the gcd and Bézout coefficients."""
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r:
        quotient, remainder = divmod(old_r, r)
        old_r, r = r, remainder
        old_x, x = x, old_x - quotient * x
        old_y, y = y, old_y - quotient * y

    if old_r < 0:
        return -old_r, -old_x, -old_y
    return old_r, old_x, old_y


def modinv(a, m):
    """Return the inverse of a modulo m or raise ValueError."""
    if m < 2:
        raise ValueError("modulus must be at least 2")
    gcd, coefficient, _ = egcd(a % m, m)
    if gcd != 1:
        raise ValueError("inverse does not exist")
    return coefficient % m


def modexp(base, exp, mod):
    """Compute modular exponentiation, using the inverse for negative exponents."""
    if mod <= 0:
        raise ValueError("modulus must be positive")
    if mod == 1:
        return 0
    if exp < 0:
        base = modinv(base, mod)
        exp = -exp

    base %= mod
    result = 1
    while exp:
        if exp & 1:
            result = result * base % mod
        base = base * base % mod
        exp >>= 1
    return result


def is_probable_prime(n, rounds=40):
    """Test n for probable primality with Miller–Rabin."""
    if rounds < 1:
        raise ValueError("at least one Miller–Rabin round is required")
    if n < 2:
        return False
    for prime in _TRIAL_PRIMES:
        if prime * prime > n:
            return True
        if n % prime == 0:
            return False

    odd_part = n - 1
    twos = 0
    while odd_part & 1 == 0:
        odd_part >>= 1
        twos += 1

    for _ in range(rounds):
        base = 2 + randbelow(n - 3)
        residue = modexp(base, odd_part, n)
        if residue in (1, n - 1):
            continue
        for _ in range(twos - 1):
            residue = residue * residue % n
            if residue == n - 1:
                break
        else:
            return False
    return True


def gen_prime(bits, *, top_two=False):
    """Generate a random prime of the requested bit length."""
    if bits < 2:
        raise ValueError("prime bit length must be at least 2")
    required_bits = (1 << (bits - 1)) | 1
    if top_two:
        required_bits |= 1 << (bits - 2)
    while True:
        candidate = randbits(bits) | required_bits
        if is_probable_prime(candidate):
            return candidate


def crt(residues, moduli):
    """Combine congruences using the Chinese Remainder Theorem."""
    if len(residues) != len(moduli) or not moduli:
        raise ValueError("residues and moduli must have the same nonzero length")
    result, product = 0, 1
    for residue, modulus in zip(residues, moduli):
        if modulus < 1:
            raise ValueError("all moduli must be positive")
        if modulus == 1:
            continue
        # Keep the existing congruences by adding a multiple of the product.
        # Inverting the product finds that multiple and checks coprimality.
        multiple = (residue - result) * modinv(product, modulus) % modulus
        result += product * multiple
        product *= modulus
    return result
