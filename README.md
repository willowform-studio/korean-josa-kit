# Korean Particle (조사) Helper

A tiny, dependency-free helper for game and app developers who insert Korean
character, item, or place names into sentences at runtime.

Many Korean particles change form depending on whether the previous word ends
in a final consonant (받침, *batchim*): 책**은** but 사과**는**, 책**을**
but 사과**를**. If your app or game lets players name a character or pulls item names
from a list, hard-coding one form will often produce the wrong particle. This helper picks the right form at runtime.

It only picks between the two forms of a particle pair. It is not a
translator or a full Korean grammar engine.

## Files

Each file is standalone. Copy the one you need into your project:

- `korean_josa.py`: Python version
- `korean-josa.js`: JavaScript version (Node `require` or `window.KoreanJosa` in a browser)
- `korean_josa.gd`: Godot 4 (GDScript) version
- `test_korean_josa.py`: Test suite (`python3 test_korean_josa.py`)

## Quick start

Python:

```python
from korean_josa import attach, format_josa

attach("책", "을/를")        # "책을"
attach("사과", "을/를")      # "사과를"
attach("서울", "으로/로")    # "서울로"  (ㄹ exception, see below)

format_josa("{name:은/는} 왔다.", name="민준")   # "민준은 왔다."
format_josa("{name:은/는} 왔다.", name="지우")   # "지우는 왔다."
format_josa("{name}이/가 {item:을/를} 샀다.", name="지우", item="책")
# "지우가 책을 샀다."
```

JavaScript:

```js
const { attachJosa, formatJosa } = require('./korean-josa');

attachJosa('책', '을/를');       // '책을'
formatJosa('{name:은/는} 왔다.', { name: '민준' }); // '민준은 왔다.'
formatJosa('{name}은/는 왔다.', { name: '민준' });  // '민준은 왔다.'
```

Both placeholder styles work in Python and JavaScript:
`{name:은/는}` and `{name}은/는`.

## Supported pairs

은/는, 이/가, 을/를, 과/와, 으로/로, 아/야, 이다/다, 이에요/예요,
이나/나, 이란/란, 이랑/랑, 이며/며, 이고/고, 이든/든, 이라도/라도,
이야말로/야말로, 이여/여, 이시여/시여, 이었/였, 이겠/겠,
으로써/로써, 으로서/로서, 으로부터/로부터

You can also pass any custom pair as `"batchimForm/noBatchimForm"`
(in both `attach` and `{name:...}` placeholders).

### The 으로/로 exception

`으로/로` isn't a simple batchim check: it uses `로` when there's no
batchim **or** when the batchim is `ㄹ` (서울로, 길로), and `으로` after
any other batchim (부산으로, 집으로). The same rule applies to
`으로써/로써`, `으로서/로서`, and `으로부터/로부터`.

## Behavior and limitations

- Only the last character before any trailing punctuation or closing
  brackets is checked.
- Hangul words: handled exactly, based on the final syllable.
- Digits: uses the standard Sino-Korean reading of the final digit
  (0 영, 1 일, 2 이, 3 삼, 4 사, 5 오, 6 육, 7 칠, 8 팔, 9 구), so
  `3은`, `2는`, `1로`, `6으로` come out right for ordinary numbers.
  It will be wrong when digits are read as native Korean numerals
  (e.g. `1` read as 하나).
- English letters: uses a common Korean pronunciation of the letter
  *name* (L 엘, M 엠, F 에프). It doesn't know how an English word is
  pronounced in Korean, so for English words pass the Korean
  transliteration instead (e.g. 애플, not "apple"). Z is treated as
  제트, though some speakers say 지.
- Other scripts, emoji, and symbols are treated as having no batchim.
  Pass `tolerance=True` (Python) / `true` (JS, GDScript) to output both
  forms instead of guessing, e.g. `별⭐은(는)`.
- Trailing punctuation and closing quotes or brackets are ignored when
  choosing the particle, and the particle goes before them:
  `attach("책!", "을/를")` gives `"책을!"`, and `attach("「사과」", "은/는")`
  gives `"「사과」는"`.
- This helper doesn't check honorifics, spacing, word order, or whether
  you chose the right *kind* of particle for your sentence. It's still
  worth having a native speaker review your strings before you launch
  in Korean.

## More Korean UI help from Willowform

- Korean Form Tester is a free tool that checks whether Western-style validation rules for names, mobile numbers, addresses, postal codes, and Korean won (KRW) prices reject Korean inputs: https://willowform.willowform-support.workers.dev/korean-form-tester.html
- Free sample of 30 Korean app UI strings, so you can check the style
  and format first:
  https://willowform.gumroad.com/l/korean-app-ui-sample-30?utm_source=github&utm_medium=readme&utm_campaign=korean_josa_kit&utm_content=sample
- Korean App UI Starter Pack: 280 pre-written Korean UI lines ($12):
  https://willowform.gumroad.com/l/korean-app-ui-starter-pack?utm_source=github&utm_medium=readme&utm_campaign=korean_josa_kit&utm_content=pack
- Paid review: a manual check of up to 300 lines of your existing Korean
  UI text within 72 hours of payment, covering particles, spacing, tone,
  and lines that read like machine translation ($49):
  https://willowform.gumroad.com/l/korean-ui-review?utm_source=github&utm_medium=readme&utm_campaign=korean_josa_kit&utm_content=review

The helper above is free to use in your project under the MIT license
(see `LICENSE`).

## AI disclosure

This helper and its documentation were drafted with AI assistance
and checked against Korean particle rules and an automated test suite
(49 attach cases, including the 으로/로 ㄹ exception; the test suite
covers the Python version, and the JavaScript version was checked
against the same cases). The GDScript version has not been run in Godot yet. If you spot a wrong result, please open an
issue with an example word.
