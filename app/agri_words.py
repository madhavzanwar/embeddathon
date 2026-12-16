"""Fixed farming word lists (Marathi, Hindi, English, romanised Marathi and Hindi). Rule data, no model.

Used by scripts/make_prepared.py (to write prepared questions) and app/query_cache.py (to match a typed question
to a prepared one after the API ends: the crop must agree, generic words do not count).
Status: DRAFT lists written for this project with an AI coding assistant; owner to spot-check Marathi and Hindi.
"""
from __future__ import annotations

# corpus crop label -> (English, Marathi, Hindi, romanised Marathi, romanised Hindi)
CROPS = {
    "Cotton (Kapas)": ("cotton", "कापूस", "कपास", "kapus", "kapas"),
    "Soybean (bhat)": ("soybean", "सोयाबीन", "सोयाबीन", "soyabean", "soyabean"),
    "Onion": ("onion", "कांदा", "प्याज", "kanda", "pyaz"),
    "Tomato": ("tomato", "टोमॅटो", "टमाटर", "tomato", "tamatar"),
    "Chillies": ("chilli", "मिरची", "मिर्च", "mirchi", "mirch"),
    "Brinjal": ("brinjal", "वांगी", "बैंगन", "vangi", "baingan"),
    "Sugarcane (Noble Cane)": ("sugarcane", "ऊस", "गन्ना", "us", "ganna"),
    "Wheat": ("wheat", "गहू", "गेहूं", "gahu", "gehu"),
    "Paddy (Dhan)": ("paddy", "भात", "धान", "bhat", "dhan"),
    "Maize (Makka)": ("maize", "मका", "मक्का", "maka", "makka"),
    "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)": ("gram", "हरभरा", "चना", "harbhara", "chana"),
    "Pigeon pea (red gram/arhar/tur)": ("pigeon pea", "तूर", "अरहर", "tur", "arhar"),
    "Groundnut (pea nut/mung phalli)": ("groundnut", "भुईमूग", "मूंगफली", "bhuimug", "moongfali"),
    "Mustard": ("mustard", "मोहरी", "सरसों", "mohari", "sarson"),
    "Potato": ("potato", "बटाटा", "आलू", "batata", "aloo"),
    "Pomegranate": ("pomegranate", "डाळिंब", "अनार", "dalimb", "anar"),
    "Grape": ("grapes", "द्राक्ष", "अंगूर", "draksh", "angoor"),
    "Banana": ("banana", "केळी", "केला", "keli", "kela"),
    "Mango": ("mango", "आंबा", "आम", "amba", "aam"),
    "Orange": ("orange", "संत्रा", "संतरा", "santra", "santra"),
    "Turmeric": ("turmeric", "हळद", "हल्दी", "halad", "haldi"),
    "Garlic": ("garlic", "लसूण", "लहसुन", "lasun", "lahsun"),
    "Bhindi(Okra/Ladysfinger)": ("okra", "भेंडी", "भिंडी", "bhendi", "bhindi"),
    "Cucumber": ("cucumber", "काकडी", "खीरा", "kakdi", "kheera"),
    "Cauliflower": ("cauliflower", "फुलकोबी", "फूलगोभी", "phulkobi", "phoolgobhi"),
    "Cabbage": ("cabbage", "कोबी", "पत्तागोभी", "kobi", "pattagobhi"),
    "Green Gram (Moong Bean/ Moong)": ("green gram", "मूग", "मूंग", "mug", "moong"),
    "Black Gram (urd bean)": ("black gram", "उडीद", "उड़द", "udid", "urad"),
    "Sorghum (Jowar/Great Millet)": ("jowar", "ज्वारी", "ज्वार", "jwari", "jwar"),
    "Pearl Millet (Bajra/Bulrush Millet/Spiked Millet)": ("bajra", "बाजरी", "बाजरा", "bajri", "bajra"),
    "Papaya": ("papaya", "पपई", "पपीता", "papai", "papita"),
    "Guava": ("guava", "पेरू", "अमरूद", "peru", "amrud"),
    "Watermelon": ("watermelon", "कलिंगड", "तरबूज", "kalingad", "tarbuj"),
    "Bitter Gourd": ("bitter gourd", "कारले", "करेला", "karle", "karela"),
    "Bottle Gourd": ("bottle gourd", "दुधी भोपळा", "लौकी", "dudhi bhopla", "lauki"),
    "Coriander": ("coriander", "कोथिंबीर", "धनिया", "kothimbir", "dhaniya"),
    "Ginger": ("ginger", "आले", "अदरक", "ale", "adrak"),
    "Lemon": ("lemon", "लिंबू", "नींबू", "limbu", "nimbu"),
    "Coconut": ("coconut", "नारळ", "नारियल", "naral", "nariyal"),
    "Apple": ("apple", "सफरचंद", "सेब", "safarchand", "seb"),
    "Sesame (Gingelly/Til)/Sesamum": ("sesame", "तीळ", "तिल", "til", "til"),
    "Pea (Vegetable)": ("peas", "वाटाणा", "मटर", "vatana", "matar"),
    "Capsicum": ("capsicum", "ढोबळी मिरची", "शिमला मिर्च", "dhobli mirchi", "shimla mirch"),
    "Marigold": ("marigold", "झेंडू", "गेंदा", "zendu", "genda"),
}

