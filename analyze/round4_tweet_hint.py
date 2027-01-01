#!/usr/bin/env python3
"""Round 4: apply the @inno_sol 5-cipher tweet hint to puzzle.jpg elements.

Cipher families (one per '/'-separated token in the author's tweet):
  binary   - 8-bit binary ASCII
  morse    - International Morse code
  braille  - Unicode Braille patterns (U+2800 + dots 1-6)
  a1z26    - 1=a .. 26=z, hyphen-separated
  t9       - T9 / phone multi-tap (2=a .. 9=wxyz), space-separated tap groups

Usage:
  python3 analyze/round4_tweet_hint.py selftest
  python3 analyze/round4_tweet_hint.py tokens
  python3 analyze/round4_tweet_hint.py visual
  python3 analyze/round4_tweet_hint.py verify
"""
import json
import os
import re
import sys
import urllib.request

from mnemonic import Mnemonic

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import TARGET, check, pubkey_from_words

WORDLIST = set(Mnemonic("english").wordlist)

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
    ".-.-.-": ".", "--..--": ",", "..--..": "?", "-....-": "-", "-..-.": "/",
    ".----.": "'", ".-..-.": '"', "-.--.": "(", "-.--.-": ")",
}
MORSE_INV = {v: k for k, v in MORSE.items()}

# Standard Unicode Braille cell offsets (U+2800 + bitmask of dots 1..6).
BRAILLE_INV = {
    0x01: "a", 0x03: "b", 0x09: "c", 0x19: "d", 0x11: "e", 0x0b: "f",
    0x1b: "g", 0x13: "h", 0x0a: "i", 0x1a: "j", 0x05: "k", 0x07: "l",
    0x0d: "m", 0x1d: "n", 0x15: "o", 0x0f: "p", 0x1f: "q", 0x17: "r",
    0x0e: "s", 0x1e: "t", 0x25: "u", 0x27: "v", 0x3a: "w", 0x2d: "x",
    0x3d: "y", 0x35: "z", 0x04: "'", 0x28: "-",
}

T9_LETTERS = {
    "2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno",
    "7": "pqrs", "8": "tuv", "9": "wxyz",
}


def decode_binary(tok):
    bits = re.findall(r"[01]{8}", tok)
    if not bits or re.search(r"[^01\s]", tok):
        return None
    out = "".join(chr(int(b, 2)) for b in bits)
    return out if out.isprintable() else None


def decode_morse(tok):
    tok = tok.strip().rstrip(",!?;:")
    if not re.fullmatch(r"[.\-/ ]+", tok) or not re.search(r"[.-]", tok):
        return None
    words = re.split(r"\s*/\s*|\s{2,}", tok.strip())
    res = []
    for w in words:
        codes = w.split()
        if not all(c in MORSE for c in codes):
            return None
        res.append("".join(MORSE[c] for c in codes))
    return " ".join(res)


def decode_braille(tok):
    if not re.fullmatch(r"[\u2800-\u28ff.,!?'\"\s]+", tok):
        return None
    chars = [c for c in tok if "\u2800" <= c <= "\u28ff"]
    if not chars:
        return None
    out = ""
    for c in chars:
        mask = ord(c) - 0x2800
        out += BRAILLE_INV.get(mask, "?")
    return out if "?" not in out else None


def decode_a1z26(tok):
    tok = tok.strip().rstrip(".,!?;)")
    nums = re.findall(r"\b(\d{1,2})\b", tok)
    if not nums or re.search(r"[^\d\-\s]", tok):
        return None
    vals = [int(n) for n in nums]
    if not all(1 <= v <= 26 for v in vals):
        return None
    return "".join(chr(64 + v) for v in vals)


def decode_t9(tok):
    tok = tok.strip().lstrip("(").rstrip("),.!?;: 🎁")
    groups = tok.split()
    if not groups:
        return None
    out = ""
    for g in groups:
        if not re.fullmatch(r"[2-9]{1,4}", g):
            return None
        letters = T9_LETTERS[g[0]]
        if len(g) > len(letters):
            return None
        out += letters[len(g) - 1]
    return out


