# Round 5 — Deep Visual Audit (Hermes `vision_analyze`, Stage 0)

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
Status: **unsolved** — stage 0 visual audit only; no candidate phrase matched the target pubkey deterministically. No secrets or keypairs recovered or committed.

## Method

- **Backend:** Hermes-native `tools.vision_tools.vision_analyze_tool` (`google/gemini-3.6-flash` via Nous, `AUXILIARY_VISION_PROVIDER=nous`). Skipped already-exhausted file stego, EasyOCR/Tesseract, local 3B/4B VLMs (`qwen2.5vl:3b`, `gemma3:4b`), and round-4 tweet-hint scans.
- **Total vision probes: 149** (all from native `<=160px` crops of `puzzle.jpg`, `1280x1280`; crops and CLAHE artifacts kept outside git under gitignored `analyze/out/r5/` and scratch):
  - **Pass 1 (64 probes):** Complete `8x8` native `160x160` zero-gap grid covering all `1,638,400` pixels (`r0_c0`..`r7_c7`).
  - **Passes 2–4 (49 probes):** 19 targeted non-badge marker/coin/clock/dice/seam hunts (`80x80`–`160x160`), 14 flat/text-surface microtext & 5-cipher audits (`100x100`–`140x140`), and 16 centered marker contact probes (`96x96` ultra-tight + `160x160` context for all 8 candidate marker locations).
  - **Pass 5 (26 probes):** 6 `4x` nearest-neighbor zooms of `<=100px` native crops (dice, wall clock, alarm clock, disco ball, Zcash coin, cyan token), 6 CLAHE contrast-enhanced `<=160px` flat-region hidden-text checks (walls, sky, floor, trophy plaque), and 14 remaining dense-room seam & wide-context marker sweeps.
  - **Pass 6 (10 probes):** Final disambiguation of orange pillow vs cat near badge `4`, full panda geometry, exact physical contact at badges `3, 6, 9, 12`, monitor Gothic `S` badge, piggy/key shelf, and string-light seams.
- **Pixel-level forensics (deterministic Python/OpenCV on `puzzle.jpg` and `puzzle_1200.jpg`):** neutral-chroma compositing scan, polarity-agnostic radial-gradient ring filter (`r = 13.5..16.0`), direct pixel ASCII inspection of `(675, 933)` and the dice cluster, and full-res `puzzle.jpg` vs `puzzle_1200.jpg` diff.

---

## 1. Non-Badge Marker Hunt & Definitive 7-Badge Census

### Major correction: `2 @ (675, 933)` is NOT a numbered marker — it is the Zcash (`Z`) logo
Prior rounds disagreed over `(675, 933)` (`independent-review-hermes.md` treated it as a gold coin with a white `2`, suggesting marker styles varied). Round 5 **definitively refutes `(675, 933)` as marker `2`**:
- Unprimed `r5_c4` (`160x160`), tight `80x80` (`[635,895,715,975]`), and `4x` magnified (`[645,905,705,965]`) probes all identify the white emblem stroke-by-stroke as the **Zcash (`Z`) cryptocurrency logo**: straight flat top bar, vertical stem protruding above top center, sharp straight top-right-to-bottom-left diagonal, straight flat bottom bar, and vertical stem protruding below bottom center — no curved top loop. (Only when a prompt primed the model with *"centered on a numbered marker"* did it say `"2"`, confirming earlier readings were priming artifacts.)
- Direct pixel threshold inspection (`gray > 210` on `[652,910,698,956]`) confirms all five Zcash strokes directly in the pixels.
- Contextual confirmation: `(675, 933)` is one of **four warm-toned AI-illustrated crypto coins/tokens** (`chroma median 25..53`) scattered across the floor:
  1. **Solana (SOL)** @ `~(441, 825)` — three parallel glowing cyan/blue/purple bars in a dark circle (`r5_c2`, `[390,795,486,891]`).
  2. **Zcash (ZEC)** @ `(675, 933)` — gold coin with white barred `Z` (`r5_c4`, `[635,895,715,975]`).
  3. **Bitcoin (BTC)** @ `(649, 1082)` — orange coin with white `₿` (`r6_c4`, `[605,1035,701,1131]`).
  4. **Cyan infinity / horizontal double-lobe token** @ `(694, 1237)` — dark circle with horizontal glowing cyan `∞`/hourglass emblem (`r7_c4`, `[645,1185,741,1280]`, `4x` zoom confirms horizontal orientation, NOT a vertical digit `8`).