# key: (English pattern on corpus questions, class, English, Marathi, Hindi, romanised Marathi, romanised Hindi)
PROBLEMS = {
    "aphid": (r"aphid", "pest", "aphids", "मावा", "माहू", "mava", "mahu"),
    "thrips": (r"thrip", "pest", "thrips", "फुलकिडे", "थ्रिप्स", "fulkide", "thrips"),
    "whitefly": (r"white ?fl", "pest", "whitefly", "पांढरी माशी", "सफेद मक्खी", "pandhri mashi", "safed makkhi"),
    "jassid": (r"jassid|leaf ?hopper", "pest", "jassids", "तुडतुडे", "हरा तेला", "tudtude", "hara tela"),
    "sucking": (r"sucking", "pest", "sucking pests", "रसशोषक किडी", "रस चूसने वाले कीड़े", "rasshoshak kidi", "ras chusne wale keede"),
    "pinkbw": (r"pink ?bol", "pest", "pink bollworm", "गुलाबी बोंडअळी", "गुलाबी सुंडी", "gulabi bondali", "gulabi sundi"),
    "fruitborer": (r"fruit ?borer|shoot and fruit", "pest", "fruit borer", "फळ पोखरणारी अळी", "फल छेदक इल्ली", "fal pokharnari ali", "fal chhedak illi"),
    "podborer": (r"pod ?borer|helicoverpa", "pest", "pod borer", "घाटे अळी", "फली छेदक इल्ली", "ghate ali", "fali chhedak illi"),
    "stemborer": (r"stem ?borer|stalk ?borer|shoot ?borer", "pest", "stem borer", "खोडकिडा", "तना छेदक इल्ली", "khodkida", "tana chhedak illi"),
    "caterpillar": (r"caterpil|leaf eating|semilooper|spodoptera", "pest", "leaf eating caterpillar", "पाने खाणारी अळी", "पत्ती खाने वाली इल्ली", "pane khanari ali", "patti khane wali illi"),
    "armyworm": (r"army ?worm", "pest", "fall armyworm", "लष्करी अळी", "फॉल आर्मीवर्म इल्ली", "lashkari ali", "fall armyworm illi"),
    "fruitfly": (r"fruit ?fl", "pest", "fruit fly", "फळमाशी", "फल मक्खी", "falmashi", "fal makkhi"),
    "mites": (r"mite", "pest", "mites", "कोळी", "मकड़ी", "koli", "makdi"),
    "termite": (r"termite", "pest", "termites", "वाळवी", "दीमक", "valvi", "dimak"),
    "whitegrub": (r"white ?grub", "pest", "white grub", "हुमणी", "सफेद गिडार", "humni", "safed gidar"),
    "mealybug": (r"mealy", "pest", "mealybug", "पिठ्या ढेकूण", "मिलीबग", "pithya dhekun", "milibug"),
    "powdery": (r"powdery", "disease", "powdery mildew", "भुरी रोग", "भभूतिया रोग", "bhuri rog", "bhabhutiya rog"),
    "downy": (r"downy", "disease", "downy mildew", "केवडा रोग", "डाउनी मिल्ड्यू रोग", "kevda rog", "downy mildew rog"),
    "leafspot": (r"leaf ?spot", "disease", "leaf spot", "पानावरील ठिपके", "पत्ती धब्बा रोग", "panavaril thipke", "patti dhabba rog"),
    "blight": (r"blight", "disease", "blight", "करपा रोग", "झुलसा रोग", "karpa rog", "jhulsa rog"),
    "wilt": (r"wilt", "disease", "wilt", "मर रोग", "उकठा रोग", "mar rog", "ukatha rog"),
    "rootrot": (r"root ?rot|collar ?rot|rhizome rot|stem rot", "disease", "root rot", "मूळकुज", "जड़ सड़न", "mulkuj", "jad sadan"),
    "leafcurl": (r"leaf ?curl", "disease", "leaf curl", "पाने मुरडणे", "पत्ती मरोड़ रोग", "pane murdane", "patti marod rog"),
    "mosaic": (r"mosaic", "disease", "yellow mosaic", "पिवळा मोझॅक", "पीला मोजेक रोग", "pivla mosaic", "peela mosaic rog"),
    "rust": (r"rust", "disease", "rust", "तांबेरा रोग", "रतुआ रोग", "tambera rog", "ratua rog"),
    "fertilizer": (r"fertili|nutrient|manure|\bdose\b", "fertilizer", "", "", "", "", ""),
    "yellowing": (r"yellow", "yellowing", "", "", "", "", ""),
    "weed": (r"weed", "weed", "", "", "", "", ""),
    "variety": (r"variet", "variety", "", "", "", "", ""),
    "flowerdrop": (r"flower ?drop|flower dropping|flower fall|fruit drop", "flowerdrop", "", "", "", "", ""),
}