DECODERS = {
    "binary": decode_binary,
    "morse": decode_morse,
    "braille": decode_braille,
    "a1z26": decode_a1z26,
    "t9": decode_t9,
}


def classify(tok):
    hits = {}
    for name, fn in DECODERS.items():
        val = fn(tok)
        if val is not None:
            hits[name] = val
    return hits


def selftest():
    raw = open("data/tweet-hint.md").read()
    block = re.search(r"```\n(.*?)\n```", raw, re.S).group(1)
    expected = re.search(r"^> (.*)$", raw, re.M).group(1)
    tokens = [t.strip() for line in block.strip().splitlines() for t in line.split("/")]
    tokens = [t for t in tokens if t]
    decoded = []
    family_counts = {}
    for tok in tokens:
        hits = classify(tok)
        if len(hits) != 1:
            print(f"AMBIGUOUS/UNDECODED: {tok!r} -> {hits}")
            continue
        fam, val = next(iter(hits.items()))
        family_counts[fam] = family_counts.get(fam, 0) + 1
        decoded.append(val)
    got = " ".join(decoded)
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    matched = norm(got) == norm(expected)
    print("tokens:", len(tokens), "families:", family_counts)
    print("exact normalized match:", matched)
    if not matched:
        print("got     :", got)
        print("expected:", expected)
    return matched


def t9_partitions(digits):
    """All valid multi-tap decodings of a raw T9 digit string."""
    out = []

    def rec(i, cur):
        if i == len(digits):
            out.append(cur)
            return
        ch = digits[i]
        if ch not in T9_LETTERS:
            return
        maxlen = len(T9_LETTERS[ch])
        for n in range(1, min(maxlen, len(digits) - i) + 1):
            run = digits[i:i + n]
            if len(set(run)) == 1:
                rec(i + n, cur + T9_LETTERS[ch][n - 1])

    rec(0, "")
    return out


