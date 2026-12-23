class_name KoreanJosa
extends RefCounted
## Korean particle (조사) helper for Godot 4 game developers.
##
## Chooses the correct form of a Korean particle pair based on whether the
## preceding word ends in a final consonant (받침, batchim):
## 책은 but 사과는, 책을 but 사과를. If your game lets players name a
## character or pulls item names from a list, hard-coding one form will
## produce the wrong particle for roughly half of your strings.
##
## Copy this single file into your project. No dependencies.
##
## Usage:
##   KoreanJosa.attach("책", "을/를")        # "책을"
##   KoreanJosa.attach("서울", "으로/로")    # "서울로" (ㄹ exception)
##   KoreanJosa.format_josa("{name:은/는} 왔다.", {"name": "민준"})  # "민준은 왔다."
##   KoreanJosa.format_josa("{name}은/는 왔다.", {"name": "지우"})   # "지우는 왔다."
##
## Supported pairs (batchim form / no-batchim form):
##   은/는, 이/가, 을/를, 과/와, 으로/로, 아/야, 이다/다, 이에요/예요,
##   이나/나, 이란/란, 이랑/랑, 이며/며, 이고/고, 이든/든, 이라도/라도,
##   이야말로/야말로, 이여/여, 이시여/시여, 이었/였, 이겠/겠,
##   으로써/로써, 으로서/로서, 으로부터/로부터
## The 으로 family uses the 로 form after no batchim AND after ㄹ batchim.
##
## Limitations: only the last meaningful character is checked. Hangul is
## exact. Digits use the Sino-Korean reading of the final digit. English
## letters use the Korean pronunciation of the letter name, so pass the
## Korean transliteration for English words (애플, not "apple"). Unknown
## endings (emoji, other scripts) are treated as no batchim unless
## tolerance is true, which shows both forms like 은(는).

const PAIRS := {
	"은/는": ["은", "는"],
	"이/가": ["이", "가"],
	"을/를": ["을", "를"],
	"과/와": ["과", "와"],
	"아/야": ["아", "야"],
	"이다/다": ["이다", "다"],
	"이에요/예요": ["이에요", "예요"],
	"이나/나": ["이나", "나"],
	"이란/란": ["이란", "란"],
	"이랑/랑": ["이랑", "랑"],
	"이며/며": ["이며", "며"],
	"이고/고": ["이고", "고"],
	"이든/든": ["이든", "든"],
	"이라도/라도": ["이라도", "라도"],
	"이야말로/야말로": ["이야말로", "야말로"],
	"이여/여": ["이여", "여"],
	"이시여/시여": ["이시여", "시여"],
	"이었/였": ["이었", "였"],
	"이겠/겠": ["이겠", "겠"],
	"으로/로": ["으로", "로"],
	"으로써/로써": ["으로써", "로써"],
	"으로서/로서": ["으로서", "로서"],
	"으로부터/로부터": ["으로부터", "로부터"],
}

const EURO_PAIRS := ["으로/로", "으로써/로써", "으로서/로서", "으로부터/로부터"]
const RIEUL_INDEX := 8
const DIGIT_TYPE := {
	"0": "other", "1": "rieul", "2": "none", "3": "other", "4": "none",
	"5": "none", "6": "other", "7": "rieul", "8": "rieul", "9": "none",
}
const LETTER_TYPE := {
	"a": "none", "b": "none", "c": "none", "d": "none", "e": "none",
	"f": "none", "g": "none", "h": "none", "i": "none", "j": "none",
	"k": "none", "l": "rieul", "m": "other", "n": "other", "o": "none",
	"p": "none", "q": "none", "r": "rieul", "s": "none", "t": "none",
	"u": "none", "v": "none", "w": "none", "x": "none", "y": "none",
	"z": "none",
}
const TRAILING := " \t\r\n.!?~,;:…·\"'”’」』)]}>》〉"


static func _split_trailing(word: String) -> Array:
	var i := word.length()
	while i > 0 and TRAILING.contains(word[i - 1]):
		i -= 1
	return [word.substr(0, i), word.substr(i)]