### Pixel-level proof that ONLY `{1, 3, 4, 5, 6, 9, 12}` were composited as markers
- **Chroma signature:** All **7 white circular badges** (`1, 3, 4, 5, 6, 9, 12`) and the monitor X profile card are **post-composited pure-grayscale overlays** (`chroma median 0..3`, exact `30x30` pure-white `RGB>=220` bbox, `10x13` pure-black `RGB<=35` digit glyph), whereas the entire room illustration — including all 4 floor crypto coins (`chroma median 25..53`) — is warm-toned AI art.
- **Polarity-agnostic radial-edge filter (`r = 13.5..16.0`):** Across the entire `1280x1280` image, the 7 known badges score **`531.7`–`548.7`** (`badge 3: 548.7`, `12: 543.1`, `5: 542.4`, `4: 541.2`, `6: 539.6`, `9: 534.2`, `1: 531.7`). The next highest peak anywhere in either polarity is **`314.2`** (coffee mug `@ 484,1007`) / **`324.2`** (Follow button pill end `@ 724,497`) — a **217-point gap** proving zero colored, dark, occluded, or semi-transparent `30x30` badges exist.

### Exhaustive non-badge hunt for missing `2, 7, 8, 10, 11`

| Candidate category | Location(s) inspected | Round-5 finding (native `<=160px` + `4x` zooms) | Encodes missing `2,7,8,10,11`? |
|---|---|---|---|
| **Clocks (2)** | Oval wall clock `(1205, 245)`; twin-bell alarm clock `(952, 590)` | Wall clock shows **`10:10`** (hour @ 10, minute @ 2); alarm clock shows **`2:00`** (hour @ 2, minute @ 12). Both have 12 blank dash/dot tick marks and **zero printed numerals**. | **Unlikely primary** (`10:10` is default illustration hands), but `2` (alarm clock) and `10` (wall clock) are logged as weak secondary numerics for Stage 1. |
| **Dice (2)** | Wooden table `(142..224, 938..1012)` | `4x` zoom + pixel ASCII prove **AI-distorted non-standard/impossible pip layouts**: Upper/Right die has top=`5` (3 along back edge + center + bottom), left=`2` (vertical), right=`4` (asymmetric) [sum `11`]; Lower/Left die has top=`1`, left=`2` (vertical), right=`5` (diagonal 3 + corners) [sum `8`]. | **Decorative AI art** (impossible layouts); visible sums `8` and `11` logged only as weak secondary notes. |
| **Toy soldiers** | Trophy rim & base `(0..160, 800..1040)` | **10** green plastic toy soldiers total: `1` standing on/inside the gold trophy cup rim + `9` around the wooden base. | **Decorative** (count `10` noted as weak secondary candidate). |
| **Bills / cash / cards** | Full 64-tile `8x8` sweep | **ZERO paper bills/currency and ZERO playing cards** exist anywhere in the scene (prior VLM mentions of `cash` were hallucinated). | **Absent.** |
| **Roman numerals / painted digits / tallies** | Full 64-tile sweep + 14 seam sweeps | **NONE.** Snoring letters above panda (`r3_c1`, `r4_c1`) are cartoon `"Z"`s (`p2_panda_zzz_hat` confirmed top-cropped `Z` is not `7`). Desk discs (`r3_c2`) are 2 plain grey ovals. | **Absent.** |
| **Reflections & string lights** | Silver disco ball `(745, 1110)` `4x`; 10 string bulbs across `y=70..170` | Disco ball shows purely decorative grey/white curved mirror tiles (`p5_disco_ball_4x`). Top wire holds 10 unmarked colored bulbs (`p6_lights_seam1/2`). | **Absent.** |
| **`puzzle_1200.jpg` alternate clues** | Full `1200x1200` diff vs resized `puzzle.jpg` | `mean=5.26`, `p99=24.0`, only 48 edge-ringing pixels `>45` out of 1.44M pixels. | **None.** |

**Census conclusion:** Exactly **7** numbered markers exist in `puzzle.jpg`: **`{1, 3, 4, 5, 6, 9, 12}`**. Numbers **`2, 7, 8, 10, 11`** are genuinely absent as markers — they were intentionally omitted by the puzzle creator, not hidden in alternate badge styles.

---

## 2. Flat & Text Surface Audit (Microtext, BIP39 Words, 5-Cipher Marks)