def tokens():
    results = {}
    sources = {
        "badges_7": "1 3 4 5 6 9 12",
        "badges_8_with_coin2": "1 2 3 4 5 6 9 12",
        "badge_stream_7": "13456912",
        "badge_stream_8": "123456912",
        "equation": "1 7 8",
        "equation_stream": "178",
        "monitor": "17.8K",
        "sticky_pink": "start with the duck",
        "sticky_cabinet": "not the cat",
        "sticky_yellow": "1+7=8",
    }
    print("=== Decoder application to visible puzzle.jpg tokens ===")
    for name, tok in sources.items():
        hits = classify(tok)
        results[name] = hits
        print(f"{name:22s} {tok!r:24s} -> {hits if hits else 'NO DECODE'}")

    # A1Z26 badge-number -> letter constraint vs rule-R object words.
    rule_r = {1: "parrot", 2: "coin", 3: "guitar", 4: "panda", 5: "book",
              6: "tower", 9: "sock", 12: "trophy"}
    a1z26_check = {str(n): {"word": w, "a1z26_letter": chr(64 + n),
                            "word_initial": w[0].upper(),
                            "match": w[0].upper() == chr(64 + n)}
                   for n, w in rule_r.items()}
    print("\n=== A1Z26 badge-number vs rule-R word initial ===")
    for k, v in a1z26_check.items():
        print(f"badge {k:>2s}: A1Z26={v['a1z26_letter']}  R={v['word']:8s} "
              f"initial={v['word_initial']}  match={v['match']}")
    results["a1z26_badge_vs_rule_r"] = a1z26_check

    # 8-bit binary ASCII from zero-padded badge/equation numbers.
    bin_check = {}
    for n in [1, 2, 3, 4, 5, 6, 7, 8, 9, 12]:
        b = format(n, "08b")
        ch = chr(int(b, 2))
        bin_check[n] = {"bits": b, "printable": ch.isprintable(), "char": ch if ch.isprintable() else "CONTROL"}
    print("\n=== 8-bit binary ASCII of badge/equation numbers ===")
    for n, v in bin_check.items():
        print(f"{n:>2d} -> {v['bits']} -> {v['char']}")
    results["binary_numbers"] = bin_check

    # T9 tap partitions of raw digit streams: any BIP39 word produced?
    print("\n=== T9 multi-tap partitions of badge/equation digit streams ===")
    t9_hits = {}
    for name, digits in [("badge_stream_7", "13456912"),
                         ("badge_stream_8", "123456912"),
                         ("equation_stream", "178"),
                         ("equation_rev", "871")]:
        parts = t9_partitions(digits)
        bip39 = sorted({p for p in parts if p in WORDLIST})
        exact = [p for p in bip39 if len(p) == len(digits)]
        t9_hits[name] = {"partitions": len(parts), "bip39_substrings": bip39,
                         "exact_bip39": exact}
        print(f"{name:18s} partitions={len(parts):5d} exact_bip39={exact} "
              f"bip39_substrings={bip39[:20]}")
    results["t9_partitions"] = t9_hits

    # Inverse direction: encode rule-R + prominent scene words into each family;
    # check whether any encoded form matches a visible numeric token.
    scene = sorted(set(rule_r.values()) | {
        "duck", "cat", "cactus", "trumpet", "key", "dice", "cup", "banana", "lemon",
        "monitor", "clock", "rug", "paper", "cash", "hat", "glove", "lamp",
        "scissors", "box", "desk", "fruit", "wing", "bird", "flower", "leaf", "shoe",
    })
    morse_inv = lambda w: " ".join(MORSE_INV[c] for c in w.upper())
    braille_inv = lambda w: "".join(chr(0x2800 + next(m for m, c in BRAILLE_INV.items() if c == ch))
                                    for ch in w.lower())
    a1z26_enc = lambda w: "-".join(str(ord(c) - 96) for c in w.lower())
    t9_enc = lambda w: " ".join(str(k) * (T9_LETTERS[str(k)].index(c) + 1)
                                for c in w.lower()
                                for k in range(2, 10) if c in T9_LETTERS[str(k)])
    encoders = {"binary": lambda w: " ".join(format(ord(c), "08b") for c in w.lower()),
                "morse": morse_inv, "braille": braille_inv,
                "a1z26": a1z26_enc, "t9": t9_enc}
    visible_nums = {"1", "3", "4", "5", "6", "9", "12", "1+7=8", "17.8K",
                    "13456912", "123456912", "178"}
    inv_hits = []
    for w in scene:
        for fam, enc in encoders.items():
            s = enc(w)
            if s in visible_nums:
                inv_hits.append((w, fam, s))
    print("\n=== Encoded scene words equal to visible numeric tokens ===")
    print(inv_hits if inv_hits else "NONE")
    results["encoded_word_matches_visible"] = inv_hits

    os.makedirs("analyze/out", exist_ok=True)
    with open("analyze/out/round4_tokens.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nsaved analyze/out/round4_tokens.json")


