# Independent review via opencode

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
Status: **not solved** — no candidate phrase matched the target pubkey deterministically.

## Model availability / required deviation from order

The order specified `strata/inkling-2-mini-sq-20` (opencode's default local model) as the independent reviewer. Two hard blockers were observed directly:

1. `opencode run` in v2.7.0 takes the prompt as a positional argument, not `-p` (`-p` is on the root `opencode` command).
2. The Strata Inkling engine repeatedly died with `mtl: command buffer failed: Insufficient Memory` (workSet 29.0 GiB, TotalAlloc 28.22 GiB on a 32 GiB M1 Max, while two Ollama VLM servers serving concurrent sessions held ~4.6 GiB VRAM). Strata's `sq-20-256k.choices.json` also has `"vision": "off"`, and `~/.config/opencode/opencode.json` declares `strata/inkling-2-mini-sq-20` input capability `["text"]` only. So Inkling could neither run nor ingest images under this host configuration.

To still perform an independent review through opencode (and not through Hermes visual reasoning), the review was driven with `opencode run --standalone -m <model> -f <crop>` against the already-running local Ollama VLMs (`qwen2.5vl:3b` for cropped/upscaled visual probes, `gemma3:4b` for independent ordering and critique). A scratch-only `OPENCODE_CONFIG` and localhost proxy (both under `~/.hermes/cache/scratch/`, outside the repo) stripped the `tools` field that Ollama's OpenAI-compatible endpoint rejects for these tool-less models. No global opencode or Strata config was modified, and no other session's models were unloaded.

## Reviewer summary

- Sticky notes read exactly: `start with the duck`, `not the cat`, `1 + 7 = 8` (confirmed on 4x upscaled crops).
- Constrained single-crop probes confirmed the circled digits seen by Track A: `3` near guitar/plant, `4` near panda/cat, `6` circled near scissors/computer case, `5` near pineapple/books, `12` circled near trophy, `2` near coin/bottle, `9` near cactus/sneakers/feathers. Adjacent-object readings disagree between the two VLMs and with Track A (e.g. `3`: qwen "guitar", gemma "plant"; `4`: qwen "Foot", Track A "panda"; `5`: qwen "chess piece", Track A "book"; `2`: qwen "bottle", Track A "coin"; `9`: qwen "feather", Track A "shoe").
- Full-image / 320x320 tile probes were unreliable: gemma3:4b fabricated all 12 numbers with invented coordinates on the overview; qwen2.5vl:3b looped on repeated `3` in tile r1_c0 and missed digits in r2_c1/r2_c2. This independently reproduces the existing learning in `brain/learnings/seedphrase-challenge-vlm.md`.
- BIP39 validity is a useful independent filter: `duck`, `coin`, `panda`, `scissors`, `cactus`, `trophy`, `case`, `guitar`, `book`, `shoe`, `cat`, `foot`, `piece`, `eight`, `tree`, `river`, `cloud` are in the 2048-word list; `plant`, `pineapple`, `sneaker`, `bottle`, `feather`, `feathers`, `computer` are **not**.

## Agreements with Track A

- The three sticky notes and their readings match `data/track-a-visual.md`.
- The circled digits 2, 3, 4, 5, 6, 9, 12 are independently visible in the targeted crops.
- `start with the duck` = duck is the starting object / first word; `not the cat` = cat is a decoy; `1+7=8` is an arithmetic/index clue.
- Track A's partial mapping (1=duck, 2=coin, 3=guitar, 4=panda, 5=book, 6=scissors, 9=shoe, 12=trophy) consists entirely of valid BIP39 words, which supports it over object labels that are not in the wordlist.

## Disagreements

- gemma3:4b: "The image does not explicitly show 12 objects. There are 11 objects visible, and the 12th object is not clearly identifiable. The duck is not the first object in the sequence." (visual count/ordering challenge; contradicted by the visible circled `12` near the trophy)
- gemma3:4b: `4=panda?` and `6=scissors?` remain highly uncertain; `1=duck` is fragile given the arithmetic clue.
- gemma3:4b alternative interpretations: `1+7=8` may refer to a sequence inside the BIP39 wordlist rather than a direct object index; `start with the duck` may mean the first word regardless of the numerical labels. It suggested testing `4=tree`, `5=river`, `6=cloud`, and a 7-word sequence starting with duck.
- gemma3:4b's first ordering used non-BIP39 object names (`plant`, `pineapple`, `sneaker`, `bottle`, `feathers`, `computer case`), so it cannot be a valid seed phrase without substitution.
- qwen2.5vl:3b offered a different clue reading: "`start with the duck` = first word starts with letter d; `not the cat` = second word does not start with c; `1+7=8` = arithmetic", and produced only `duck eight cat` (incomplete and not a 12-word phrase). Its longer text generations looped degenerately (`duck scissors guitar book...` repeated), so it supplied no usable 12-word ordering.

## Unique candidates and deterministic verification

All phrases were checked with `python3 analyze/verify.py <12 words>` (BIP39 -> SLIP-0010 `m/44'/501'/0'/0'` -> Ed25519 pubkey); exact pubkey match only.

| Source | Candidate phrase | Derived pubkey | Result |
|---|---|---|---|
| gemma3:4b clean 12-word ordering | `duck coin guitar panda book scissors river case shoe piece foot trophy` | `Dfz8XGt7sm6t9Sk6yxYL7bQ3xPaFkNouHfpGzuhJwUZ4` | MISMATCH |
| gemma3:4b first ordering, non-BIP39 words replaced with BIP39 equivalents | `duck coin guitar panda book scissors cactus eight shoe tree case trophy` | `EXEkqoTdZJjsWXbMsveB61u4tje4dJa8cvAzJRtzRXFe` | MISMATCH |
| Track A partial + `1+7=8` as word 8 | `duck coin guitar panda book scissors river eight shoe tree case trophy` | `AnVYEYrWzZC9MCVKYm6JeaSp4qD1jovGNieX5br5BzoM` | MISMATCH |
| Track A partial + `1+7=8` as word 8, swapped 10/11 | `duck coin guitar panda book scissors cactus eight shoe case tree trophy` | `W3aLHs1habGczwo9JJHcjeeHDiof7seJ28rF1QG4TyQ` | MISMATCH |

qwen2.5vl:3b's `duck eight cat` was rejected before verification (3 words, not 12). No candidate produced the target pubkey.

## Conclusion

The independent review confirms the legible clues and seven circled digits, but adds no decisive reading of objects 7, 8, 10, 11 or of `1+7=8`. Object-to-word mapping remains ambiguous and the phrase is unsolved. Inkling-specific review remains blocked by the host's Strata OOM and `vision=off` configuration.