### Exhaustive list of legible text/symbols in `puzzle.jpg`
1. **Monitor X overlay `(493..787, 420..560)`:** `"It's going to be hard, but i'll be okay."` (doubled on blue banner), `"inno"`, `"@inno_sol"`, `"your solana quant"`, `"17.8K Followers"`, `"Follow"`, blue checkmark, yellow square badge with Gothic `"S"`. Confirmed zero hidden microtext or ciphers (`p2_monitor_left`, `p2_monitor_right`, `p6_monitor_s_icon`).
2. **Pink sticky note `(112, 530)`:** `"start with the duck"`
3. **Green sticky note on filing cabinet `(960, 730)`:** `"not the cat"`
4. **Yellow sticky note on right wall `(1177, 345)`:** `"1 + 7 = 8"` (two lines: `1 + 7` / `= 8`)
5. **Snoring letters above panda `(215..275, 620..690)`:** `"Z"`, `"Z"`, `"Z"`
6. **Floor crypto logos:** Solana 3-bar, Zcash `Z`, Bitcoin `₿`, cyan horizontal `∞`

### Audited flat/text surfaces — all CONFIRMED NEGATIVE
Every surface below was inspected on tight native `<=160px` crops (plus CLAHE high-contrast enhancement on blank walls/sky/floor/plaque) for microtext, printed BIP39 words, and structured binary (`0/1`), Morse (dots/dashes), Braille (`2x3` dot cells), A1Z26, or T9 marks:

- **Two additional small yellow sticky notes (newly discovered in Round 5):** left wall `r2_c0` `@ ~(135, 455)` (`p2_left_yellow_note`) and desk under monitor `r3_c3` `@ ~(540, 595)` (`p2_monitor_yellow_note`) -> purely decorative AI wavy squiggles; **NONE**.
- **Bookshelf & book spines (`r4_c7`, `r5_c7`, `p2_bookshelf_seam`, `p6_key_shelf`):** plain color blocks, decorative line bands, and blue starburst hatching; **NONE**.
- **Open booklet on coffee table (`r5_c1`, `p3_open_booklet`):** stylized abstract layout lines/boxes; **NONE**.
- **Papers, scrolls, receipts, scraps:** desk paper stack (`p2_monitor_yellow_note`), stack under alarm clock (`p2_alarm_clock`), rolled floor scroll (`r6_c1`), white receipt under pizza box (`p3_pizza_box_paper`), floor scraps (`r7_c6`, `r7_c7`) -> blank or decorative hatching; **NONE**.
- **Food packaging & newspaper:** crumpled newspaper (`p3_newspaper`), cardboard meal box with fork/knife icons & open tin can (`p3_meal_box_can`), orange chip bag (`p3_chip_bag`), pizza box rim & interior (`p3_pizza_box_paper`) -> decorative wavy scribbles or blank; **NONE**.
- **Both champagne bottle labels (`p3_bottle1_label`, `p3_bottle2_label`):** bottle 1 blank; bottle 2 has 4 decorative vertical squiggles simulating generic label text; **NONE**.
- **Trophy gold plaque (`p2_trophy_plaque_army`, `p5_clahe_plaque`):** blank with diagonal metallic shine lines; **NONE**.
- **Keyboard & desk (`p3_keyboard_desk`):** blank grey rectangular keys; **NONE**.
- **Patterned woven rug & keys (`p3_rug_keys`):** symmetrical geometric/floral motifs and standard physical key dimples; **NONE**.
- **Appliances, furniture, wall art, skateboard, skyline:** toaster/mugs/remote (`p3_toaster_mug_remote`), filing cabinet/magnet/umbrella (`p2_cabinet_note_seam`), left & right framed abstract art (`p3_left_framed_art`, `p3_right_framed_art`), skateboard grip tape bolt holes & paper airplane (`p3_skateboard_plane`), city skyline windows (`p3_skyline_windows`), disco ball (`p5_disco_ball_4x`), and CLAHE-enhanced walls/sky/floor (`p5_clahe_wall_tl`, `p5_clahe_sky_mid1/2`, `p5_clahe_wall_tr`, `p5_clahe_floor_br`) -> **ALL NONE**.

---

## 3. Re-Verified Exact Touching Objects & Ranked BIP39 Word Sets

Every marker was re-verified with centered `96x96` (physical border contact) and `160x160` (object context) native crops, plus Pass 5/6 wide checks. All ranked candidate words below are **verified members of the 2048-word BIP39 English wordlist** (0-based indices in parentheses).

