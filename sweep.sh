#!/bin/bash
# Sweep Solana wallet derived from 12 BIP39 seed words
# Usage: ./sweep.sh word1 word2 ... word12
# Requires: solana-cli, spl-token, jq

set -euo pipefail

if [ $# -ne 12 ]; then
  echo "Usage: $0 word1 word2 ... word12"
  echo "Provide exactly 12 BIP39 seed words"
  exit 1
fi

SEED_PHRASE="$*"
TARGET="6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV"
DEST="${1:-default}"

echo "=== Solana Seed Phrase Wallet Sweeper ==="
echo "Target wallet: $TARGET"
echo "Seed phrase: $SEED_PHRASE"
echo ""

# Check solana CLI
if ! command -v solana &>/dev/null; then
  echo "ERROR: solana CLI not found. Install with:"
  echo "  sh -c \"\$(curl -sSfL https://release.solana.com/stable/solana-install-init-x86_64-apple-darwin.tar.gz)\""
  exit 1
fi

WORKDIR=$(mktemp -d)
trap 'rm -rf "$WORKDIR"' EXIT

# Derive keypair from seed phrase
echo "Deriving keypair from seed phrase..."
echo "$SEED_PHRASE" | solana-keygen recover --prompt-phrase --outfile "$WORKDIR/keypair.json" --force 2>/dev/null

DERIVED=$(solana-keygen pubkey "$WORKDIR/keypair.json")
echo "Derived wallet: $DERIVED"

if [ "$DERIVED" != "$TARGET" ]; then
  echo "MISMATCH: Derived wallet does not match target!"
  echo "  Derived: $DERIVED"
  echo "  Target:  $TARGET"
  echo "The seed phrase is incorrect."
  exit 1
fi

echo "SEED PHRASE IS CORRECT!"
echo ""

# Check balances
echo "=== Balances ==="
SOL_BALANCE=$(solana balance "$TARGET" --output json 2>/dev/null | jq -r '.balance' 2>/dev/null || echo "0")
echo "SOL: $SOL_BALANCE"

USDC_BALANCE=$(spl-token balance EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v --owner "$TARGET" 2>/dev/null || echo "0")
echo "USDC: $USDC_BALANCE"

echo ""
echo "To sweep funds, run:"
echo "  solana transfer --from $WORKDIR/keypair.json <DEST_ADDRESS> $SOL_BALANCE --allow-unfunded-recipient"
echo "  spl-token transfer --from $WORKDIR/keypair.json EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v <AMOUNT> <DEST_ADDRESS> --owner $WORKDIR/keypair.json"

echo ""
echo "Keypair saved at: $WORKDIR/keypair.json"