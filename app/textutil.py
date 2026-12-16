"""Text helpers. Rule-based only: no model, no language detection model."""
import re
import unicodedata

# \w alone splits Devanagari words at vowel signs, so include the whole block.
TOKEN = re.compile(r"[\w\u0900-\u0963\u0966-\u097F\u200c\u200d]+")  # Devanagari letters + signs, not danda (U+0964/65)
LANGS = {"mr": "मराठी", "hi": "हिन्दी", "en": "English"}


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "")
    return re.sub(r"\s+", " ", s).strip()


# Two-character spellings of single Devanagari vowel letters -> Unicode's single letter, so word search treats
# "अॅसिड" and "ॲसिड" as the same word (KCC answers use the first, phone keyboards may type the second).
VOWEL_FIX = (("अॅ", "ॲ"), ("अॉ", "ऑ"), ("आॅ", "ऑ"), ("अा", "आ"))


def standard_vowels(s: str) -> str:
    for bad, good in VOWEL_FIX:
        s = s.replace(bad, good)
    return s


def tokens(s: str) -> list[str]:
    return TOKEN.findall(standard_vowels(normalize(s)).lower())


# Filler words removed from BM25 (index and query) so plain word search is a FAIR baseline:
# without this, "कसे करावे" / "कैसे करें" / "how to" alone can win a match. Only function words
# and question words: no crop, pest, chemical or farming terms. Rule-based, no model.
STOPWORDS = set("""
a an the of in on at to for from with by and or is are was were be been do does did can could should would will
how what which when where why who whom whose my me i we our you your it its this that these those there here
please tell about regarding information info details detail know want wants need needs asked asking ask farmer farmers
query sir madam kindly give
में की का के है हैं था थे थी को से और या पर लिए क्या कैसे कब कहाँ कहां कौन कौनसा कौनसी सा सी से हो रहा रही रहे
करें करे कर करना करनी चाहिए बताइए बताएं बताओ बताये बताए बतायें जानकारी चाहता चाहती दें दे जी भाई मेरी मेरा मेरे हम
आहे आहेत होते होता होती ला ची चा चे च्या ने व आणि किंवा मध्ये वर साठी काय कसे कशी कसा कधी कोणते कोणती कोणता कुठे
करावे करावा करावी करा सांगा सांगावे माहिती पाहिजे मला माझ्या माझा माझी आम्ही तुम्ही
kaise kaisa kare karen karein karna kya hai hain ka ki ke ko se me mein aur ya par liye batao bataye bataiye ji bhai
kase kasa kashi karave karava karavi kay ahe ahet la chi cha che var sathi sanga mahiti
""".split())


def content_tokens(s: str) -> list[str]:
    return [t for t in tokens(s) if t not in STOPWORDS]