| Marker | Center `(x, y)` | Exact physical contact (Round-5 `96x96` + `160x160`) | Ranked BIP39 word set (2–5 words) | Key Round-5 correction vs prior rounds |
|---|---|---|---|---|
| **Badge `1`** | `(1161, 448)` | Rests on plain beige **wall** directly beside red/yellow/blue **macaw parrot** wing/tail feathers (left/bottom-left); yellow `1+7=8` note directly above; potted cactus below; framed abstract art to far right. | `parrot` (1283), `bird` (180), `wing` (2013), `wall` (1973), `cactus` (256) | Does **not** sit on framed art; immediately labels the parrot/wing on the wall right below `1+7=8`. |
| *(Former `"2"`)* | `(675, 933)` | **REFUTED AS MARKER.** Gold **Zcash (`Z`) coin** on beige floor touching heels of white socks/feet sticking out from under patterned rug. | *(If kept in unmarked pool)*: `coin` (363), `token` (1823), `gold` (802), `cash` (282), `zero` (2045) | **Unlock slot 2!** Prior rounds locked `w2=coin` on a misread Zcash logo. |
| **Badge `3`** | `(281, 593)` | **Physically overlaps and touches the green tropical leaf** of the potted houseplant (top-left/bottom edges). Empty wall space separates it from the acoustic **guitar** neck to the right; headphones are far above. | **`leaf` (1013)**, `guitar` (830), `palm` (1274), `tree` (1855), `flower` (716) | **Major correction:** prior rounds rejected non-BIP39 `plant` and jumped to `guitar`, missing BIP39 **`leaf` / `palm` / `tree`** directly under the badge. |
| **Badge `4`** | `(46, 655)` | Physically overlaps the raised black hind **leg/paw** of the **upside-down sleeping giant panda** sprawling on the beige couch/armchair. Orange object below `(45, 735)` is a throw **pillow/cushion** (`p6_cat_a_check`), **not** a second cat. | `panda` (1275), `leg` (1018), `foot` (727), `couch` (391), `cushion` (435) | Confirms **only one cat exists in the room** (at badge 9/pizza box). Note `bear`, `paw`, `pillow`, `sofa` are NOT in BIP39. |
| **Badge `5`** | `(1223, 769)` | Physically overlaps a leaning reddish-brown **book** spine and wooden shelf edge (neighbors: toy airplane above, upright books right, pineapple bottom-left, white chess knight upper-left). | `book` (204), `page` (1271), `fruit` (750), `wood` (2025), `paper` (1279) | Confirms `book` as literal touching BIP39 word (`shelf`, `pineapple`, `airplane`, `plane`, `chess`, `knight` are NOT BIP39; `horse` 878 is secondary for knight). |
| **Badge `6`** | `(516, 686)` | Solidly on the upper front/side corner of the black **computer tower** (PC case) under the desk; well above and separated from the red scissors on the floor. | `tower` (1841), `case` (281), `machine` (1068), `box` (212), `device` (485) | Confirms PC tower contact (`computer`, `cpu`, `desktop`, `hardware` are NOT BIP39; `scissors` 1544 is distant). |
| **Badge `9`** | `(1067, 943)` | **Physically touches two objects:** red heel of teal striped **sock** (left edge) and quill tip of white **feather** (right edge). Directly below blue/pink laced **shoe**, upper-right of **Duck A** `(1119, 853)`, directly above the sole **orange tabby cat** `(1126, 1023)`. | `sock` (1648), `shoe` (1587), `duck` (542), `wing` (2013), `foot` (727) | Confirms exact dual contact (`sock` + feather -> `wing` in BIP39) and that the sole room `cat` sits directly underneath (`"not the cat"`). |
| **Badge `12`** | `(156, 817)` | Left edge physically overlaps the top curve of the golden right handle of the **trophy cup**; upper/right edge overlaps the beige sofa cushion. Does not touch the green toy **soldier** inside the rim. | `trophy` (1863), `cup` (429), `prize` (1370), `gold` (802), `soldier` (1652) | Confirms `trophy`/`cup` direct contact (`award`, `handle`, `sofa` are NOT BIP39; `army` 96 / `toy` 1843 secondary). |

---

## 4. Verified Unmarked Scene-Object BIP39 Inventory (with Coordinates)

