/**
 * Korean particle (조사) helper for game/app developers.
 *
 * Chooses the correct form of a Korean particle pair based on whether the
 * preceding word ends in a final consonant (받침, batchim).
 *
 * Supported pairs (batchim form / no-batchim form):
 *   은/는, 이/가, 을/를, 과/와, 아/야, 이다/다, 이에요/예요,
 *   이나/나, 이란/란, 이랑/랑, 이며/며, 이고/고, 이든/든,
 *   이라도/라도, 이야말로/야말로, 이여/여, 이시여/시여,
 *   이었/였 (stem), 이겠/겠 (stem)
 * Special pair:
 *   으로/로 -- 로 after no batchim AND after ㄹ batchim; 으로 otherwise.
 *
 * Limitations (read before shipping):
 * - Decision is based on the last meaningful character only.
 * - Hangul syllables: exact.
 * - Digits: uses the standard Sino-Korean reading of the final digit
 *   (0 영, 1 일, 2 이, 3 삼, 4 사, 5 오, 6 육, 7 칠, 8 팔, 9 구).
 *   Right for ordinary cardinal readings, not for digit-by-digit readings
 *   (e.g. phone numbers) or native Korean numerals written as digits.
 * - English letters: uses a common Korean pronunciation of the letter name
 *   (e.g. L 엘, M 엠, F 에프). It cannot know how an English *word* is
 *   pronounced in Korean, and Z (지 vs 제트) is ambiguous; treated as 제트.
 *   For English words, pass the Korean transliteration instead.
 * - Other scripts / emoji / symbols: treated as no batchim.
 * - Trailing punctuation and closing quotes/brackets are ignored for the
 *   decision, and attachJosa()/formatJosa() insert the particle before them.
 *
 * Usage:
 *   const { attachJosa, formatJosa } = require('./korean-josa');
 *   attachJosa('책', '을/를');            // '책을'
 *   formatJosa('{name:은/는} 왔다.', { name: '민준' }); // '민준은 왔다.'
 *   formatJosa('{name}은/는 왔다.', { name: '민준' });  // '민준은 왔다.'
 */
'use strict';

const PAIRS = {
  '은/는': ['은', '는'],
  '이/가': ['이', '가'],
  '을/를': ['을', '를'],
  '과/와': ['과', '와'],
  '아/야': ['아', '야'],
  '이다/다': ['이다', '다'],
  '이에요/예요': ['이에요', '예요'],
  '이나/나': ['이나', '나'],
  '이란/란': ['이란', '란'],
  '이랑/랑': ['이랑', '랑'],
  '이며/며': ['이며', '며'],
  '이고/고': ['이고', '고'],
  '이든/든': ['이든', '든'],
  '이라도/라도': ['이라도', '라도'],
  '이야말로/야말로': ['이야말로', '야말로'],
  '이여/여': ['이여', '여'],
  '이시여/시여': ['이시여', '시여'],
  '이었/였': ['이었', '였'],
  '이겠/겠': ['이겠', '겠'],
  // 으로/로 is handled specially (ㄹ exception); listed for discovery.
  '으로/로': ['으로', '로'],
  '으로써/로써': ['으로써', '로써'],
  '으로서/로서': ['으로서', '로서'],
  '으로부터/로부터': ['으로부터', '로부터'],
};

const EURO_PAIRS = new Set(['으로/로', '으로써/로써', '으로서/로서', '으로부터/로부터']);

const RIEUL_INDEX = 8; // (code - 0xAC00) % 28 === 8 -> 받침 ㄹ

const DIGIT_TYPE = {
  '0': 'other', '1': 'rieul', '2': 'none', '3': 'other', '4': 'none',
  '5': 'none', '6': 'other', '7': 'rieul', '8': 'rieul', '9': 'none',
};

const LETTER_TYPE = {
  a: 'none', b: 'none', c: 'none', d: 'none', e: 'none',
  f: 'none', g: 'none', h: 'none', i: 'none', j: 'none',
  k: 'none', l: 'rieul', m: 'other', n: 'other', o: 'none',
  p: 'none', q: 'none', r: 'rieul', s: 'none', t: 'none',
  u: 'none', v: 'none', w: 'none', x: 'none', y: 'none',
  z: 'none',
};

const TRAILING = new Set(' \t\r\n.!?~,;:…·"\'”’」』)]}>》〉'.split(''));

function splitTrailing(word) {
  let i = word.length;
  while (i > 0 && TRAILING.has(word[i - 1])) i -= 1;
  return [word.slice(0, i), word.slice(i)];
}

