# Additional hint from @inno_sol (tweet)

Source: https://x.com/inno_sol/status/2138729170863837554?I9=5GNcQGaCzbkVVROyWis&s=20
Posted: 2026-12-31 20:09 UTC
Attached image: https://pbs.twimg.com/media/Ha5KsIAagAABKKg.jpg?name=orig (1428x628)

## Raw tweet text (multi-cipher, `/`-separated tokens)

```
01101001 01100110 / -.-- --- ..- / ⠁⠗⠑ / 18-5-1-4-9-14-7 / 8 44 444 7777, / -.-- --- ..- .----. .-. . / ⠎⠍⠁⠗⠞.

01101110 01101111 / 15-14-5 / 222 555 2 444 6 33 3 / 01110100 01101000 01100101 / .---- ----- ----- / ⠥⠎⠙⠉, / 19-15 / .-.. . - .----. ... / 6 2 55 33 / 01101001 01110100 / ⠁ / 19-9-13-16-12-5 / 4 444 888 33 2 9 2 999 🎁

.---- ----- ----- / 01010101 01010011 01000100 01000011 / ⠋⠕⠗ / ..--- / 16-5-15-16-12-5 / (666 66 555 999 / ⠧⠑⠗⠊⠋⠊⠑⠙ / 1-3-3-15-21-14-20-19)

777 33 7 555 999 / 01101111 01110010 / --.- ..- --- - . / ⠞⠺⠑⠑⠞ / 01110111 01101001 01110100 01101000 / 23-8-1-20 / -.-- --- ..- .----. .-. . / 33 99 7 33 222 8 444 66 4 / 01100110 01110010 01101111 01101101 / ⠉⠗⠽⠏⠞⠕ / 9-14 / ..--- ----- ..--- --...
7777 33 66 3 / 01110100 01101000 01100101 / ⠞⠺⠑⠑⠞ / 20-15 / .- / 333 777 444 33 66 3

⠞⠓⠁⠝⠅ / 01111001 01101111 01110101 / 6-15-18 / 8 44 33 / ... ..- .--. .--. --- .-. -, / ⠺⠑⠄⠇⠇ / 01110111 01101001 01101110 / 1-14-4 / 44 2 888 33 / 01101101 01101111 01110010 01100101 / ..-. ..- -. / ⠊⠝ / ..--- ----- ..--- --... / 20-15-7-5-20-8-5-18.

44 2 7 7 999 / 01101110 01100101 01110111 / ⠽⠑⠁⠗!
```

## Encodings used (one per `/`-separated token)

- Binary ASCII (8-bit): `01101001 01100110` = `if`
- Morse code: `-.-- --- ..-` = `YOU`
- Braille (U+2800 + dots 1-6): `⠁⠗⠑` = `are`
- A1Z26 (1=a .. 26=z): `18-5-1-4-9-14-7` = `readings`
- T9 multi-tap: `8 44 444 7777` = `this`, `4 444 888 33 2 9 2 999` = `giveaway`

## Decoded plaintext

> If you are reading this, you're smart. No one claimed the 1000 USDC, so let's make it a simple giveaway 🎁 1000 USDC for 2 people (only verified accounts). Reply or quote tweet with what you're expecting from crypto in 2027, send the tweet to a friend. Thank you for the support, we'll win and have more fun in 2027 together. Happy new year!

## Why it may matter for the puzzle

The same author (@inno_sol) uses exactly five interleaved encodings with `/` separators: binary ASCII, Morse, Braille, A1Z26, and T9 multi-tap. Those are likely the cipher families used to hide the 12 BIP39 words in `puzzle.jpg` (12 numbered objects, "start with the duck", "not the cat", "1+7=8"). Download and inspect the attached image too — it may contain the specific clue mapping or additional encoded text.