def visual():
    import base64
    import cv2

    out = {}
    print("=== Tweet attached image file-level triage ===")
    tb = open("analyze/out/tweet-image.jpg", "rb").read()
    eoi = tb.rfind(b"\xff\xd9")
    trailing = len(tb) - (eoi + 2) if eoi >= 0 else -1
    print(f"size={len(tb)} bytes, trailing bytes after EOI={trailing}")
    out["tweet_image"] = {"size": len(tb), "trailing_bytes": trailing,
                          "dimensions": "1428x628",
                          "ocr_vlm": "wallet UI: TOTAL VALUE $100.00 / USD Coin $1.00 / 100 USDC"}

    img = cv2.imread("puzzle.jpg")
    H, W = img.shape[:2]

    print("\n=== Targeted OCR whitelist sweeps for the 5 cipher families ===")
    import easyocr
    reader = easyocr.Reader(["en"], gpu=False)
    crops = {
        "full": (0, 0, W, H),
        "pink_note": (60, 490, 165, 580),
        "cabinet_note": (915, 690, 1010, 765),
        "yellow_note": (1130, 305, 1225, 385),
        "monitor": (700, 80, 1160, 470),
    }
    ocr_res = {}
    for name, (x0, y0, x1, y1) in crops.items():
        c = img[y0:y1, x0:x1]
        c = cv2.resize(c, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        p = f"analyze/out/r4_{name}.png"
        cv2.imwrite(p, c)
        txt = reader.readtext(p, detail=0, min_size=5, text_threshold=0.3, low_text=0.2)
        ocr_res[name] = txt
        print(f"{name:14s} -> {txt}")
    out["ocr_crops"] = ocr_res

    def call(model, prompt, b64, max_tokens=120):
        body = json.dumps({
            "model": model, "prompt": prompt, "images": [b64], "stream": False,
            "options": {"temperature": 0, "num_predict": max_tokens},
        }).encode()
        req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
                                     data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read())["response"].strip()

    def b64_crop(im, x0, y0, x1, y1, target=480):
        c = im[y0:y1, x0:x1]
        c = cv2.resize(c, (target, target), interpolation=cv2.INTER_CUBIC)
        ok, buf = cv2.imencode(".png", c)
        return base64.b64encode(buf.tobytes()).decode()

    cipher_q = ("Is there any encoded cipher text of these five types visible here: "
                "8-bit binary (0/1 groups), Morse dots and dashes, Braille dot cells, "
                "hyphen-separated numbers like 18-5-1-4, or slash-separated multi-tap "
                "digit groups like 8 44 444? Reply with the exact text you see, or ONLY NONE.")
    probes = [("full", img, 0, 0, W, H),
              ("pink_note", img, 60, 490, 165, 580),
              ("cabinet_note", img, 915, 690, 1010, 765),
              ("yellow_note", img, 1130, 305, 1225, 385),
              ("monitor", img, 700, 80, 1160, 470)]
    vlm_res = {}
    print("\n=== VLM cipher-family presence probes ===")
    for name, im, x0, y0, x1, y1 in probes:
        b64 = b64_crop(im, x0, y0, x1, y1)
        vlm_res[name] = {}
        for m in ["qwen2.5vl:3b", "gemma3:4b"]:
            try:
                ans = call(m, cipher_q, b64)
            except Exception as e:
                ans = f"ERROR: {type(e).__name__}: {e}"
            vlm_res[name][m] = ans
            print(f"{name:14s} {m:15s} -> {ans}", flush=True)
    out["vlm_cipher_probes"] = vlm_res

    with open("analyze/out/round4_visual.json", "w") as f:
        json.dump(out, f, indent=2)
    print("\nsaved analyze/out/round4_visual.json")


