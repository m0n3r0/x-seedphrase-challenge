#!/usr/bin/env python3
"""Deterministic BIP39 -> Solana Ed25519 pubkey verifier (SLIP-0010 / Phantom path)."""
import hashlib, hmac, sys
import base58
from nacl.signing import SigningKey
from mnemonic import Mnemonic

TARGET = "6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV"
HARDENED = 0x80000000


def master_key(seed: bytes):
    k = hmac.new(b"ed25519 seed", seed, hashlib.sha512).digest()
    return k[:32], k[32:]


def derive_child(key: bytes, chain: bytes, index: int):
    data = b"\x00" + key + index.to_bytes(4, "big")
    digest = hmac.new(chain, data, hashlib.sha512).digest()
    return digest[:32], digest[32:]


def derive_path(seed: bytes, path="m/44'/501'/0'/0'"):
    key, chain = master_key(seed)
    for part in path.split("/")[1:]:
        hardened = part.endswith("'")
        idx = int(part.rstrip("'")) | (HARDENED if hardened else 0)
        key, chain = derive_child(key, chain, idx)
    return key


def pubkey_from_words(words, passphrase="", path="m/44'/501'/0'/0'"):
    phrase = " ".join(words) if isinstance(words, (list, tuple)) else words
    seed = Mnemonic("english").to_seed(phrase, passphrase=passphrase)
    sk = derive_path(seed, path)
    return str(base58.b58encode(SigningKey(sk).verify_key.encode()).decode())


def check(words, passphrase="", path="m/44'/501'/0'/0'"):
    pk = pubkey_from_words(words, passphrase, path)
    return pk == TARGET, pk


if __name__ == "__main__":
    if len(sys.argv) < 13:
        print("Usage: verify.py w1 w2 ... w12 [passphrase] [path]")
        sys.exit(2)
    words = sys.argv[1:13]
    ok, pk = check(words, sys.argv[13] if len(sys.argv) > 13 else "",
                    sys.argv[14] if len(sys.argv) > 14 else "m/44'/501'/0'/0'")
    print("derived:", pk)
    print("target :", TARGET)
    print("MATCH" if ok else "MISMATCH")
    sys.exit(0 if ok else 1)
