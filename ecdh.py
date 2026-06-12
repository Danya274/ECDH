import secrets
import hashlib


class KeyPair:
    def __init__(self, private_key, public_key):
        self.private_key = private_key
        self.public_key = public_key

    def __repr__(self):
        return f"KeyPair(private={self.private_key}, public={self.public_key})"


def generate_keypair(curve):
    private_key = secrets.randbelow(curve.n - 1) + 1
    public_key = curve.scalar_mul(private_key, curve.G)
    return KeyPair(private_key, public_key)


def compute_shared_secret(curve, private_key, other_public_key):
    if not curve.is_on_curve(other_public_key):
        raise ValueError("Публичный ключ не принадлежит кривой")

    shared_secret = curve.scalar_mul(private_key, other_public_key)
    return shared_secret


def derive_symmetric_key(shared_point, key_len=32):
    if shared_point.is_infinity():
        x_bytes = b'\x00'
    else:
        byte_length = (shared_point.x.bit_length() + 7) // 8
        byte_length = max(byte_length, 1)
        x_bytes = shared_point.x.to_bytes(byte_length, 'big')

    key = hashlib.sha256(x_bytes).digest()
    return key[:key_len]


def ecdh_exchange(curve):
    alice = generate_keypair(curve)
    bob = generate_keypair(curve)

    shared_secret_alice = compute_shared_secret(curve, alice.private_key, bob.public_key)
    shared_secret_bob = compute_shared_secret(curve, bob.private_key, alice.public_key)

    if shared_secret_alice != shared_secret_bob:
        raise ValueError("Общие секреты не совпадают")

    symmetric_key = derive_symmetric_key(shared_secret_alice)

    return {
        'alice_keys': alice,
        'bob_keys': bob,
        'shared_secret': shared_secret_alice,
        'symmetric_key': symmetric_key
    }
