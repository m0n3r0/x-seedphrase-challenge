# Round 6 (Stage 0) — External/On-Chain Recon, Compositing Forensics & Disjoint Stage-1 Paradigm Specs

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
Status: **unsolved (Stage 0 + Stage 1 complete — `4,924,128` zero-repeat derivations across 42 Solana modes & 19 passphrases -> 0 exact matches)**. `todos.md` item `#1` remains `[ ]`; no secrets recovered or committed; `sweep.sh` not executed.

---

## 1. External & On-Chain Recon (Read-Only)

### 1.1 Solana Mainnet RPC Audit (`https://api.mainnet-beta.solana.com`)
- **Current balances (STILL UNCLAIMED — zero outgoing transactions):**
  - **SOL:** `20,789,251` lamports (`0.020789251 SOL`, up from `0.01397 SOL` in `README.md` due to later small SOL top-ups).
  - **USDC (`EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`, ATA `HZaEAASUregN5yATkr7Rtn3h49WLMTM2NZRJwEvDHnVY`):** `100,001,311` base units = **`100.001311 USDC`**.
  - **Token-2022 dust accounts (2 unsolicited transfers):** `EsFhxXxbuvWbNUVbhmdXkCfVXV9n69ULfrHVBmiPCMmE` (`67`) and `7ypCq2CJ4fnbtS3z2B1W1UT2he5E3u7Md6Gy1ri7uGrQ` (`0` net).
- **Transaction history (`13` signatures, all incoming, zero memos):**
  - **Initial prize funding tx:** `jXBRFJJjH2kgtWkka3LpYPRs5qU3NP3DjRd3vrtT6rqduCjpjpUCzKYQtzimHVY3EPRAaYfz81yE2rDSZbN2a1i` (`2026-12-31T13:15:36Z`, slot `488206836`) — funder **`JfbazYjSvt6ZP1pGzPQjicemzpq4r6khwmFAGnq41Eb`** created the USDC ATA and transferred `100.000000 USDC`.
  - **Subsequent incoming txs (`12`):** `0.001111 USDC` address-poisoning dust (`JfbaskoAtg...`), `0.003197 SOL` + `0.001414 SOL` + `0.004426 SOL` + `0.004929 SOL` SOL top-ups + `0.0001 USDC` / `1000 lamport` dust transfers + 2 Token-2022 dust airdrops + newest signature `5WPL9seZ...` (`2026-12-31T21:01:42Z`, RPC `getTransaction` returned `null` on public mainnet-beta).
- **Prior round discovery (via funder `JfbazYjSvt6ZP1pGzPQjicemzpq4r6khwmFAGnq41Eb`):**
  - Two hours prior (`2026-12-31T11:06:57Z` & `11:13:03Z`), the same funder sent `0.1 SOL` to **`2bdMuaNzZ17weJ3n5y8i88mo5CGsvXaBBEfn3pmc43PY`** (Round 1 challenge wallet).
  - That wallet was swept to **`0.0 SOL`** at `2026-12-31T11:21:26Z` — just **8 minutes** after funding — explaining `@inno_sol`'s statement `"this round is harder than the previous one. i hope ai doesn't crack it easily."`
- **Author wallet/passphrase context (from public syndication timeline):**
  - `@inno_sol` repeatedly identifies **`@jup_mobile`** (Jupiter Mobile — standard BIP39 SLIP-0010 `m/44'/501'/0'/0'` / `m/44'/501'/0'`) as his favorite Solana wallet (Nov 2025 tweets `1988245776397455828`, `1988670619316285641`).
  - A pinned/recent security post (`2132499342300676369`, `2026-12-14`) explicitly recommends BIP39 passphrases ("25th word"). Even though `README.md` notes "No passphrase", Stage 1 Tier 2 retains image/video passphrases on high-conviction Round-6 anchors.

### 1.2 Public X / Web Recon — Complete 4-Tweet Official Challenge Chain (`api.fxtwitter.com`)
Walking the `quote` chain backward from the known Round-4 giveaway tweet (`2138729170863837554`) via `https://api.fxtwitter.com/inno_sol/status/<id>` recovered **all four official tweets** in the challenge (previously unknown to Rounds 1–5!):