All 40 objects below are pixel-confirmed in our 64-tile sweep and verified in the BIP39 English wordlist (hallucinated items like `cash`/bills/cards removed; sole `cat` flagged as explicitly excluded):

- **Clue animals:** `duck` (542) — **two** yellow rubber ducks: **Duck A `(1119, 853)`** (between badges 9 & 5) and **Duck B `(847, 1097)`** (by champagne bottle & disco ball); **zero** duck near pink note `(112, 530)`. **Sole cat:** `cat` (286) at `(1126, 1023)` sitting in open pizza box directly below badge `9` — **excluded by `"not the cat"`**.
- **High-prominence unmarked BIP39 objects (Tier 1, 20 words):**
  `duck` `(1119,853; 847,1097)`, `coin` `(675,933; 649,1082)`, `clock` `(1205,245; 952,590)`, `alarm` `(952,590)`, `dice` `(180,975)`, `key` `(530,920; 1240,665)`, `cactus` `(970,890; 1160,570)`, `guitar` `(340,660)`, `magnet` `(895,685)`, `umbrella` `(1040,720)`, `lamp` `(1060,560)`, `pig` `(1220,625)`, `glove` `(390,750)`, `scissors` `(555,760)`, `rug` `(550,890)`, `hat` `(760,845; 235,770)`, `wine` `(595,1010; 855,1030)`, `ball` `(745,1110)`, `banana` `(1035,1035)`, `lemon` `(1251,1133)`.
- **Secondary unmarked BIP39 objects (Tier 2, 20 words):**
  `chicken` `(1005,1095)`, `pizza` `(1140,1060)`, `horn` `(960,1170)`, `trumpet` `(960,1170)`, `skate` `(1160,1200)`, `paper` `(1060,1150)`, `coffee` `(480,1005; 380,830)`, `ice` `(385,925)`, `monitor` `(640,500)`, `desk` `(560,620)`, `chair` `(760,700)`, `trash` `(880,725)`, `can` `(215,1190)`, `snack` `(490,1200)`, `traffic` `(355,1135)`, `sleep` `(710,600)`, `ribbon` `(640,100)`, `horse` `(1175,710)`, `plug` `(405,710)`, `token` `(694,1237)`.

---

## 5. New `1 + 7 = 8` & Spatial-Order Readings (Inputs for Stage 1)

Because Stage 1 adds **BIP39 4-bit checksum pre-filtering** (rejecting `15/16 = 93.75%` of invalid 12-word phrases in `<1 µs` before any PBKDF2/Ed25519 call — a **16x speedup**) plus **raw `seed[:32]`** and **legacy Sollet paths** (`m/501'/0'/0/0`, `m/501'/0'/0'/0'`), Stage 1 should prioritize these newly discovered, untested mechanisms built on our corrected Round-5 word sets (`3=leaf` primary, slot `2` unlocked):

1. **R1a — Yellow-Note Slot Relocation (`w1 = duck`, Badge `1` -> Slot `8` via `1 + 7 = 8`):**
   The yellow sticky note `"1 + 7 = 8"` sits **100 px directly above Badge `1`** on the same empty strip of right wall. If `"start with the duck"` sets `w1 = duck`, then `"1 + 7 = 8"` resolves the Badge-`1` collision by relocating Badge `1` (`parrot`/`bird`/`wing`/`wall`) to **Slot `8`**! This yields **8 anchored slots** `{1: duck, 3: leaf/guitar/..., 4: panda/leg/..., 5: book/..., 6: tower/case/..., 8: parrot/bird/..., 9: sock/shoe/..., 12: trophy/cup/...}` and leaves **only 4 unmarked slots `{2, 7, 10, 11}`**. *(Never tested in any prior round!)*
2. **R2 — `"1 + 7 = 8"` as Cardinality (`1` unbadged duck + `7` composited badges = `8` anchors):**
   Exactly `7` composited badges exist plus `1` unbadged starting duck = `8` anchored words (`duck` followed by the 7 badged objects in ascending badge order `1,3,4,5,6,9,12`, Y-order `1,3,4,6,5,12,9`, X-order `4,12,3,6,9,1,5`, or clockwise angle order `1,5,9,6,12,4,3`), followed by 4 unmarked scene objects in slots `9..12`.
