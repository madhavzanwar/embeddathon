"""Text helpers. Rule-based only: no model, no language detection model."""
import re
import unicodedata

# \w alone splits Devanagari and Indic words at vowel signs, so include U+0900-U+0DFF
# plus ZWNJ/ZWJ, keeping Devanagari danda (U+0964/65) excluded.
TOKEN = re.compile(r"[\w\u0900-\u0963\u0966-\u0DFF\u200c\u200d]+")  # Indic letters + signs, not danda (U+0964/65)
LANGS = {
    "mr": "मराठी",
    "hi": "हिन्दी",
    "en": "English",
    "ta": "தமிழ்",
    "gu": "ગુજરાતી",
    "pa": "ਪੰਜਾਬੀ",
    "te": "తెలుగు",
    "or": "ଓଡ଼ିଆ",
    "bn": "বাংলা",
}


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
માં ના ની નું નો ને થી પર માટે અને અથવા કે પણ શું કેવી રીતે કેમ ક્યારે ક્યાં કયું કઈ કયો કયા કોણ
છે હતું હતી હતા હશે થાય રહ્યું રહી રહ્યા કરવું કરો કરે કરવી કરી કરીએ જોઈએ આપો જણાવો કહો
માહિતી વિશે મને મારું મારી મારા અમે તમે આ તે જી ભાઈ શકાય
ਤੇ ਵਿੱਚ ਵਿਚ ਨੂੰ ਦਾ ਦੇ ਦੀ ਦੀਆਂ ਤੋਂ ਲਈ ਅਤੇ ਜਾਂ ਪਰ ਬਾਰੇ ਕੀ ਕਿਵੇਂ ਕਦੋਂ ਕਿੱਥੇ ਕਿਹੜਾ ਕਿਹੜੀ ਕਿਹੜੇ ਕੌਣ ਕਿਉਂ
ਹੈ ਹਨ ਸੀ ਸਨ ਹੋ ਰਿਹਾ ਰਹੀ ਰਹੇ ਕਰਨਾ ਕਰਨੀ ਕਰਨੇ ਕਰੋ ਕਰੇ ਕਰੀਏ ਕਰ ਦੱਸੋ ਦੱਸ ਦਿਓ ਜਾਣਕਾਰੀ
ਚਾਹੀਦਾ ਚਾਹੀਦੀ ਚਾਹੀਦੇ ਸਕਦਾ ਸਕਦੀ ਸਕਦੇ ਮੈਂ ਮੈਨੂੰ ਮੇਰਾ ਮੇਰੀ ਮੇਰੇ ਅਸੀਂ ਤੁਸੀਂ ਤੁਹਾਡਾ ਇਹ ਉਹ ਜੀ ਭਾਈ ਵੀਰ
என்ன எப்படி எப்போது எங்கே எந்த யார் ஏன் மற்றும் அல்லது ஆனால் பற்றி குறித்து கொண்டு உள்ள உள்ளது
இருக்கும் இருந்து ஆகும் ஆக என என்று போல வரை மேலும் மட்டும் நான் நாம் நாங்கள் எனக்கு என் எங்கள்
நீங்கள் உங்கள் இது அது இந்த அந்த இவை அவை இங்கு அங்கு செய்ய செய்வது செய்யவும் செய்யலாம் வேண்டும்
தெரிவிக்கவும் கூறவும் சொல்லவும் தரவும் தகவல் தகவல்கள் விவரம் விவரங்கள் கேள்வி பதில் ஐயா தயவுசெய்து
ఏమి ఏమిటి ఎలా ఎప్పుడు ఎక్కడ ఏ ఎవరు ఎందుకు మరియు లేదా కానీ గురించి కోసం లో పై నుండి నుంచి ద్వారా తో వల్ల అని కూడా మాత్రమే
నేను నాకు నా మేము మన మీరు మీ మీకు ఇది అది ఈ ఆ ఇక్కడ అక్కడ
ఉంది ఉన్నాయి ఉంటుంది అవుతుంది చేయాలి చేయడం చేయండి చేయవచ్చు చెప్పండి తెలపండి ఇవ్వండి కావాలి సమాచారం వివరాలు దయచేసి అయ్యా
କଣ କି କିପରି କେମିତି କେବେ କେଉଁଠି କୋଉଠି କେଉଁ କିଏ କାହିଁକି ଓ ଏବଂ କିମ୍ବା ବା ରେ କୁ ରୁ ର ପାଇଁ ସହ ସହିତ ଉପରେ ମଧ୍ୟରେ ବିଷୟରେ ମଧ୍ୟ ଯେ
ମୁଁ ମୋ ମୋତେ ଆମେ ଆମ ଆପଣ ଆପଣଙ୍କ ଏହା ତାହା ଏହି ସେହି ଏଠାରେ ସେଠାରେ
ଅଛି ଅଟେ ଥିଲା ଥିଲେ ହେବ ହୁଏ ହେଉଛି କରିବା କରନ୍ତୁ କରିବେ କର ଉଚିତ ଦରକାର ଜଣାନ୍ତୁ କୁହନ୍ତୁ ଦିଅନ୍ତୁ ତଥ୍ୟ ସୂଚନା ବିବରଣୀ ଦୟାକରି ମହାଶୟ ଭାଇ
কি কী কিভাবে কীভাবে কেমন কখন কবে কোথায় কোন কোনটি কে কেন এবং ও আর বা অথবা কিন্তু জন্য জন্যে থেকে হতে মধ্যে ভিতরে উপর ওপর সাথে দিয়ে নিয়ে সম্পর্কে বিষয়ে যে তো
আমি আমার আমাকে আমরা আমাদের আপনি আপনার আপনাকে তুমি তোমার এটি এটা ওটি সেটি এই সেই এখানে সেখানে
আছে হয় হয়েছে হচ্ছে হবে ছিল ছিলেন থাকে করা করে করুন করতে করবেন উচিত প্রয়োজন দরকার পারেন দেবেন জানান বলুন তথ্য বিস্তারিত দয়া ভাই দাদা মহাশয়
""".split())


def content_tokens(s: str) -> list[str]:
    return [t for t in tokens(s) if t not in STOPWORDS]