| # | Tweet ID & UTC Time | Summary / Verbatim Text | Attached Media & Key Findings |
|---|---|---|---|
| **1** | `2138659516455743592` (`2026-12-31 15:32:17Z`) | Original challenge tweet (`"there is 12 words in this image that unlock a solana seedphrase ... public key: 6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV"`) | `Ha4LfTgaYAAhrBx.jpg?name=orig` (`1280x1280`): **SHA256 `b71f625c3b247d7bab46b252e2b991e5ff472360b909e4bde3dbb5c878e78eb2` — byte-for-byte identical to repo `puzzle.jpg`.** |
| **2** | `2138682599203639712` (`2026-12-31 17:04:01Z`, quotes #1) | **Hint #1:** `"no one found the seed phrase yet this time. ... remember human brain > ai / here are 4 words. and two new hints. / good luck, human."` | **(a) `Ha4gZtIXkAAz0Mn.jpg?name=orig` (`2048x2048`):** Higher-res render of `puzzle.jpg` with **EXACTLY 4 red-circled, red-labeled confirmed BIP39 words** (pixel diff vs `puzzle.jpg` confirms zero other content changes): **`ARMY`** `(0..191, 890..1089)`, **`MENU`** `(182..358, 1033..1258)`, **`SENIOR`** `(323..646, 876..1098)`, **`HORN`** `(870..1059, 1107..1265)`.<br>**(b) 9.06s 1080p CCTV video (`CAM 02`, `31-12-2026 15:12:04..12`, `fZdJXoKtF5CDgfdL.mp4`):** 20 min before Tweet #1, a **green Alien (`alien`)** crawls from under the desk, tiptoes across the room, and **steals a terrestrial Globe (`globe`)** from the bookshelf! (Explaining why neither alien nor globe appears in `puzzle.jpg`.) |
| **3** | `2138698716211257439` (`2026-12-31 18:08:03Z`, quotes #2) | **Final Hint:** `"ok final hint / everything you need to unlock the wallet with 100 USDC is here / good luck and remember: use your humain brain! / see you next year 👋"` | **59.0s 1080p animated video (`H0VkB2cHjIxNcHpl.mp4`)** — Detective Panda investigates the room across 6 scenes (itemized in §1.3 below), featuring a **14-card Evidence Corkboard** containing all 4 Hint-1 words (`senior, horn, army, menu`) + `duck, alien, globe, cactus, key, trophy, skate, sombrero, pineapple, cocktail shaker`, a Police Lineup, a Speakeasy Restaurant, a Rooftop Chase, and a phone highlighting **`Follow`** + `"It's going to be hard, but i'll be okay."` |
| **4** | `2138729170863837554` (`2026-12-31 20:09:04Z`, quotes #3) | 5-cipher giveaway pivot (`"No one claimed the 100 USDC, so let's make it a simple giveaway..."`) | `Ha5KsIAagAABKKg.jpg` (`1428x628`, already audited in Round 4 `data/round4-tweet-hint.md`: $100 USDC balance proof). |

**Critical post-mortem on why Rounds 1–5 (`36.1M` total derivations) had 0% chance of matching:**
- **`senior`** and **`menu`** are **author-confirmed words in the seed phrase** (Tweet #2), yet **neither word existed in ANY Phase-5, Round-3, Round-4, or Round-5 pool!** Round 5's `8x8` (`160x160`) grid sliced the elderly man (`senior`) across 4 tiles (`r5_c2/c3`, `r6_c2/c3`) so he was missed completely, and misclassified the standing folded paper `menu` as a `"cardboard meal box"`.
- **`army`** was only tried as a low-rank slot-10 alt in R4 (never alongside `menu`, `senior`, `horn`), and **`horn`** was buried in Tier 2.

### 1.3 Complete Frame-by-Frame Audit of Final Hint Video (`2138698716211257439`, 1080p)
Inspected via Hermes-native `video_analyze_tool` + 1080p keyframe & quadrant crops (`vision_analyze_tool`, `google/gemini-3.6-flash` via Nous; all media stored outside git in gitignored `analyze/out/r6/`):

1. **Scene 1 (`00:00–00:10`, Clean Room & Duck):** Clean base room (**no** white badges, **no** sticky-note text, **no** 4 crypto coins, **no** elderly man; wall clock `10:10`). Detective Panda follows green three-toed footprints with a magnifying glass to an angry yellow **Rubber Duck (`duck`)**.
2. **Scene 2 (`00:10–00:20`, Evidence Corkboard — 14 Polaroid Cards + Red Number Tags):**
   Verified across full 1080p frames (`s_11, s_12, s_15, s_19, s_20`) and 6 native 1080p quadrant crops (`s11_TL/TR/BL/BR`, `s14_BL/BR`, `k_004/039`):

   | Row / Col | Polaroid Object | Red Tag | Pushpin | In `puzzle.jpg`? | Confirmed / Primary BIP39 |
   |---|---|---|---|---|---|
   | Top 1 | Gold Trophy | **`2`** | Blue | Yes (Badge `12`) | `trophy` (`cup`, `prize`) |
   | Top 2 | Brass Bulb Horn | **`5`** | Yellow | Yes (Hint 1) | **`horn`** *(confirmed)* |
   | Top 3 | Yellow Rubber Duck | **`3`** | Red | Yes (`start with the duck`) | **`duck`** *(confirmed clue)* |
   | Top 4 | Green Toy Army Men | **`7`** | Blue | Yes (Hint 1) | **`army`** *(confirmed)* |
   | Top 5 | Potted Cactus | **`11`** | Yellow | Yes | `cactus` |
   | Top 6 | Fork & Knife on Napkin | **`9`** | Red | Yes (Hint 1) | **`menu`** *(confirmed)* |
   | Top 7 | Whole Pineapple | **`8`** | Green | Yes (by Badge `5`) | *non-BIP39* (`fruit`, `apple`, `sweet`, `yellow`) |
   | Bot 1 | Gold + Silver Keys on Ring | *(occluded by Panda -> `6`?)* | Yellow | Yes | `key` (`lock`) |
   | Bot 2 | Green Alien Portrait | **`4`** | Green | Hint 1 CCTV video | `alien` |
   | Bot 3 | Black Skateboard | **`12`** | Blue | Yes | `skate` (`board`) |
   | Bot 4 | Sleeping Old Man (Hawaiian shirt) | **`1`** | Yellow | Yes (Hint 1) | **`senior`** *(confirmed)* |
   | Bot 5 | Mexican Sombrero | **`10`** | Green | Yes | *non-BIP39* (`hat`, `sun`, `festival`) |
   | Bot 6 | Desktop Terrestrial Globe | **`12`** *(dup `12`)* | Red | Hint 1 CCTV video | `globe` (`world`, `earth`, `planet`, `orbit`) |
   | Bot 7 | Cocktail Shaker spraying Rainbow | **`7`** *(dup `7`)* | Yellow | Video only | *non-BIP39* (`bubble`, `foam`, `mix`, `drink`, `color`, `magic`, `party`, `bar`, `soap`, `fox`) |

   **Key structural anomalies of the Corkboard:**
   - All 4 Hint-1 confirmed words appear on the corkboard with **odd tags** (`senior=1`, `horn=5`, `army=7`, `menu=9`), alongside `duck=3` and `cactus=11`.
   - None of `puzzle.jpg`'s badged objects (`parrot #1`, `leaf/guitar #3`, `panda #4`, `book #5`, `PC tower #6`, `sock #9`) appear as corkboard cards (Panda is the detective; Parrot only appears in Scene 3 Lineup), except `trophy` (badge `12` -> corkboard `2`) and adjacent `pineapple` (near badge `5` -> corkboard `8`).
   - Tags `7` (`army` + `shaker`) and `12` (`skate` + `globe`) appear **twice**, while `6` is missing/occluded behind Panda on `Keys` — creating an exact **14-card -> 12-word** resolution problem (`2` decoys/substitutions, notably non-BIP39 `pineapple` and `sombrero`/`shaker`).
3. **Scene 3 (`00:20–00:30`, Police Lineup):** 4 suspects on stage — **Orange Cat** (whistling innocently: `"not the cat"`), **Senior** blowing **Horn**, **Parrot** wearing black **sunglasses**, **Rubber Duck** — with **Toy Soldiers (`army`)** marching across the foreground and Detective Panda writing squiggles in a notepad. (13 blank height lines, zero numbers.)
4. **Scene 4 (`00:30–00:41`, Speakeasy Restaurant):** **Alien** (bowler hat + mustache) hides behind open **Menu** bearing a **blue water droplet (`drop`/`water`)** on the left cover and **crossed fork & knife** on the right cover; **Globe** on table covered by a **white cloth/napkin (`napkin`/`cover`/`cloth`/`hidden`)**; **Fox (`fox`)** bartender pours glowing **rainbow** liquid from a shaker that explodes into giant white **bubbles/foam (`bubble`/`foam`/`soap`/`mix`)**; **`inno`'s hooded avatar** sits in the back booth sipping tea.
5. **Scene 5 (`00:41–00:49`, Rooftop Chase):** Panda on **Skateboard (`skate`)** chases **Alien** in UFO holding **Globe**; items hanging/falling beneath UFO include **red boxing glove (`glove`)**, **yellow duck**, **pineapple**, **golden key (`key`)**, **red boot/shoe (`shoe`)**, **traffic cone (`traffic`)**, **pretzel/knot**; **Sombrero (`hat`)** falls onto Panda's head; **Cat** sits smugly on a brick chimney overlooking NYC / Empire State Building at **sunset (`sunset`/`city`/`roof`)**.
6. **Scene 6 (`00:49–00:59`, Smartphone X Profile):** Doubled blue banner `"It's going to be hard, but i'll be okay."`, `inno` (blue check + yellow `$`/`S` badge), `@inno_sol`, `"your solana quant"`, and a **glowing orange ring pulsing around the `Follow` button** for 5 seconds (`00:54–00:58`).

### 1.4 External Endpoint Status Log (Blocked / Partial Sources)
| Endpoint | HTTP / Outcome | Notes |
|---|---|---|
| `api.fxtwitter.com/inno_sol/status/<id>` | **200 OK** | Full metadata + media + quote-chain for all 4 Dec-31 challenge tweets. |
| `api.fxtwitter.com/inno_sol/status/<id>/replies` | 200 (parent only) | Public endpoint does not expose reply thread without X auth. |
| `api.fxtwitter.com/inno_sol` | 404 Not Found | User-profile route unsupported. |
| `api.vxtwitter.com` | 403 Forbidden | Cloudflare challenge. |
| `cdn.syndication.twimg.com/tweet-result` | 403 Forbidden | Auth/token gated. |
| `syndication.twitter.com/srv/timeline-profile/screen-name/inno_sol` | **200 OK (426 KB)** | Returned 101 tweets (pinned `2026-12-14` + `Oct–Nov 2025`; Dec 31 tweets & Round-1 tweet not included in syndication cache). |
| `t.me/s/inno_journal` | **200 OK (95 KB)** | 21 public posts up to Dec 29–31; no challenge links or hints. |
| `xcancel.com/inno_sol` | 451 Unavailable | Blocked. |
| `nitter.net/inno_sol` / `nitter.poast.org` | Empty shell / DNS error | 0 status IDs / NXDOMAIN. |
| `web.archive.org/cdx/search/cdx` | Timeout | Read timeout after 12s. |
| Public web search (DDG / Bing) | 202 captcha / noisy JP results | No indexed `@inno_sol` Round-1 tweet or reply threads. |

---

## 2. OpenCV Compositing Forensics (`analyze/round6_forensics.py`)

Tool: `analyze/round6_forensics.py` (deterministic OpenCV + NumPy on `puzzle.jpg`, `1280x1280`; heatmaps, ROI JSON catalog, and novel-anomaly crops written to gitignored `analyze/out/r6_forensics/`).

### 2.1 Methods & Key Separation Finding (Luma vs Chroma ELA)
- **RGB multi-quality ELA (`Q=95, 90, 85`):** Global means `0.569`, `0.806`, `0.903`. Raw RGB ELA spikes on bright saturated red/yellow/orange edges (string bulbs, sombrero, Hawaiian shirt, yellow note) due to JPEG 4:2:0 chroma subsampling.
- **Y-only (luma) ELA vs CrCb (chroma) ELA (`ELA_Y`, `ELA_C`, `Y/C`):** Decoupling luminance from 4:2:0 chroma cleanly isolates genuine crisp/composited overlays (`Y/C = 2.90–8.04` for badges) from saturated AI line art (`Y/C ≈ 0.8–1.2`).
- **Chroma-outlier maps:** Global median RGB `max-min = 32.0`, LAB chroma `12.17`, neutral fraction (`chroma <= 8`) `10.25%`.
- **High-pass median noise residual & 8x8 DCT grid-phase error (`PhEr`):** Global 8x8 block phase peaks at `x=3, y=3` (with secondary half-block peaks at `7`, matching `1280/2048 = 5/8` downscaling from the 2048px master). Pasted rectangular/typed elements break the local 8x8 phase (`PhEr = 4.00–6.00` vs `1.50–2.60` for native room art).

### 2.2 Complete Inventory of EVERY Post-Composited Layer in `puzzle.jpg`

| Layer / Region | BBox `(x, y, w, h)` | Forensic Signature (`ELA90 / ELAy / Y/C / ChRGB / Neut% / PhEr`) | Verdict (Cross-checked vs `s_03.png` clean room & 2048px `hint1_image_orig.jpg`) |
|---|---|---|---|
| **1. Seven White Badges `{1,3,4,5,6,9,12}`** | Known 32x32 centers | `1.20–1.37` / `1.07–1.23` / `2.90–8.04` / `0–3` / `75.6–98.0%` / `1.94–3.83` | **Post-composited pure-grayscale overlays** (all 7 in top 1.5% Y-only ELA; absent in `s_03.png`). |
| **2. Monitor X Profile Card** | `(493, 420, 294, 140)` | `1.32` / `0.64` / `0.82` / `9.0` / `49.3%` (`43.8%` pure white) / `2.54` | **Post-composited screenshot** onto blank monitor (blank black monitor in `s_03.png`). |
| **3. Pink Sticky Note (`"start with the duck"`)** | `(75, 498, 75, 72)` | `1.15` / `0.74` / `1.36` / `59.0` / `1.1%` / **`PhEr = 6.00`** (#1 ROI!) | **Post-composited digital vector-font overlay** (2048px confirms all 4 `'t'` glyphs pixel-identical + uniform flat fill + digital drop shadow; absent in `s_03.png`; top-1.5% Y-only ELA peaks at `(97,527)` & `(122,524)`). |
| **4. Green Sticky Note (`"not the cat"`)** | `(925, 700, 70, 58)` | `0.94` / `0.64` / `1.66` / `44.0` / `14.1%` / **`PhEr = 4.75`** | **Post-composited digital vector-font overlay** (all 3 `'t'` glyphs pixel-identical; uniform `#98D2C0` fill + drop shadow; absent in `s_03.png`). |
| **5. Yellow Sticky Note (`"1 + 7 = 8"`)** | `(1138, 312, 74, 64)` | **`1.51`** / `0.67` / `0.68` / **`127.0`** / `0.5%` / **`PhEr = 4.00`** | **Post-composited digital graphic/note** (clean vector strokes, flat uniform fill, high-chroma + ELA/grad outlier at `(1160,343)` & `(1184,346)`; absent in `s_03.png`). |
| **6. Four Floor Crypto Coins (`SOL`, `ZEC`, `BTC`, `HYPE`)** | `SOL (410,795)`, `ZEC (645,903)`, `BTC (618,1052)`, `HYPE (662,1205)` | `BTC`: **#1 non-badge Y-only ELA peak (`max=2.582`)** & **#1 RGB ELA peak (`max=5.672`)**; `ZEC`: **#2 RGB ELA (`max=4.678`)** & top-1.5% Y-only (`max=1.743`); `SOL`: highest ROI RGB ELA (`1.62`, `ELAc=1.02`); `HYPE`: flat (`0.58`/`0.37`) | **Inpainted/added crypto-brand easter eggs** (all 4 absent from `s_03.png` clean room; 2048px confirms 4th cyan double-lobed icon at `(694,1237)` is the **Hyperliquid (`HYPE`)** logo; SOL/ZEC/BTC/HYPE — zero hidden digits or markers). |
| **7. Two Blank Yellow Sticky Notes** | `(108,425)` & `(515,575)` | `PhEr = 3.96` & `4.80`; `ELA_Y = 0.42` & `0.64` | Decorative blank notes (present in `s_03.png`; high `PhEr` purely from sharp straight paper edges; confirmed negative in Round 5). |
| **8. Confirmed Native Scene Art (Audited False Positives)** | `SENIOR (360,890)`, `MENU (210,1055)`, `HORN (890,1125)`, `ARMY (10,895)`, `disco ball (705,1070)`, `PC tower (460,665)`, `confetti (831,1133)` | `SENIOR`: `ELAy=0.75, PhEr=1.99`; `MENU`: `ELAy=0.62, PhEr=3.48`; `HORN`: `ELAy=0.55, PhEr=2.50`; `ARMY`: `ELAy=0.78, PhEr=2.23`; `disco ball`: `Neut%=74.6%, Y/C=6.10` (silver monochrome tiles) | **Native AI-illustrated room art** (visually audited via novel-anomaly crops at 1280px & 2048px: disco ball, game controller, skateboard, scissors, panda paw, horn bulb, and blue confetti + tiny sparkles near `(831,1133)` contain **zero** hidden pasted badges, icons, or microtext). |

**Forensics conclusion:** Beyond the 7 white circular badges `{1,3,4,5,6,9,12}` and the monitor X profile card, **only the 3 text sticky notes (`start with the duck`, `not the cat`, `1 + 7 = 8`) and the 4 floor crypto tokens (`SOL, ZEC, BTC, HYPE`)** show post-compositing/addition signatures relative to the clean base room. **No hidden 8th badge, pasted icon, or concealed overlay exists anywhere in `puzzle.jpg`.**

---

## 3. Stage-0 Bounded Sanity Probes (Empirical Negative Baselines — Do Not Repeat in Stage 1)

Before finalizing Stage-1 specs, two rapid bounded checksum-accelerated probes were executed against `analyze/round5_verify.py` (`ALL_MODES` = 21 Solana derivation modes, `passphrase=""`):

| Probe | Mechanism Tested | Raw Screened | Checksum-Valid | Derivations | Time | Result |
|---|---|---|---|---|---|---|
| `r6_s0_cork_direct` | Corkboard tags `1..12` directly (`1:senior, 2:trophy/cup/prize, 3:duck, 4:alien, 5:horn, 6:key, 7:army/shaker, 8:fruit/apple/..., 9:menu, 10:hat/sun/..., 11:cactus, 12:skate/globe/...`) across 9 fixed orders (`asc, rot_duck3, step7_1, step7_3, step5_3, step5_1, rev, duck_rev, row_order`) + exact 1-slot 2048-word completion on 6 core variants | `157,449` | `57,752` | `1,212,792` | `26.8s` | **0 matches** |
| `r6_s0_hint1_badges` | 7 `puzzle.jpg` badges (top-2 alts + 35 PC words on badge 6) + Hint-1 `{army,menu,senior,horn}` + `duck` permuted into `{2,7,8,10,11}` (direct + cyclic duck-start), R1a (`w1=duck`, badge `1->8`, `4!=24`), and R3 (`-7 mod 12`) across 4 orders | `1,027,584` | `58,657` | `1,231,797` | `26.8s` | **0 matches** |

**What these two quick negative probes teach Stage 1:**
1. Simply plugging `army, menu, senior, horn` into `puzzle.jpg`'s 5 missing badge slots `{2,7,8,10,11}` alongside the old literal badge words does **not** solve it.
2. Simply reading the Corkboard's red tags `1..12` while keeping non-BIP39 `pineapple` (`8`) and `sombrero` (`10`) in fixed slots does **not** solve it.
3. Stage 1 must therefore target **genuinely new, disjoint paradigms** built on our official-tweet discoveries + non-literal encodings + alt derivations + passphrases.

---

## 4. Disjoint Stage-1 Verification Specifications (`analyze/round6_verify.py`)

### 4.1 Zero-Repeat & Two-Tier Checksum-Accelerated Architecture
- **Strict disjointness:**
  - Do **NOT** repeat Phase 5, Round 3, Round 4, Round 5 §7 (`data/round5-visual-audit.md §7`), or the two Stage-0 probes above (`r6_s0_cork_direct`, `r6_s0_hint1_badges`).
  - Maintain a global `seen_entropies: set[bytes]` of 16-byte BIP39 entropies across all Round-6 families; every candidate passes `entropy_if_valid_12(idxs)` (`~690k/s/core`, rejecting `93.75%` in `<1.5 µs`) **before** any PBKDF2/Ed25519 call.
- **Two-Tier Execution Engine (fits cleanly inside `< 280s` on 8–10 cores using `multiprocessing.get_context("fork")`):**
  - **Tier 1 (Broad Fast Sweep — ~4x faster than Round 5):** For every unique checksum-valid phrase across Families `R6-A..R6-G`, run 1 PBKDF2 (`passphrase=""`) + **4 primary modes** (`m/44'/501'/0'/0'`, `m/44'/501'/0'`, `m/44'/501'`, `raw:seed[:32]`). Throughput: **~40k–55k valid phrases/s (~650k–880k raw candidates/s)** on 10 cores — enabling **15M–30M raw candidates** in ~90–140s!
  - **Tier 2 (Deep Alt-Derivation & Passphrase Sweep):** On the highest-conviction ~30k–60k checksum-valid phrases (Corkboard `R6-A` core, Hint-1+Banner `R6-E` core, and compact `R6-B/C/D/G` leaders), run **all 21 NEW Round-6 Alternative Derivation Modes** (§4.3 below, **0 overlap** with Round 5's 21 modes) + Round 5's remaining 17 modes (42 total modes), AND on the top ~10k–15k phrases test the **19 image/video passphrases** (§4.3) on primary `m/44'/501'/0'/0'` + `m/44'/501'/0'`.

### 4.2 Disjoint Stage-1 Candidate Families (All Words Verified in BIP39 English Wordlist)

#### Family `R6-A` — Corkboard 14-Choose-12 Resolutions, Video-Story Order & `1+7=8` Corkboard Rules *(Highest Priority)*
- **Core observation:** The Evidence Corkboard has **14 cards**, of which **11** have exact literal BIP39 names (`senior, trophy, duck, alien, horn, key, army, menu, cactus, skate, globe`) and **3** are non-BIP39 (`pineapple [8]`, `sombrero [10]`, `cocktail shaker [7]`), with **two duplicate numbers** (`7`: `army` + `shaker`; `12`: `skate` + `globe`) and `6` hidden on `key`.
- **Disjoint sub-families (not tested in `r6_s0_cork_direct`):**
  1. **A1 — Drop-2-Non-BIP39 12-word resolutions:**
     - **A1a (drop `pineapple` & `sombrero`, keep BOTH `7`s & BOTH `12`s):** 11 fixed exact BIP39 words `{senior, trophy, duck, alien, horn, key, army, menu, cactus, skate, globe}` + 12th word from Video Scene-4 Shaker/Restaurant pool (`bubble, foam, mix, drink, color, magic, party, bar, soap, fox, liquid, drop, water, napkin, cover, cloth, follow, hard, okay`) — assign the 2 extra cards (`globe` & `shaker`) into the vacated slots `{8, 10}` (both assignments) AND test all `12` slots with `complete_slot_indices` (all 2048 BIP39 words) on the 11-word corkboard orders (`asc`, `rot_duck3`, `step7_1`, `step7_3`, `step5_3`, `top-then-bot`, `bot-then-top`, `red-string-walk`).
     - **A1b (drop `pineapple` & `shaker`, keep `sombrero->hat` + BOTH `12`s `skate` & `globe`):** place `globe`/`world`/`earth`/`planet` into slot `8` (vacated because Alien ate/replaced pineapple, or `1+7=8` slot!) while keeping `skate` at `12` (and vice versa).
     - **A1c (replace `trophy` with `follow`/`hard`/`okay`/`panda`/`parrot`):** test dropping any 2 of `{trophy, pineapple, sombrero, shaker, alien, globe}` and refilling from Scene 3–6 words (`parrot, panda, glove, shoe, traffic, sunset, city, roof, follow, hard, okay, fox, bubble, foam, drop, water, napkin`).
  2. **A2 — Corkboard `1 + 7 = 8` arithmetic & slot-merge rules:**
     - `idx(w8) = (idx(w1) + idx(w7) + off) % 2048` (`off ∈ {0, 1}`) on Corkboard slots (`senior+army -> soul/sound`, `duck+army -> exist/exit`, `duck+menu -> solve/someone`, plus all pairs from `{duck, senior, start}` x `{army, horn, menu, key, cactus, alien, globe, bubble, mix, follow}`).
     - Corkboard swap/shift rules: shift all 12 corkboard numbers by `+7` / `-7` mod 12; or `w1=duck` + relocate `senior(1)->8` (replacing non-BIP39 `pineapple` at slot `8`!! — **never tested!**); or `w1=duck` + relocate `duck(3)` & swap `1<->3`.
  3. **A3 — Video-Scene Chronology & Story Orders:**
     - Strict scene-appearance order across `hint1_video` + `final_hint_1080p.mp4`: `[duck, ...]` with Scene 1 (`duck, panda, trophy`), Scene 3 (`senior, horn, parrot, army`), Scene 4 (`alien, menu, drop/water, globe, napkin/cover, fox, bubble/foam/mix`), Scene 5 (`skate, glove, shoe, key, traffic, hat, sunset/city`), Scene 6 (`hard, okay, follow`), plus `11->12th` unrestricted BIP39 completion (`O(128)` per prefix).
- **Budget:** ~`3.5M` raw -> ~`220k` valid (Tier 1: ~5s; Top `15k` core -> Tier 2).

#### Family `R6-B` — Count-Encoded Slots `{2, 7, 8, 10, 11}` & Duplicate-Word Hypotheses
- **Rationale:** `puzzle.jpg` has badges `{1, 3, 4, 5, 6, 9, 12}` and omits `{2, 7, 8, 10, 11}`. Repeated objects in `puzzle.jpg` naturally supply count-keyed words, and BIP39 allows duplicate words (explicitly excluded/unexplored in prior pools).
- **Verified count-slot pools (all BIP39):**
  - **Slot `2` (objects occurring 2x):** `duck, clock, dice, key, cactus, wine, hat, coffee, cup, shoe, two, pair, double, twin` (14)
  - **Slot `7` (7 badges / corkboard-7 / literal):** `seven, army, number, circle, note, book, color, mix, bubble, foam` (10)
  - **Slot `8` (`1+7=8` / lower die sum 8 / literal):** `eight, dice, token, fruit, parrot, senior, menu, horn, alien, globe` (10)
  - **Slot `10` (10 green toy soldiers = `army`! / 10 string bulbs / 10:10 wall clock / literal):** `army, soldier, bulb, light, clock, ten, hat, lamp, party` (9)
  - **Slot `11` (upper die sum 11 / corkboard-11 / bookshelf items):** `dice, cactus, book, key, horn, menu, senior, skate` (8)
- **Sub-families:**
  - **B1 (Count-mapped `{2,7,8,10,11}` + confirmed `{army,menu,senior,horn}` + badge anchors):** Combine the count pools on `{2,7,8,10,11}` with `duck`-first (`R1a`, `R3 -7 mod 12`, `ASC`, `STEP7_1`, `STEP7_9`) requiring at least 2 of `{army, menu, senior, horn}` present (disjoint from Round 5!).
  - **B2 (Explicit duplicate-word phrases):** Test intentional duplicate words on both the Corkboard core and Badge+Hint1 anchors:
    - `duck` repeated twice (2 rubber ducks in `puzzle.jpg` -> slots `(1,2)`, `(1,3)`, `(1,9)`, `(3,9)`).
    - `cactus` (2x), `key` (2x), `clock` (2x), `hat` (2x), `wine` (2x) repeated in pair slots.
    - `1 + 7 = 8` as literal repetition (`w8 == w1` or `w8 == w7`, or `w1 == w7 == duck`).
- **Budget:** ~`4.0M` raw -> ~`250k` valid (Tier 1: ~6s).

#### Family `R6-C` — Wider Semantic Badge Words (Especially Badge 6 PC Tower) + Hint-1 Anchors
- **Rationale:** Round 5 constrained Badge 6 (black PC tower under desk) to just 5 words (`tower, case, machine, box, device`). A full BIP39 English wordlist audit yields **36 additional verified BIP39 words** for Badge 6 and rich wider semantics for all 7 badges:
  - **Badge `6` (PC tower — 36 NEW BIP39 words, disjoint from R5's 5):** `laptop, system, screen, monitor, power, memory, program, digital, engine, unit, core, network, desk, drive, panel, gadget, plug, wire, cable, black, base, stand, cube, robot, code, electric, office, metal, switch, frame, input, output, logic, work, alien, scissors`
  - **Badge `1` (parrot on wall — wider BIP39):** `parrot, bird, wing, wall, bright, blue, yellow, orange, color, fly, pet, animal, speak, talk, jungle, art, frame, lamp, light, vivid, wild, voice, call`
  - **Badge `3` (green leaf / guitar — wider BIP39):** `leaf, guitar, palm, tree, flower, green, stem, nature, jungle, forest, wood, music, song, play, sound, rhythm, melody, concert, acoustic, note, garden, bamboo, grass`
  - **Badge `4` (sleeping panda / couch — wider BIP39):** `panda, leg, foot, couch, cushion, animal, sleep, dream, lazy, tired, black, cute, giant, zoo, chair, lounge, calm, soft, warm, relax, comfort`
  - **Badge `5` (book / shelf / pineapple / knight / plane — wider BIP39):** `book, page, fruit, wood, paper, story, novel, library, write, horse, flight, fly, airport, apple, sweet, yellow, food, learn, school, author, letter, text, desk`
  - **Badge `9` (sock / shoe / feather / duck — wider BIP39):** `sock, shoe, duck, wing, foot, walk, step, run, wear, pair, cloth, cotton, blue, floor, toe, fabric, dress, color`
  - **Badge `12` (trophy / army — wider BIP39):** `trophy, cup, prize, gold, soldier, army, win, winner, champion, medal, first, best, hero, glory, success, reward, battle, team, victory, pride, weapon, gun, rifle, helmet, tank, camp, guard, patrol`
- **Sub-families:**
  - **C1 (Single-badge & dual-badge wider-semantic sweep with Hint-1 `{army, menu, senior, horn}` + `duck`):** Fix `4` Hint-1 words + `duck` across R1a (`w1=duck, 1->8, {2,7,10,11}=perm(h4)`), Direct `{2,7,8,10,11}=perm(h5)`, and R3 (`-7 mod 12`), sweeping all 36 NEW Badge-6 words x wider Badge `1,3,4,5,9,12` (skipping exact tuples already checked in `r6_s0_hint1_badges`).
  - **C2 (Badge-6 replaced by `alien` / Badge-5 replaced by `globe` or `fruit` + wider semantics):** Directly models `hint1_video` (`CAM 02`), where the Alien emerged under the desk at **Badge 6** and stole the Globe from the shelf at **Badge 5**!
  - **C3 (1-badge unrestricted 2048-word completion):** For every primary Badge+Hint1 anchor (R1a, Direct, R3, ASC, STEP7_1, STEP7_9), run `complete_slot_indices` over all 2048 BIP39 words at Badge `6` (and each other badge slot), proving whether ANY BIP39 word at Badge `6` yields a match.
- **Budget:** ~`5.0M` raw -> ~`310k` valid (Tier 1: ~7s).

#### Family `R6-D` — Rebus, Compound-Word, Word-Length & Letter-Index Rules
- **Sub-families:**
  1. **D1 — Verified BIP39 Compound & Rebus Scene Words:**
     - Inject verified compound/rebus BIP39 words derived from visual pairings in `puzzle.jpg` + `final_hint_1080p.mp4`: `sunset` (window/rooftop), `laptop` (desk/PC), `artwork` (framed paintings), `cupboard` (cabinet/shelf), `airport` (model airplane), `party` (confetti/streamers/hat/bottles), `suspect` (lineup), `discover` (magnifying glass), `network` (cables/red corkboard strings), `midnight` (New Year's Eve), `welcome`, `awesome`, `income`, `mushroom` — plus Scene-4 visual rebuses (`drop, water, napkin, cover, cloth, hidden, bubble, foam, soap, mix, fox`).
     - Test replacing 1 or 2 uncertain slots in both Corkboard (`R6-A`) and Badge+Hint1 (`R6-C`) anchors, plus exact 11->12th completion.
  2. **D2 — Word-Length Encoding (`1+7=8` & Badge-as-Length):**
     - **Length sum `len(w1) + len(w7) == len(w8)`:** Notably `len("duck") = 4`, `len("army") = 4`, `len("menu") = 4`, `len("horn") = 4` (`4 + 4 = 8` -> 8-letter BIP39 word at slot 8! And `len("key") = 3 + len("duck") = 4 = 7`, etc.). Filter Corkboard/Hint1/Scene pools by exact `len(w1) + len(w7) == len(w8)` and test all 2048 BIP39 words of length `len(w1)+len(w7)` at slot 8!
     - **Badge digit as word-length filter (`3->3-len, 4->4-len, 5->5-len, 6->6-len`):** BIP39 words have lengths `3..8`; map `3`->3-letter scene words (`key, cup, hat, pig, ice, can, rug, box, art, fox, fly, win, sun, man`), `4`->4-letter (`duck, army, menu, horn, leaf, book, sock, shoe, coin, dice, lamp, desk, wine, ball, fish, bird, wing, wall, tree, palm, gold, wood, hard, okay`), `5`->5-letter (`panda, tower, alien, globe, skate, clock, alarm, horse, apple, fruit, lemon, pizza, chair, paper, glass, glove, prize, start, water, magic, party, color, drink, cover, cloth`), `6`->6-letter (`senior, parrot, trophy, cactus, guitar, banana, laptop, follow, bubble, napkin, sunset, coffee, magnet, ribbon, orange, yellow, monkey, donkey`).
  3. **D3 — Letter-Index / Acrostic / First-Letter Extraction:**
     - Sticky-note / banner letter extraction (`"start with the duck"`, `"not the cat"`, `"It's going to be hard, but i'll be okay."`): index letters at badge positions `{1,3,4,5,6,9,12}` and at `1,7,8` to constrain word initials of unknown slots on Hint-1+Corkboard anchors.
     - Initial-letter constraints from `1+7=8` (e.g., `w1` starts with `d` (`duck`), `w7` starts with `a` (`army`) or `s` (`senior`), `w8` initial = `A1Z26(w1[0]) + A1Z26(w7[0]) mod 26`!).
- **Budget:** ~`3.0M` raw -> ~`190k` valid (Tier 1: ~4s).

#### Family `R6-E` — Monitor Banner (`hard, okay, follow, start, will, 17.8K`) & `1+7=8` Index/Arithmetic Rules
- **Rationale:** Every visible text string in `puzzle.jpg` + Scene 6 of `final_hint_1080p.mp4` embeds exact BIP39 words — and Scene 6 literally highlights **`Follow`** with a glowing golden ring for 5 seconds alongside doubled `"It's going to be hard, but i'll be okay."` Moreover, **`17.8K`** shares digits **`1, 7, 8`** with **`1 + 7 = 8`**!
- **Verified BIP39 banner/note words & `17.8K` index words:**
  - Literal visible BIP39 words: **`follow` (725)**, **`hard` (841)**, **`okay` (1231)**, **`start` (1701)**, **`will` (2009)**, **`duck` (542)**.
  - `17.8K` / `1,7,8` BIP39 index words (0-based & 1-based): `acquire (17)`, `across (18)`, `abstract (7)`, `absurd (8)`, `bike (177)`, `bind (178)`, `biology (179)`, `bird (180)`, `taxi (1779)`, `teach (1780)`, `team (1781)`.
- **Sub-families:**
  - **E1 (Inject `follow`, `hard`, `okay`, `start` into Corkboard & Hint-1 anchors):** Test `follow` specifically at **slot 12** (final scene of `final_hint_1080p.mp4`!), slot 1, slot 8, and slot 10; test `{hard, okay, follow, start}` replacing 1–3 unconfirmed slots in Corkboard (`R6-A`) and Badge+Hint1 (`R6-C`) anchors, plus exact `11->12th` unrestricted completion.
  - **E2 (`17.8K` & `1+7=8` BIP39 index arithmetic with Hint-1 + Corkboard anchors):**
    - `idx(w8) = (idx(w1) + idx(w7) + off) % 2048` (`off ∈ {0, 1}`) and `idx(w8) = (idx(w1) + 7 + off) % 2048` anchored on `w1 ∈ {duck, senior, start, follow, hard}` and `w7 ∈ {army, horn, menu, cactus, key, alien, globe, follow, okay, bubble, mix, trophy, skate, hat}` (yields concrete new words like `duck+army -> exist/exit`, `senior+army -> soul/sound`, `duck+menu -> solve/someone` — never tested in R3/R5!).
    - Literal `17.8K` words (`bind, bike, biology, bird, teach, taxi, team, acquire`) slotted into `{7, 8, 10, 11, 12}` alongside Hint-1 + Corkboard words.
- **Budget:** ~`2.5M` raw -> ~`155k` valid (Tier 1: ~4s; Top `15k` core -> Tier 2).

#### Family `R6-F` — Alternative Derivations (21 NEW Modes) & Passphrases (19 Image/Video Strings)
- Executed as **Tier 2** over the top-ranked `~30k–50k` unique checksum-valid phrases from `R6-A` (Corkboard core), `R6-E` (Banner/Follow core), `R6-B/C` (Hint-1 + Count/Badge core), and `R6-G` (Unordered Hint-1 core), PLUS the `~5k` highest-conviction prior anchors (`R5_R1a` & `R5_R7` primary) that have never been checked on the 21 new modes!
- Exact mode list and empirically verified test vectors are in §4.3 below.

#### Family `R6-G` — Non-Numbered Orderings of the Official 12-Word Pool (Breaking Fixed-Slot Assumptions)
- **Rationale:** If neither the 7 `puzzle.jpg` badges nor the corkboard tags specify literal positions `1..12`, then the 12 words (`duck` + confirmed `{army, menu, senior, horn}` + 7 words selected from `{alien, globe, cactus, key, trophy, skate, hat, fruit, bubble, foam, mix, fox, follow, hard, okay, parrot, panda, book, leaf, guitar, tower, sock, shoe, glove, traffic, drop, water, napkin}`) must be ordered by an intrinsic rule:
  - **G1 — Spatial orders in `puzzle.jpg`:** Top-to-bottom (`Y`), bottom-to-top, left-to-right (`X`), right-to-left, clockwise & counter-clockwise polar angle around `(640, 640)` starting at Duck A `(1119, 853)` or Duck B `(847, 1097)`, spiral inward/outward, and nearest-neighbor Euclidean chain from Duck A/B (with `cat` excluded).
  - **G2 — Intrinsic lexical/numeric orders:** Alphabetical (`A->Z`, `Z->A`), BIP39 index order (identical to A->Z), word-length ascending/descending (ties broken alphabetically or spatially), each with optional `w1=duck` front-pin (`"start with the duck"`).
  - **G3 — Exhaustive `11->12th` unrestricted 2048-word completion** on every G1/G2 11-word candidate (covers any single unguessed 12th word across the entire BIP39 dictionary!).
- **Budget:** ~`2.0M` raw -> ~`125k` valid (Tier 1: ~3s).

**Combined Stage-1 Total Budget:** ~`20M` raw candidates -> ~`1.25M` checksum-valid unique phrases on Tier-1 fast modes (`~30–40s` on 10 cores) + Tier-2 deep expansion (42 modes + 19 passphrases on top ~30k–50k phrases, `~120–160s` on 10 cores) = **~160–200s total runtime** (well inside a 285s wall-clock guard).

---

### 4.3 Empirically Verified NEW Alternative Derivation Modes (Zero Overlap with Round 5's 21 Modes)

All 21 modes below were cross-checked in Python on `"abandon"*11 + "about"` (`passphrase=""`) and verified to have **empty set intersection (`set()`)** with `analyze/round5_verify.py`'s `ALL_MODES` (21 modes), expanding total coverage to **42 distinct Solana derivation modes**:

| Group | Mode / Path | `"abandon"*11 + "about"` Derived Pubkey | Motivation |
|---|---|---|---|
| Raw / Hash (4) | `slip0010:m` | `GiAiwXD6TQUqsf4pvRLtPPmVma7oGmRusLvo58SBNn1e` | SLIP-0010 master Ed25519 key (`m`) |
| Raw / Hash (4) | `raw:seed[32:]` | `BEWiuisYRFcTuXqMPH6bcPN4kyzqsM2JZKt7CYCwkWyY` | Second 32 bytes of BIP39 PBKDF2 seed |
| Raw / Hash (4) | `sha256:phrase` | `AwMhMYpW3Wf2gRRR3JZwzphK9fZhfRi63nnN8BV8edEE` | Direct `SHA256(phrase)` -> Ed25519 brainwallet |
| Raw / Hash (4) | `sha256:entropy` | `DuQKTVP4HYvCLaAnFEp7rTf1UFR3Zu4ccyxGEVNraYNt` | Direct `SHA256(ent16)` -> Ed25519 |
| Ledger / Solflare 3-level (5) | `m/44'/501'/1'` .. `m/44'/501'/5'` | `1'`: `ANf3TEKFL6jPWjzkndo4CbnNdUNkBk4KHPggJs2nu8Xi`; `2'`: `Ag74i82rUZBTgMGLacCA1ZLnotvAca8CLscXcrG6Nwem`; `3'`: `weCFpgyyyrzum6nA8XdmJXjDGDTXmG5P2DdgHv59hgQ`; `4'`: `4w6V162fV7HJQNma7vZvxjunqmkie8hM2x1DqaFQqxqL`; `5'`: `6wcdfzPVDy7jEoxMMREwGjaZ2CW7PoqCR8zoJtFvDZHL` | Ledger Live / Solflare account indices `1..5` without trailing `/0'` (R5 only checked `0'` and `2'/0'..9'/0'`) |
| Change / 5-level (5) | `m/44'/501'/0'/1'/0'`, `1'/0'/0'`, `1'/1'`, `0'/2'`, `0'/3'` | `0'/1'/0'`: `9pedgei8s5tZ7S4FpLjg2WXAs5cG9SFvfgPig5RhcGdU`; `1'/0'/0'`: `H6r4dUP9Jj3CLx9NyarxjDiE1HGeWMHDv2MUTAq9nYzt`; `1'/1'`: `w1L9AA4k2S5urt9mrsdPzMYn5xpkv2kFMNVPxv63nWh`; `0'/2'`: `9RYreF1nBs8Gvq94ACMBtVSVAVUBKSB9p6xdJBFyGApo`; `0'/3'`: `EbRros2uDEJC6pnyrkj6woipb4PSejP7Q4sWuPyFopZN` | Backpack / Trust / Exodus change & sub-index variants |
| Unhardened / Short Sollet (4) | `m/44'/501'/0/0`, `m/44'/501'/0`, `m/501'/0'`, `m/501'` | `0/0`: `7xu7XTVLdMnCYTJfui8HLy3PDSS2j7DERj7jpKrBtb8t`; `0`: `6D5JfTGbww6W3Y3Rt91n951qAtHDtdizEtZ7mopaDPAq`; `501'/0'`: `9N418eUkD78de3UXjzA6Kpgh6QrZD44fLevcJKTuSbqH`; `501'`: `6duEWA17iqYN5YTqNdBWE6fnWh9rjYb6vDzrLvbooYd` | Non-standard unhardened & truncated Sollet paths |
| BIP32-secp256k1 (3) | `bip32:m/44'/501'/0'/0'`, `bip32:m/44'/501'/0'`, `bip32:m/44'/501'/0'/0` | `0'/0'`: `4nFZgXtZAEwbfA56LRVRdsDGNeW3U55gr5hL9c5E5de5`; `0'`: `DQHLf7bvGqK9EHGVoyME8xm4uYDETHwYHvrt2hW4h68j`; `0'/0`: `98dzvY3frgc1fiWSRpXnD7d6Meo5VUz3whU9nyKtZ2XH` | BIP32 `"Bitcoin seed"` applied to standard Solana paths (R5 only checked `bip32:m/501'/0'/0/0`) |

**Tier-2 Image/Video Passphrase List (19 non-empty + `""`):**
`""`, `"inno"`, `"@inno_sol"`, `"inno_sol"`, `"1+7=8"`, `"1 + 7 = 8"`, `"17.8K"`, `"17.8k"`, `"17800"`, `"hard"`, `"okay"`, `"follow"`, `"duck"`, `"start with the duck"`, `"not the cat"`, `"human"`, `"humain"`, `"alien"`, `"globe"`, `"It's going to be hard, but i'll be okay."`

---

## 5. Stage-1 Implementation Checklist & Verification Guardrails
1. Implement `analyze/round6_verify.py` importing fast checksum/derivation primitives from `analyze/round5_verify.py` and `analyze/verify.py`, using `multiprocessing.get_context("fork")` on macOS.
2. Add `--self-test` asserting parity on all **42** modes (21 R5 + 21 R6) against reference derivation test vectors in §4.3 before sweeping.
3. Enforce global 16-byte entropy deduplication across all 7 families (`R6-A..R6-G`) and exclude prior Round-5 / Stage-0 probes.
4. Keep wall-clock bounded (`--max-seconds 260`), print exact per-family raw/valid/unique/derivation/time stats, and append Stage-1 results directly to `data/round6-paradigm-shift.md`.
5. **Only mark `todos.md` item `#1` `[x]` on an exact verified pubkey match to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`. Never commit seed phrases, private keys, or keypair files; never run `sweep.sh`.**

---

## 6. Stage 1 — Two-Tier Checksum-Accelerated Verification Sweep (`analyze/round6_verify.py`)

Status: **UNSOLVED (`0` exact matches)**. Target: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`.
Command: `python3 analyze/round6_verify.py --max-seconds 280` (10 workers via `multiprocessing.get_context("fork")`, macOS `CommonCrypto` PBKDF2-HMAC-SHA512 + `cryptography` Ed25519; completed cleanly in **178.6s** with zero timeouts).

### 6.1 Pre-Sweep Self-Test & Zero-Repeat Guarantees
- **`--self-test` passed (`42/42` distinct modes):** Verified BIP39 4-bit checksum + `O(128)` `11->12th`-word completion, bit-exact parity of `CommonCrypto` PBKDF2 vs `Mnemonic.to_seed` on empty & non-empty passphrases, exact pubkey match against **all 21** §4.3 NEW Round-6 test vectors, empty intersection between `TIER_A_MODES (3)`, `R5_OTHER_MODES (18)`, and `R6_NEW_MODES (21)` (`42` distinct derived pubkeys on `"abandon"*11 + "about"`), and fast shared-prefix tree parity for `_check_tier_a_seed`, `_check_tier_b_remaining_39`, and `_check_r6_new_21`.
- **Exact zero-repeat preload (`8.94s`):** Pre-populated `seen_entropies` with **`458,412` prior 16-byte entropies** (`457,368` from Phase 5 + Round 3 + Round 5, `2` valid from Round 4, and `1,042` reconstructed Stage-0 Corkboard/Hint-1 probe core) so **zero `(phrase, passphrase, path)` triples** were repeated across Rounds 1–6 or between Tier A and Tier B.

### 6.2 Exact Per-Family & Per-Tier Sweep Counts

#### Tier A — Bulk Sweep (`3` primary Solana paths: `m/44'/501'/0'/0'`, `m/44'/501'/0'`, `raw:seed[:32]`, `passphrase=""`)
| Family | Disjoint Mechanism Swept | Raw Screened | Checksum-Valid | Unique Checked | Tier-A Derivs (`x3`) | Time | Result |
|---|---|---:|---:|---:|---:|---:|---|
| `R6-A_corkboard` | Corkboard 14-choose-12 drop-2 resolutions (`A1a/A1b`, all `C(14,12)` non-confirmed drop-2 physical 2x7 orders, 12 `CORK_ORDERS`, 24 rotations, 66 swaps + 132 single-element moves, exhaustive 12-slot 2048-word completions), `A1c` (6-odd-fixed x `6!=720` even perms + 5-confirmed-fixed x `7!=5,040` perms), `A2` (`w1=duck, senior(1)->8` + `1<->3` + `±7 mod 12` + `idx(w8)=idx(w1)+idx(w7)`), `A3` Video-Scene 1–6 story chronology + `11->12th` 2048-word completions | `2,334,786` | `145,573` | `133,868` | `401,604` | `19.5s` | no match |
| `R6-E_banner_arith` | Monitor banner words (`follow, hard, okay, start, will`) injected into Corkboard (incl. `follow` at slot 12, `hard+okay+follow` cores, 11->12th 2048-word completions) & Badge+Hint1 anchors; `1+7=8` BIP39 index arithmetic (`idx(w1)+idx(w7)+off` & `idx(w1)+7+off`) on Corkboard + Hint-1; literal `17.8K` BIP39 index words (`bind, bike, biology, bird, teach, taxi, team, acquire, across, abstract, absurd`) | `300,806` | `18,762` | `17,286` | `51,858` | `2.6s` | no match |
| `R6-B_counts_dups` | Count-encoded pools on `{2,7,8,10,11}` paired with 7-badge anchors (requiring `>=2` Hint-1/CCTV words), R1a, and Corkboard `{1,3,4,5,6,9,12}`; explicit duplicate-word hypotheses (`2x duck/cactus/key/clock/hat/wine/senior/army/globe`, `w8==w1`, `w8==w7`) | `987,808` | `61,787` | `61,761` | `185,283` | `9.0s` | no match |
| `R6-C_wider_badges` | All 36 NEW Badge-6 PC-tower BIP39 words + full wider semantic pools on Badges `{1,3,4,5,9,12}` x Hint-1 `{army,menu,senior,horn}+duck` (R1a, R3 `-7 mod 12`, Direct + duck-rotation); CAM-02 CCTV model (`Badge6=alien`, `Badge5=globe/world/earth/planet/fruit`); exhaustive 1-badge 2048-word completions at Badge 6 & all other badge slots | `1,452,240` | `90,354` | `85,626` | `256,878` | `12.5s` | no match |
| `R6-D_rebus_len_ltr` | 32 BIP39 compound/rebus scene words injected into Corkboard & Badge+Hint1; exact length-sum rule `len(w1)+len(w7)==len(w8)` (filtered across all 2048 words at slot 8) & badge-digit-as-length filter (`3..6` len); A1Z26 initial-letter sum `init(w8)=init(w1)+init(w7) mod 26` + sticky-note/banner acrostic initial filters | `1,147,876` | `71,762` | `71,559` | `214,677` | `11.1s` | no match |
| `R6-G_unordered` | Non-numbered orderings of `{duck,army,menu,senior,horn}` + 7 official pool words: `G1` 14 spatial orders in `puzzle.jpg` (Duck A & B, Y/X/CW/CCW/spiral/NN across `C(13,7)=1,716` sets + explicit 7-badge+Hint1+duck sets), `G2` 8 lexical/length orders across `C(17,7)=19,448` sets (+ no-duck `C(13,8)`), `G3` exhaustive `11->12th` 2048-word completions on `C(9,6)=84` x 7 orders | `1,418,908` | `88,913` | `88,684` | `266,052` | `12.7s` | no match |
| **Tier A Subtotal** | **6 disjoint Stage-0 families (`~6,807 valid/s`, `~113k raw/s` on 10 cores)** | **`7,642,424`** | **`477,151`** | **`458,784`** | **`1,376,352`** | **`67.4s`** | **no match** |

#### Tier B — Deep Alt-Derivation & Passphrase Sweep (`R6-F`)
| Tier-B Slice | Candidate Set & Modes Swept (Zero Overlap with Tier A & Prior Rounds) | Unique Checked | Modes / Passphrases | Derivations | Time | Result |
|---|---|---:|---|---:|---:|---|
| `TierB1_rem39` | Top `55,000` high-conviction new Round-6 phrases (`R6-A: 22k, R6-E: 12k, R6-C: 6k, R6-G: 6k, R6-B: 5k, R6-D: 4k`), `passphrase=""` | `55,000` | `39` remaining modes (`18` other R5 + `21` NEW R6 incl. `sha256:phrase`, `sha256:entropy`, `slip0010:m`, `raw:seed[32:]`, `1'..5'`, change/5-level, unhardened/short Sollet, 3 BIP32-secp256k1) | `2,145,000` | `34.9s` | no match |
| `TierB2_prior_new21` | Prior high-conviction anchors (`5,000` R5 `R1a` + `5,000` R5 `R7` + `1,042` Stage-0 Corkboard/Hint1 probes), `passphrase=""` | `11,042` | `21` NEW Round-6 modes ONLY (0 overlap with R5's 21 modes) | `231,882` | `4.2s` | no match |
| `TierB3_19passphrase` | Stratified top `20,542` phrases across all 6 new families (`R6-A: 8k, R6-E: 4k, R6-G: 2.5k, R6-C: 2k, R6-B: 1.5k, R6-D: 1.5k`) + `1,042` Stage-0 probes | `20,542` | `19` non-empty §4.3 image/video/banner passphrases x `3` primary Solana paths | `1,170,894` | `63.1s` | no match |
| **Grand Total (Stage 1)** | **Preload `8.94s` + Tier A `67.4s` + Tier B `102.2s` (0 repeated triples)** | **`458,784` new** | **42 Solana modes + 19 passphrases** | **`4,924,128`** | **`178.6s`** | **NO MATCH** |

### 6.3 Do-Not-Repeat Bounds & Remaining Search Frontier
- **Do NOT repeat** any of the 6 Tier-A families (`R6-A, R6-E, R6-B, R6-C, R6-D, R6-G`), the 42 derivation modes on their Tier-B1/B2 slices, or the 19 non-empty §4.3 passphrases on their Tier-B3 stratified slices. Combined with Rounds 1–5 + Stage-0 sanity probes, over **`43.5M` distinct Solana derivations** have returned zero matches to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`.
- **Key negative proof established by Stage 1:**
  1. Neither keeping the 11 exact BIP39 Corkboard words with any 12th BIP39 word (via 12-slot unrestricted 2048-word completions), nor permuting all 6 even slots (`6!=720`) or all 7 non-confirmed slots (`7!=5,040`) around `{1:senior, 3:duck, 5:horn, 7:army, 9:menu}` (or relocated `w1=duck, 8=senior`), nor reading the 14-card corkboard in any physical 2x7/rotation/swap/story order matches.
  2. Neither plugging Hint-1 `{army, menu, senior, horn} + duck` into `puzzle.jpg`'s 7 badges (even across all 36 NEW Badge-6 words, CAM-02 `alien/globe`, and exhaustive 1-badge 2048-word completions), nor sorting the official pool spatially/alphabetically/by length, nor switching to any of the 21 new derivation modes (`sha256:phrase`, `sha256:entropy`, `slip0010:m`, `raw:seed[32:]`, Ledger/Solflare `1'..5'`, unhardened, BIP32-secp256k1) or 19 banner/image passphrases matches.
- **What remains genuinely unsearched (for any future Round 7):**
  1. **Unconstrained ordering of the 12 words (if the Corkboard's red tags and `puzzle.jpg`'s 7 badges are BOTH decoys or use a non-obvious permutation rule):** Even if all 12 words are known, `11! ≈ 39.9M` permutations (`~2.5M` checksum-valid) is only tractable once the **exact 12-word set** is pinned down (12 words -> `2.5M` valid on Tier A takes ~`6 minutes` on 10 cores — completely feasible if the exact 12-word set is confirmed!).
  2. **Re-inspecting the Final Hint video (`final_hint_1080p.mp4`) specifically for:** (a) the **exact red string graph** connecting Corkboard Polaroids (a literal graph walk on the corkboard), (b) **audio track / speech / Morse / spectrogram** of both `hint1_video` (`fZdJXoKtF5CDgfdL.mp4`) and `final_hint_1080p.mp4` (Stage 0 audited visual frames via VLM, not audio!), and (c) **missing/misidentified non-obvious objects** (e.g., which exact 12 BIP39 words appear across ALL 3 media: `puzzle.jpg` + `hint1` + `final_hint` — remember `senior` and `menu` were confirmed in `puzzle.jpg` despite not looking like literal labeled badges).
  3. **Non-English BIP39 wordlists** (e.g., French — note `@inno_sol` wrote `"use your humain brain!"` — `"humain"` is the French spelling of `"human"`!) or **multi-word/contextual clues** from the X reply threads once authenticated access is available.

### 6.4 Round 7 additions — new do-not-repeat bounds (execute order 1-1-execute)

- **Do NOT repeat** a full 11! over a pinned 12-word set with `w1=duck` pinned on the same three synonym-resolved sets — `{senior, trophy, duck, alien, horn, key, army, menu, cactus, skate, globe, fruit}`, `{... , mix}`, `{... , hat}` — Tier A (3 primary paths) on all ~2.49M checksum-valid permutations plus 42 modes on the top 20k/set. That sweep is recorded in `brain/learnings/seedphrase-challenge-round7.md` and `analyze/out/r7_permute.log`. A different pinned set or `--pin none` (12!) is a **different** search, not a repeat: 12! = 479,001,600 raw / 29,937,600 valid / 89,812,800 derivations (3 paths) per set (~73 min/set at the measured rate), one set per invocation.
- **Do NOT repeat** the French A3b slice: top-20k R6 English phrases × the 25 French passphrases × 3 primary paths. A3a (French mnemonic) is descheduled on a premise failure — only `globe` of the 11 anchors exists in the 2048-word French BIP39 list, and `mix`/`hat`/`canard`/the shaker synonyms are absent, so a French mnemonic cannot be built from the puzzle pool without inventing non-list words.
- **Do NOT repeat** the audio forensics as run: DTMF/Morse/spectrogram/speech-classification on the two extracted 16 kHz mono WAVs (0 DTMF digits, 0 Morse on-runs, broadband speech/music, ASR not installed). A re-run needs a new modality (e.g., an installed ASR engine) or new audio, not the same pass.
- **Do NOT repeat** the single-frame red-string reconstruction: 24 Hough segments / 25 snapped nodes / 20 odd-degree nodes from one 1080p scene-2 frame at 2 fps, or the multi-frame accumulation (654 segments / 55 nodes / 102 unique edges / 2 components / 32 odd-degree nodes). The exact 14-card walk needs card-level segmentation and full-frame linking (R7-D D1 scope), not another Hough pass.