3. **R3 — Global Modular Shift (`+7` and `-7` mod 12 on ALL 7 badge numbers):**
   - `-7 mod 12` (`+5 mod 12`) maps `{1->6, 3->8, 4->9, 5->10, 6->11, 9->2, 12->5}` — **leaving Slot `1` completely open for `duck`**, yielding 8 fixed slots (`1,2,5,6,8,9,10,11`) and only 4 unknown slots `{3, 4, 7, 12}`! *(Never tested!)*
   - `+7 mod 12` maps `{1->8, 3->10, 4->11, 5->12, 6->1, 9->4, 12->7}` (with optional `w1=duck` override or `start with the duck` rotating the sequence to begin at the duck slot).
4. **R4 — Secondary Numeric Anchors for Missing `{2, 7, 8, 10, 11}`:**
   Test compact ranked candidates for the unmarked slots suggested by non-badge room numerics:
   - Slot `2`: `alarm` / `clock` (`2:00` alarm clock) or `coin` / `token` (Zcash coin)
   - Slot `8`: `parrot` (via R1a), `dice` (lower die visible sum `1+2+5=8`), `token` (horizontal `∞`), `eight`
   - Slot `10`: `clock` (`10:10` wall clock), `soldier` / `army` (`10` toy soldiers), `ten`
   - Slot `11`: `dice` (upper die visible sum `5+2+4=11`), plus Tier-1 pool
5. **R5 — Pure Spatial Reading Orders from Duck A `(1119, 853)` / Duck B `(847, 1097)` (skipping `cat`):**
   - Nearest-neighbor chain from Duck A (excluding `cat`): `duck -> shoe -> sock -> cactus -> banana -> chicken -> wine -> ball -> coin -> key -> ...`
   - Clockwise / counter-clockwise room-perimeter sweeps starting at Duck A or Duck B (excluding `cat`), and right-column (`1, 5, 9` = `+4` top-to-bottom) vs left-column (`3, 4, 6, 12`) groupings.
6. **R6 — Corrected BIP39 Index-Arithmetic (`idx(w8) = idx(w1) + idx(w7) mod 2048` and `idx(w8) = idx(w1) + 7`) with `3=leaf` & Slot `2` Unlocked:**
   Round 3 only tested index-arithmetic under locked `3=guitar` and narrow `R7`. With 16x checksum acceleration, Stage 1 can sweep the full Round-5 ranked 2–5 word sets for badges `{1, 3, 4, 5, 6, 9, 12}` across all derivation paths (9 existing SLIP-0010 paths + raw `seed[:32]` + legacy Sollet `m/501'/0'/0/0` & `m/501'/0'/0'/0'`).

---

## 6. Representative Deterministic Verification Sanity Checks

Five concrete Round-5 phrases (testing R1a with `3=leaf` and secondary clock/coin/dice fills) were checked with `analyze/verify.py` primitives across `m/44'/501'/0'/0'`, `m/44'/501'/0'`, `m/501'/0'/0/0`, and raw `seed[:32]`:

| Label | Candidate phrase | BIP39 checksum | `m/44'/501'/0'/0'` pubkey | Result |
|---|---|---|---|---|
| `R5_R1a_clocks_dice` | `duck alarm leaf panda book tower dice parrot sock clock key trophy` | `False` | `Bb4RNJ1YGPeAP6NnxGwqmso4eP4avyrG6hjbYQTY8foM` | MISMATCH |
| `R5_R1a_coin_dice` | `duck coin leaf panda book tower key parrot sock clock dice trophy` | `False` | `HjxAAMW3ExRzZP49u5bTT8qxc5DaQnEvbYKEC8CGDquK` | MISMATCH |
| `R5_R1a_guitar` | `duck coin guitar panda book tower key parrot sock clock dice trophy` | `False` | `B68i3w9uf83dAS9UbBgn6cmfeXV5dcFMtsv6Dawm8T4H` | MISMATCH |
| `R5_asc_leaf` | `parrot coin leaf panda book tower dice clock sock key banana trophy` | `False` | `FfrL7kUihsL5hk8wKTTAMLUc4MtHgcq1PK6AqnfXFsSn` | MISMATCH |
| `R5_duck_start_leaf` | `duck clock leaf panda book tower cactus parrot sock soldier dice trophy` | `False` | `91DgUW3Kp31DpdRKkXpseYp1tqTvxjCXXdNdo9MBcMEU` | MISMATCH |

All 5 failed BIP39 checksum as well as pubkey derivation — underscoring why Stage 1's checksum-accelerated sweep over the corrected Round-5 ranked word sets and new `1+7=8` readings is the exact right next step.