# templates per class and language: c = crop, p = problem
TEMPLATES = {
    "pest": {
        "mr": ["{c} पिकावर {p} आला आहे उपाय सांगा", "{c} पिकावरील {p} साठी कोणती फवारणी करावी", "{c} पिकातील {p} बंदोबस्त कसा करावा"],
        "hi": ["{c} में {p} का इलाज कैसे करें", "{c} की फसल में {p} का उपाय बताइए", "{c} में {p} के लिए कौन सी दवा डालें"],
        "en": ["how to control {p} in {c}", "{p} in {c} what to spray", "{c} {p} remedy"],
        "mr_rom": ["{c} pikavar {p} upay sanga", "{c} pikavar {p} sathi konti favarni karavi"],
        "hi_rom": ["{c} me {p} ka ilaj batao", "{c} ki fasal me {p} ki dawa batao"],
    },
    "fertilizer": {
        "mr": ["{c} पिकाला खत किती द्यावे", "{c} पिकासाठी कोणते खत द्यावे"],
        "hi": ["{c} में खाद कब और कितनी डालें", "{c} में कौन सी खाद कितनी डालें"],
        "en": ["fertilizer dose for {c}", "which fertilizer to apply in {c}"],
        "mr_rom": ["{c} pikasathi khat konte dyave"],
        "hi_rom": ["{c} me khad kab aur kitni dale"],
    },
    "yellowing": {
        "mr": ["{c} पिकाची पाने पिवळी पडत आहेत उपाय सांगा"],
        "hi": ["{c} की पत्तियां पीली पड़ रही हैं क्या करें"],
        "en": ["yellowing of leaves in {c}", "{c} leaves turning yellow what to do"],
        "mr_rom": ["{c} pikachi pane pivli padat ahet upay sanga"],
        "hi_rom": ["{c} ki pattiyan peeli pad rahi hain kya kare"],
    },
    "weed": {
        "mr": ["{c} पिकात तण काढण्यासाठी काय करावे"],
        "hi": ["{c} में खरपतवार की रोकथाम कैसे करें"],
        "en": ["weed control in {c}"],
        "mr_rom": ["{c} pikat tan upay sanga"],
        "hi_rom": ["{c} me kharpatwar ki dawa batao"],
    },
    "variety": {
        "mr": ["{c} पिकाचे चांगले वाण कोणते आहेत"],
        "hi": ["{c} की अच्छी किस्में कौन सी हैं"],
        "en": ["improved varieties of {c}", "best variety of {c}"],
        "mr_rom": ["{c} pikache changle van konte ahet"],
        "hi_rom": ["{c} ki achhi kisme kaun si hain"],
    },
    "flowerdrop": {
        "mr": ["{c} पिकात फुलगळ थांबवण्यासाठी उपाय सांगा"],
        "hi": ["{c} में फूल झड़ने से रोकने का उपाय बताइए"],
        "en": ["flower drop in {c} remedy"],
        "mr_rom": ["{c} pikat fulgal thambvanyasathi upay sanga"],
        "hi_rom": ["{c} me phool jhadne par kya kare"],
    },
}
TEMPLATES["disease"] = TEMPLATES["pest"]