def verify():
    paths = [
        "m/44'/501'/0'/0'", "m/44'/501'/0'", "m/44'/501'/0'/0",
        "m/44'/501'", "m/44'/501'/0'/1'", "m/44'/501'/0'/1",
        "m/44'/501'/1'/0'", "m/44'/501'/0'/0'/0'", "m/44'/501'/0'/0'/0",
    ]
    by_initial = {}
    for w in WORDLIST:
        by_initial.setdefault(w[0], []).append(w)

    # Family A: decode the tweet's 5 interleaved ciphers, then take 12-word windows
    # of BIP39 words from the plaintext (the only ciphertext in this hint).
    raw = open("data/tweet-hint.md").read()
    block = re.search(r"```\n(.*?)\n```", raw, re.S).group(1)
    tokens = [t.strip() for line in block.strip().splitlines() for t in line.split("/") if t.strip()]
    decoded_tokens = [next(iter(classify(t).values())) for t in tokens]
    tweet_words = re.findall(r"[A-Za-z]+", " ".join(decoded_tokens))
    bip_words = [w.lower() for w in tweet_words if w.lower() in WORDLIST]
    fam_a = set()
    for seq in (bip_words, bip_words[::-1]):
        for i in range(len(seq) - 11):
            fam_a.add(" ".join(seq[i:i + 12]))
    # 12-token sliding windows from the 5-family token stream (5 cipher phase offsets).
    for start in range(5):
        for i in range(len(decoded_tokens) - 11):
            chunk = re.findall(r"[A-Za-z]+", " ".join(decoded_tokens[i + start:i + start + 12]))
            if len(chunk) == 12 and all(w.lower() in WORDLIST for w in chunk):
                fam_a.add(" ".join(w.lower() for w in chunk))

    # Family B: A1Z26 mapping of badge numbers 1..12 -> first letters a..l.
    # B1 = first BIP39 word per letter, ascending and descending.
    first_per_letter = [by_initial[chr(97 + i)][0] for i in range(12)]
    fam_b = {" ".join(first_per_letter), " ".join(first_per_letter[::-1])}
    # B2 = round-2 rule-R anchored words at their badge positions, with the 4
    # missing slots (7,8,10,11) filled by A1Z26-initial BIP39 words.
    rule_r = {1: "parrot", 2: "coin", 3: "guitar", 4: "panda", 5: "book",
              6: "tower", 9: "sock", 12: "trophy"}
    for include_coin2 in (False, True):
        fixed = dict(rule_r)
        if not include_coin2:
            fixed.pop(2)
        missing = [n for n in range(1, 13) if n not in fixed]
        choices = {n: by_initial.get(chr(96 + n), []) for n in missing}
        print(f"rule-R A1Z26 fill: include_coin2={include_coin2} missing={missing} "
              f"initial_choices={{ {', '.join(str(n) + ':' + chr(96+n) + '=' + str(len(v)) for n, v in choices.items())} }}")
        # All of a..l have BIP39 words (20 starting with 'j'), so B2 is complete.
        if all(choices[n] for n in missing):
            slots = [fixed[n] if n in fixed else choices[n][0] for n in range(1, 13)]
            fam_b.add(" ".join(slots))
            fam_b.add(" ".join(slots[::-1]))

    phrases = sorted(fam_a | fam_b)
    print(f"\n=== Candidate verification (empty passphrase first) ===")
    print(f"family A (tweet BIP39 windows): {len(fam_a)} unique phrases")
    print(f"family B (A1Z26 initials/rule-R): {len(fam_b)} unique phrases")
    print(f"total unique phrases: {len(phrases)}")
    results = {"family_a_count": len(fam_a), "family_b_count": len(fam_b),
               "phrases": [], "match": False}
    for ph in phrases:
        ok, pk = check(ph, "")
        results["phrases"].append({"phrase": ph, "pubkey": pk, "match": ok})
        print(f"  {ph} -> {pk} {'MATCH' if ok else 'MISMATCH'}")
        if ok:
            results["match"] = True
            print("EXACT TARGET MATCH:", ph)
            break
    if not results["match"]:
        # Small bounded path check on the same phrase set.
        extra = 0
        for ph in phrases:
            for p in paths[1:]:
                ok, pk = check(ph, "", p)
                extra += 1
                if ok:
                    results["match"] = True
                    print("EXACT TARGET MATCH (path", p, "):", ph)
                    break
            if results["match"]:
                break
        print(f"additional path derivations: {extra}, match={results['match']}")
        results["extra_path_derivations"] = extra
    os.makedirs("analyze/out", exist_ok=True)
    with open("analyze/out/round4_verify.json", "w") as f:
        json.dump(results, f, indent=2)
    print("saved analyze/out/round4_verify.json")
    return results["match"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    cmd = sys.argv[1]
    if cmd == "selftest":
        sys.exit(0 if selftest() else 1)
    if cmd == "tokens":
        tokens()
        sys.exit(0)
    if cmd == "visual":
        visual()
        sys.exit(0)
    if cmd == "verify":
        verify()
        sys.exit(0)
    print("unknown command", cmd)
    sys.exit(2)
