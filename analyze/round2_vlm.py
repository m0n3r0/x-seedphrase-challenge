#!/usr/bin/env python3
"""Round 2: constrained <=6-candidate VLM probes on two local models.

Usage: python3 analyze/round2_vlm.py [--group objects|markers|tile|rule|all] [--out analyze/out]
"""
import argparse
import base64
import json
import os
import urllib.request
import cv2

URL = "http://127.0.0.1:11434/api/generate"

DISPUTED_2 = (675, 933)
EXTRAS = [(506, 546), (505, 506), (423, 716), (257, 124), (1145, 450)]

# All candidate lists are <=6 items.
OBJECT_PROBES = {
    "1_parrot": ((1161, 448), "The white circular '1' marker is near an object. Which BIP39 word best names it? Choose ONE: parrot, bird, frame, cactus, hat, art. Reply with ONLY the word."),
    "3_guitar": ((281, 593), "The white circular '3' marker is near an object. Which BIP39 word best names it? Choose ONE: guitar, music, drum, horn, toy, animal. Reply with ONLY the word."),
    "4_panda": ((46, 655), "The white circular '4' marker is near an object. Which BIP39 word best names it? Choose ONE: panda, cat, animal, toy, pillow, glove. Reply with ONLY the word."),
    "5_bip39": ((1223, 769), "The white circular '5' marker is near an object. Which BIP39 word best names it? Choose ONE: book, fruit, paper, lemon, banana, cup. Reply with ONLY the word."),
    "6_machine": ((516, 686), "The white circular '6' marker is near an object. Which BIP39 word best names it? Choose ONE: machine, tower, cable, scissors, desk, monitor. Reply with ONLY the word."),
    "9_sock": ((1067, 943), "The white circular '9' marker is near an object. Which BIP39 word best names it? Choose ONE: sock, shoe, duck, cactus, foot, glove. Reply with ONLY the word."),
    "12_trophy": ((156, 817), "The white circular '12' marker is near an object. Which BIP39 word best names it? Choose ONE: trophy, cup, medal, gold, prize, toy. Reply with ONLY the word."),
    "2_coin": ((675, 933), "The small '2' marker is on or near an object. Which BIP39 word best names it? Choose ONE: coin, medal, gold, cash, hat, cup. Reply with ONLY the word."),
    "5_literal": ((1223, 769), "What is the main object immediately beside the white circular '5' marker? Choose ONE: pineapple, book, plant, airplane, cup, NONE. Reply with ONLY the word."),
    "5_context": ((1223, 769), "Which object is the '5' marker actually labeling: the pineapple or the book? Choose ONE: pineapple, book, neither, unclear. Reply with ONLY the word."),
    "4_panda2": ((46, 655), "The white circular '4' marker is near a black-and-white animal. Which BIP39 word names it? Choose ONE: panda, cat, animal, toy, glove, cactus. Reply with ONLY the word."),
    "1_parrot2": ((1161, 448), "The white circular '1' marker sits on a framed picture near a bird. Which BIP39 word names the bird? Choose ONE: parrot, bird, cactus, frame, art, hat. Reply with ONLY the word."),
}

# Wordlist-constrained category/substring rule probes for non-BIP39 object names.
RULE_PROBES = {
    "rule_pineapple": ((1223, 769), "A pineapple is not in the BIP39 wordlist. Which BIP39 category word best names a pineapple? Choose ONE: fruit, book, lemon, banana, food, plant. Reply with ONLY the word."),
    "rule_computer": ((516, 686), "A computer tower is not in the BIP39 wordlist. Which BIP39 word best names it? Choose ONE: tower, machine, cable, monitor, desk, box. Reply with ONLY the word."),
    "rule_sneaker": ((1067, 943), "A sneaker is not in the BIP39 wordlist. Which BIP39 word best names it? Choose ONE: shoe, sock, foot, glove, hat, cloth. Reply with ONLY the word."),
    "rule_feather": ((1067, 943), "A feather is not in the BIP39 wordlist. Which BIP39 word best names it? Choose ONE: wing, bird, pen, paper, hat, cloth. Reply with ONLY the word."),
    "rule_plant": ((281, 593), "A potted plant is not in the BIP39 wordlist. Which BIP39 word best names it? Choose ONE: cactus, tree, flower, leaf, wood, fruit. Reply with ONLY the word."),
    "rule_bottle": ((675, 933), "A bottle is not in the BIP39 wordlist. Which BIP39 word best names it? Choose ONE: cup, glass, jar, tube, cash, hat. Reply with ONLY the word."),
}

