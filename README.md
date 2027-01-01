# X Seed Phrase Challenge

**Posted by:** @inno_sol  
**Date:** Jan 1, 2027, 12:32 AM JST  
**Prize:** ~100 USDC on Solana  
**Target wallet:** `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`  

> "there is 12 words in this image that unlock a solana seedphrase. the first person to find it gets access to a wallet with 100 USDC. this round is harder than the previous one. i hope ai doesn't crack it easily. be smart. good luck."

## Challenge

The image `puzzle.jpg` contains 12 BIP39 seed words. They form a Solana wallet seed phrase. The wallet holds ~100 USDC + small SOL for gas.

## Repo structure

```
x-seedphrase-challenge/
├── README.md              # This file
├── puzzle.jpg             # The challenge image
├── sweep.sh               # Sweep wallet once seed is found
├── analyze/               # Image analysis scripts
│   ├── ocr.py             # OCR attempts
│   ├── stego.py           # Steganography detection
│   └── preprocess.py      # Image preprocessing
├── data/                  # Extracted artifacts
└── .gitignore
```

## Wallet status

As of Jan 1, 2027 ~3h after posting:
- 100.001311 USDC
- 0.01397 SOL
- Still unclaimed

## How to claim

1. Find the 12 words in the image
2. Run `./sweep.sh <word1> <word2> ... <word12>` to sweep funds

## Notes

- BIP39 English wordlist (2048 words)
- The wallet is a standard Solana wallet derived from the seed phrase
- No passphrase