## Returns "none", "rieul" (ㄹ batchim), or "other" (any other batchim).
static func batchim_type(word: String) -> String:
	var core: String = _split_trailing(word)[0]
	if core.is_empty():
		push_error("KoreanJosa: word is empty")
		return "none"
	var ch := core[core.length() - 1]
	var code := ch.unicode_at(0)
	if code >= 0xAC00 and code <= 0xD7A3:
		var final := (code - 0xAC00) % 28
		if final == 0:
			return "none"
		if final == RIEUL_INDEX:
			return "rieul"
		return "other"
	if DIGIT_TYPE.has(ch):
		return DIGIT_TYPE[ch]
	var lower := ch.to_lower()
	if LETTER_TYPE.has(lower) and ch.length() == 1 and code < 128:
		return LETTER_TYPE[lower]
	return "none"


static func _is_known_ending(word: String) -> bool:
	var core: String = _split_trailing(word)[0]
	if core.is_empty():
		return false
	var ch := core[core.length() - 1]
	var code := ch.unicode_at(0)
	return (code >= 0xAC00 and code <= 0xD7A3) or DIGIT_TYPE.has(ch) \
		or (code < 128 and LETTER_TYPE.has(ch.to_lower()))


static func _resolve_pair(pair: String) -> Array:
	var p := pair.strip_edges()
	if PAIRS.has(p):
		return PAIRS[p]
	var idx := p.find("/")
	if idx > 0 and idx < p.length() - 1:
		return [p.substr(0, idx), p.substr(idx + 1)]
	push_error("KoreanJosa: unknown particle pair '%s'" % pair)
	return ["", ""]


## Returns only the correct particle, e.g. choose("책", "은/는") == "은".
static func choose(word: String, pair: String) -> String:
	var forms := _resolve_pair(pair)
	var kind := batchim_type(word)
	if EURO_PAIRS.has(pair.strip_edges()):
		return forms[1] if kind in ["none", "rieul"] else forms[0]
	return forms[0] if kind != "none" else forms[1]


## Returns word + correct particle, inserted before trailing punctuation.
## With tolerance, unknown endings show both forms: "별⭐은(는)".
static func attach(word: String, pair: String, tolerance := false) -> String:
	var parts := _split_trailing(word)
	var core: String = parts[0]
	var trailing: String = parts[1]
	if core.is_empty():
		push_error("KoreanJosa: word is empty")
		return word
	var closers := "\"'”’」』)]}>》〉"
	var cut := 0
	for i in trailing.length():
		if closers.contains(trailing[i]):
			cut = i + 1
	var head := core + trailing.substr(0, cut)
	var tail := trailing.substr(cut)
	if tolerance and not _is_known_ending(core):
		var forms := _resolve_pair(pair)
		if forms[0].is_empty() and forms[1].is_empty():
			return word
		return "%s%s(%s)%s" % [head, forms[0], forms[1], tail]
	return head + choose(core, pair) + tail


## Fills {name:은/는} and {name}은/는 placeholders, picking particles.
static func format_josa(template: String, values: Dictionary) -> String:
	var regex := RegEx.new()
	regex.compile("\\{([A-Za-z_][A-Za-z0-9_]*)(?::([^}]+))?\\}")
	var out := ""
	var pos := 0
	for raw_m in regex.search_all(template):
		var m: RegExMatch = raw_m
		out += template.substr(pos, m.get_start() - pos)
		var name: String = m.get_string(1)
		var pair: String = m.get_string(2)
		var end: int = m.get_end()
		if not values.has(name):
			push_error("KoreanJosa: missing value for {%s}" % name)
			out += m.get_string(0)
			pos = end
			continue
		var value := str(values[name])
		if pair.is_empty():
			# Check for a pair written right after the placeholder.
			var rest := template.substr(end)
			var best := ""
			for raw_candidate in PAIRS.keys():
				var candidate: String = raw_candidate
				if rest.begins_with(candidate) and candidate.length() > best.length():
					best = candidate
			if not best.is_empty():
				pair = best
				end += best.length()
		if not pair.is_empty():
			value = attach(value, pair.strip_edges())
		out += value
		pos = end
	out += template.substr(pos)
	return out
