# Learning: bounded deterministic Solana phrase verification

- `analyze/verify.py` implements SLIP-0010 ed25519 correctly: master key and `m/0'` key
  match test vector 1. Non-hardened Solana path variants can reuse the hardened-style
  HMAC `derive_child` with an unhardened index; `analyze/phase5_verify.py` was
  cross-checked against `pubkey_from_words` on all 9 paths.
- Caching `Mnemonic.to_seed` per (phrase, passphrase) and deriving all paths from that
  seed gives ~22k pubkey derivations/s on 10 cores (vs ~600/s single-core with
  `pubkey_from_words` recomputing PBKDF2 per path). Always bound Cartesian object-word
  families before launching: 20^5 unknown slots x 54 known-slot choices x 2 orders
  is 345M phrases and cannot finish in a 600s stage, while 20^4 x 6 variants is
  960k phrases (~400s).
- Negative phase-5 result: ~1.77M phrase evaluations / 16.88M derivations over
  BIP39 index/arithmetic orderings, phase-4 partial mapping, and exact badge census
  mappings (9 paths, 9 image-hinted passphrases on the small family) produced no
  pubkey match. See `data/track-a-visual.md` for the exact searched space.