def call(model, prompt, b64, max_tokens=20):
    body = json.dumps({
        "model": model, "prompt": prompt, "images": [b64], "stream": False,
        "options": {"temperature": 0, "num_predict": max_tokens},
    }).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())["response"].strip()

def crop_b64(img, cx: int, cy: int, half=80, target=320):
    R = min(half, cx, cy, img.shape[1] - 1 - cx, img.shape[0] - 1 - cy)
    c = img[cy - R:cy + R + 1, cx - R:cx + R + 1]
    c = cv2.resize(c, (target, target), interpolation=cv2.INTER_CUBIC)
    ok, buf = cv2.imencode(".png", c)
    return base64.b64encode(buf.tobytes()).decode()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="qwen2.5vl:3b,gemma3:4b")
    ap.add_argument("--out", default="analyze/out")
    ap.add_argument("--group", default="all", choices=["all", "objects", "tile", "markers", "rule"])
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    models = args.models.split(",")
    img = cv2.imread("puzzle.jpg")
    img1200 = cv2.imread("puzzle_1200.jpg")
    results = {}
    outpath = f"{args.out}/r2_vlm_probes.json"
    if os.path.exists(outpath) and args.group != "all":
        with open(outpath) as f:
            results = json.load(f)

    probes = []
    if args.group in ("all", "markers", "objects"):
        probes.append(("disputed_2_letter", img, *DISPUTED_2, 60,
                        "What is printed on the gold coin in the center of this crop? Choose ONE: A) digit 2  B) digit 12  C) no digit  D) digit 0. Reply with ONLY the letter."))
        probes.append(("disputed_2_digit", img, *DISPUTED_2, 60,
                        "Is there a white digit printed on the gold coin at the center? Reply with ONLY the digit or NONE."))
    if args.group in ("all", "markers"):
        for i, (x, y) in enumerate(EXTRAS):
            probes.append((f"extra_{i}_{x}_{y}", img, x, y, 60,
                           "Is there a white circular number badge with a printed digit in the center? Reply with ONLY the digit or NONE."))
    if args.group in ("all", "tile"):
        for fname, im in [("puzzle", img), ("puzzle_1200", img1200)]:
            H, W = im.shape[:2]
            for ty in range(4):
                for tx in range(4):
                    cx, cy = int((tx + 0.5) * W / 4), int((ty + 0.5) * H / 4)
                    probes.append((f"tile_{fname}_{ty}_{tx}", im, cx, cy, 160,
                                   "List any white circular number badges visible in this tile as digits separated by commas; if none, reply ONLY NONE."))
    if args.group in ("all", "objects"):
        for name, ((x, y), prompt) in OBJECT_PROBES.items():
            probes.append((name, img, x, y, 80, prompt))
    if args.group in ("all", "rule"):
        for name, ((x, y), prompt) in RULE_PROBES.items():
            probes.append((name, img, x, y, 80, prompt))

    for name, im, x, y, half, prompt in probes:
        b64 = crop_b64(im, x, y, half)
        results[name] = {}
        for m in models:
            try:
                ans = call(m, prompt, b64)
            except Exception as e:
                ans = f"ERROR: {type(e).__name__}: {e}"
            results[name][m] = ans
            print(f"{name:26s} {m:15s} -> {ans}", flush=True)
    with open(outpath, "w") as f:
        json.dump(results, f, indent=2)
    print("saved", outpath)

if __name__ == "__main__":
    main()