/** Return 'none', 'rieul' (ㄹ 받침), or 'other' (any other 받침). */
function batchimType(word) {
  if (typeof word !== 'string') throw new TypeError('word must be a string');
  const [core] = splitTrailing(word);
  if (!core) throw new Error('word is empty');
  const ch = core[core.length - 1];
  const code = ch.codePointAt(0);
  if (code >= 0xac00 && code <= 0xd7a3) {
    const final = (code - 0xac00) % 28;
    if (final === 0) return 'none';
    if (final === RIEUL_INDEX) return 'rieul';
    return 'other';
  }
  if (Object.prototype.hasOwnProperty.call(DIGIT_TYPE, ch)) return DIGIT_TYPE[ch];
  if (/^[A-Za-z]$/.test(ch)) return LETTER_TYPE[ch.toLowerCase()];
  return 'none';
}

function hasBatchim(word) {
  return batchimType(word) !== 'none';
}

function resolvePair(pair) {
  const p = String(pair).trim();
  if (Object.prototype.hasOwnProperty.call(PAIRS, p)) return PAIRS[p];
  const idx = p.indexOf('/');
  if (idx > 0 && idx < p.length - 1) {
    // Generic pair: first form is the batchim form by convention.
    return [p.slice(0, idx), p.slice(idx + 1)];
  }
  throw new Error(
    'unknown particle pair "' + pair + '"; use one of ' +
    Object.keys(PAIRS).sort().join(', ') + ' or "batchimForm/noBatchimForm"'
  );
}

/** Return only the correct particle, e.g. chooseJosa('책', '은/는') === '은'. */
function chooseJosa(word, pair) {
  const [batchimForm, plainForm] = resolvePair(pair);
  const kind = batchimType(word);
  if (EURO_PAIRS.has(String(pair).trim())) {
    return kind === 'none' || kind === 'rieul' ? plainForm : batchimForm;
  }
  return kind !== 'none' ? batchimForm : plainForm;
}

/** Return word + correct particle, inserted before trailing punctuation. */
function isKnownEnding(word) {
  const [core] = splitTrailing(word);
  if (!core) return false;
  const ch = core[core.length - 1];
  const code = ch.codePointAt(0);
  return (code >= 0xac00 && code <= 0xd7a3) ||
    Object.prototype.hasOwnProperty.call(DIGIT_TYPE, ch) || /^[A-Za-z]$/.test(ch);
}

function attachJosa(word, pair, tolerance) {
  if (typeof word !== 'string') throw new TypeError('word must be a string');
  const [core, trailing] = splitTrailing(word);
  if (!core) throw new Error('word is empty');
  const CLOSERS = new Set('"\'”’」』)]}>》〉'.split(''));
  let cut = 0;
  for (let i = 0; i < trailing.length; i++) if (CLOSERS.has(trailing[i])) cut = i + 1;
  const head = core + trailing.slice(0, cut), tail = trailing.slice(cut);
  if (tolerance && !isKnownEnding(core)) {
    const [batchimForm, plainForm] = resolvePair(pair);
    return head + batchimForm + '(' + plainForm + ')' + tail;
  }
  return head + chooseJosa(core, pair) + tail;
}

const PAIR_AFTER = new RegExp(
  '^(' +
  Object.keys(PAIRS)
    .sort((a, b) => b.length - a.length)
    .map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))
    .join('|') +
  ')'
);

/**
 * Fill placeholders and pick particles automatically.
 *   formatJosa('{name:은/는} 왔다.', { name: '민준' }) -> '민준은 왔다.'
 *   formatJosa('{name}은/는 왔다.', { name: '민준' })  -> '민준은 왔다.'
 * A bare {name} with no pair is replaced by the value as-is.
 * Throws if a placeholder has no matching value.
 */
function formatJosa(template, values) {
  const vals = values || {};
  const re = /\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]+))?\}/g;
  let out = '';
  let pos = 0;
  let m;
  while ((m = re.exec(template)) !== null) {
    out += template.slice(pos, m.index);
    const name = m[1];
    let pair = m[2];
    if (!Object.prototype.hasOwnProperty.call(vals, name)) {
      throw new Error('missing value for placeholder {' + name + '}');
    }
    let value = String(vals[name]);
    let end = m.index + m[0].length;
    if (pair == null) {
      const after = PAIR_AFTER.exec(template.slice(end));
      if (after) {
        pair = after[1];
        end += after[1].length;
        re.lastIndex = end;
      }
    }
    if (pair != null) value = attachJosa(value, pair.trim());
    out += value;
    pos = end;
  }
  out += template.slice(pos);
  return out;
}

const api = {
  PAIRS,
  batchimType,
  hasBatchim,
  chooseJosa,
  attachJosa,
  formatJosa,
};

if (typeof module !== 'undefined' && module.exports) {
  module.exports = api;
}
if (typeof window !== 'undefined') {
  window.KoreanJosa = api;
}