# Words that say nothing about WHICH problem (question words, "control", "remedy", "crop", case endings).
# They are ignored when matching a typed question to a prepared one.
GENERIC = set("""
पिकावर पिकावरील पिकात पिकासाठी पिकाची पिकाचे पिकातील पिकाला पीक पिक पिकाला मध्ये वर साठी ला ची चे चा नियंत्रण बंदोबस्त उपाय उपाययोजना कसे कसा कशी
करावे करावी करावा कोणती कोणते कोणता फवारणी औषध सांगा आहे आहेत आली आला लागली लागला द्यावे रोग किडी कीड अळी
फसल में की का के नियंत्रण उपाय इलाज दवा दवाई कौन सी कैसे करें बताइए बताएं डालें लिए समस्या रोकथाम उपचार बचाव रोग अच्छी कब कितनी रोकने से पर
कीट कीड़े इल्ली लगी लगा है हैं वाले
control controlling remedy remedies spray spraying treatment management manage how what which in of for to the
crop crops problem solution disease pest pests insect attack
var pikavar pikavaril pikat pikasathi pikachi pikache pikala madhye sathi upay niyantran kasa kase karave karavi favarni aushadh me ki ka
ke fasal ilaj dawa dava kaise kare karen upchar bachav rog keet keede kida ali illi lagli lagi hai hain ahe sanga batao achhi kab aur kitni par kya
""".split())


def _name_tokens(name: str) -> list[str]:
    return name.lower().split()


# Marathi/Hindi stem forms that differ from the plain name (कापूस -> कापसावर, ऊस -> उसाला, गहू -> गव्हावर).
OTHER_FORMS = {
    "Cotton (Kapas)": ["कापसा", "कापसाच", "kapsa", "kapas"],
    "Sugarcane (Noble Cane)": ["उसा", "उसाच", "usa", "us"],
    "Wheat": ["गव्ह", "गहु", "gavha", "gehun", "gahu"],
    "Pigeon pea (red gram/arhar/tur)": ["तुरी", "turi"],
    "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)": ["हरभऱ्या", "हरभर्या", "चने", "harbharya", "chane"],
    "Brinjal": ["वांग्या", "वांग", "vangya", "baigan"],
    "Mango": ["आंब्या", "ambya", "aambya"],
    "Banana": ["केळ", "केले", "kel"],
    "Groundnut (pea nut/mung phalli)": ["भुईमुगा", "bhuimuga", "moongphali"],
    "Turmeric": ["हळदी", "haladi"],
    "Garlic": ["लसणा", "lasna"],
    "Potato": ["बटाट्या", "batatya", "alu"],
    "Grape": ["द्राक्षा", "draksha", "grape"],
    "Onion": ["कांद्या", "kandya", "pyaj"],
    "Paddy (Dhan)": ["भाता", "धान्य", "rice", "bhata"],
    "Maize (Makka)": ["मक्या", "makya", "corn"],
    "Soybean (bhat)": ["सोयाबिन", "soybean", "soyabin"],
    "Chillies": ["मिरच्या", "mirchya", "chilli", "chili"],
    "Tomato": ["टोमॅटो", "टमाटे", "tamatar"],
    "Lemon": ["लिंबा", "limba"],
    "Orange": ["संत्र्या", "santrya"],
    "Bhindi(Okra/Ladysfinger)": ["भेंडीव", "bhindi", "bhendi", "ladyfinger"],
}

# crop label -> list of names (each a list of words), in all forms
CROP_NAMES = {label: [_name_tokens(n) for n in set(names) | set(OTHER_FORMS.get(label, []))]
              for label, names in CROPS.items()}
