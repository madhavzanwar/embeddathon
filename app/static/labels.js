// Crop and state names for the filter chips: [Marathi, Hindi]. Fixed list, no model.
// DRAFT names by the developer: owner to review before submission. Keys are the exact KCC labels.
// Labels not listed here show the KCC English label without its bracket.
const CROP_NAMES = {
  "Paddy (Dhan)":["भात","धान"], "Wheat":["गहू","गेहूं"], "Cotton (Kapas)":["कापूस","कपास"], "Onion":["कांदा","प्याज"],
  "Chillies":["मिरची","मिर्च"], "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)":["हरभरा","चना"], "Tomato":["टोमॅटो","टमाटर"],
  "Brinjal":["वांगी","बैंगन"], "Sugarcane (Noble Cane)":["ऊस","गन्ना"], "Bhindi(Okra/Ladysfinger)":["भेंडी","भिंडी"],
  "Pigeon pea (red gram/arhar/tur)":["तूर","अरहर"], "Soybean (bhat)":["सोयाबीन","सोयाबीन"], "Maize (Makka)":["मका","मक्का"],
  "Mango":["आंबा","आम"], "Apple":["सफरचंद","सेब"], "Green Gram (Moong Bean/ Moong)":["मूग","मूंग"],
  "Groundnut (pea nut/mung phalli)":["भुईमूग","मूंगफली"], "Potato":["बटाटा","आलू"], "Mustard":["मोहरी","सरसों"],
  "Banana":["केळी","केला"], "Pomegranate":["डाळिंब","अनार"], "Cucumber":["काकडी","खीरा"], "Bitter Gourd":["कारले","करेला"],
  "Watermelon":["कलिंगड","तरबूज"], "Papaya":["पपई","पपीता"], "Cauliflower":["फुलकोबी","फूलगोभी"], "Garlic":["लसूण","लहसुन"],
  "Black Gram (urd bean)":["उडीद","उड़द"], "Turmeric":["हळद","हल्दी"], "Bottle Gourd":["दुधी भोपळा","लौकी"],
  "Coconut":["नारळ","नारियल"], "Sorghum (Jowar/Great Millet)":["ज्वारी","ज्वार"], "Orange":["संत्री","संतरा"],
  "Pea (Vegetable)":["वाटाणा","मटर"], "Guava":["पेरू","अमरूद"], "Bovine(Cow,Buffalo)":["गाय-म्हैस","गाय-भैंस"],
  "Citrus":["लिंबूवर्गीय फळे","नींबू वर्गीय फल"], "Ginger":["आले","अदरक"], "Coriander":["कोथिंबीर","धनिया"],
  "Pearl Millet (Bajra/Bulrush Millet/Spiked Millet)":["बाजरी","बाजरा"], "Lemon":["लिंबू","नींबू"], "Drum Stick":["शेवगा","सहजन"],
  "Sesame (Gingelly/Til)/Sesamum":["तीळ","तिल"], "Marigold":["झेंडू","गेंदा"], "Pumpkin":["भोपळा","कद्दू"],
};
const STATE_NAMES = {
  "Maharashtra":["महाराष्ट्र","महाराष्ट्र"], "Madhya Pradesh":["मध्य प्रदेश","मध्य प्रदेश"], "Odisha":["ओडिशा","ओडिशा"],
  "Uttar Pradesh":["उत्तर प्रदेश","उत्तर प्रदेश"], "Rajasthan":["राजस्थान","राजस्थान"], "Bihar":["बिहार","बिहार"],
  "Andhra Pradesh":["आंध्र प्रदेश","आंध्र प्रदेश"], "Haryana":["हरियाणा","हरियाणा"], "Karnataka":["कर्नाटक","कर्नाटक"],
  "Himachal Pradesh":["हिमाचल प्रदेश","हिमाचल प्रदेश"], "Assam":["आसाम","असम"], "Jammu And Kashmir":["जम्मू आणि काश्मीर","जम्मू और कश्मीर"],
  "Tamilnadu":["तमिळनाडू","तमिलनाडु"], "Kerala":["केरळ","केरल"], "Punjab":["पंजाब","पंजाब"], "Gujarat":["गुजरात","गुजरात"],
  "West Bengal":["पश्चिम बंगाल","पश्चिम बंगाल"], "Chhattisgarh":["छत्तीसगड","छत्तीसगढ़"], "Manipur":["मणिपूर","मणिपुर"],
  "Telangana":["तेलंगणा","तेलंगाना"], "Tripura":["त्रिपुरा","त्रिपुरा"], "Uttarakhand":["उत्तराखंड","उत्तराखंड"],
  "Jharkand":["झारखंड","झारखंड"], "Delhi":["दिल्ली","दिल्ली"],
};
function labelFor(kind, v, lang) {
  const m = (kind === "crop" ? CROP_NAMES : STATE_NAMES)[v];
  if (m && lang !== "en") return m[lang === "mr" ? 0 : 1];
  return v.replace(/\s*\(.*$/, "");
}

// Curated multilingual crop glossary derived directly from app/agri_words.py (CROPS, OTHER_FORMS, KCC labels)
// and CROP_NAMES above. Draft developer labels; fixed rule-based lookup only (no model or translation).
const CROP_GLOSSARY = [
  { key: "Cotton (Kapas)", en: "Cotton", mr: "कापूस", hi: "कपास", aliases: ["cotton", "कापूस", "कपास", "kapus", "kapas", "कापसा", "कापसाच", "kapsa"] },
  { key: "Soybean (bhat)", en: "Soybean", mr: "सोयाबीन", hi: "सोयाबीन", aliases: ["soybean", "सोयाबीन", "soyabean", "सोयाबिन", "soyabin"] },
  { key: "Onion", en: "Onion", mr: "कांदा", hi: "प्याज", aliases: ["onion", "कांदा", "प्याज", "kanda", "pyaz", "कांद्या", "kandya", "pyaj"] },
  { key: "Tomato", en: "Tomato", mr: "टोमॅटो", hi: "टमाटर", aliases: ["tomato", "टोमॅटो", "टमाटर", "tamatar", "टमाटे"] },
  { key: "Chillies", en: "Chilli", mr: "मिरची", hi: "मिर्च", aliases: ["chillies", "chilli", "chili", "मिरची", "मिर्च", "mirchi", "mirch", "मिरच्या", "mirchya"] },
  { key: "Brinjal", en: "Brinjal", mr: "वांगी", hi: "बैंगन", aliases: ["brinjal", "वांगी", "बैंगन", "vangi", "baingan", "वांग्या", "वांग", "vangya", "baigan"] },
  { key: "Sugarcane (Noble Cane)", en: "Sugarcane", mr: "ऊस", hi: "गन्ना", aliases: ["sugarcane", "noble cane", "ऊस", "गन्ना", "us", "ganna", "उसा", "उसाच", "usa"] },
  { key: "Wheat", en: "Wheat", mr: "गहू", hi: "गेहूं", aliases: ["wheat", "गहू", "गेहूं", "gahu", "gehu", "गव्ह", "गहु", "gavha", "gehun"] },
  { key: "Paddy (Dhan)", en: "Paddy", mr: "भात", hi: "धान", aliases: ["paddy", "भात", "धान", "bhat", "dhan", "भाता", "धान्य", "rice", "bhata"] },
  { key: "Maize (Makka)", en: "Maize", mr: "मका", hi: "मक्का", aliases: ["maize", "मका", "मक्का", "maka", "makka", "मक्या", "makya", "corn"] },
  { key: "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)", en: "Gram", mr: "हरभरा", hi: "चना", aliases: ["bengal gram", "chick pea", "chickpea", "kabuli", "gram", "हरभरा", "चना", "harbhara", "chana", "हरभऱ्या", "हरभर्या", "चने", "harbharya", "chane"] },
  { key: "Pigeon pea (red gram/arhar/tur)", en: "Pigeon pea", mr: "तूर", hi: "अरहर", aliases: ["pigeon pea", "red gram", "तूर", "अरहर", "tur", "arhar", "तुरी", "turi"] },
  { key: "Groundnut (pea nut/mung phalli)", en: "Groundnut", mr: "भुईमूग", hi: "मूंगफली", aliases: ["groundnut", "pea nut", "peanut", "mung phalli", "भुईमूग", "मूंगफली", "bhuimug", "moongfali", "भुईमुगा", "bhuimuga", "moongphali"] },
  { key: "Mustard", en: "Mustard", mr: "मोहरी", hi: "सरसों", aliases: ["mustard", "मोहरी", "सरसों", "mohari", "sarson"] },
  { key: "Potato", en: "Potato", mr: "बटाटा", hi: "आलू", aliases: ["potato", "बटाटा", "आलू", "batata", "aloo", "बटाट्या", "batatya", "alu"] },
  { key: "Pomegranate", en: "Pomegranate", mr: "डाळिंब", hi: "अनार", aliases: ["pomegranate", "डाळिंब", "अनार", "dalimb", "anar"] },
  { key: "Grape", en: "Grapes", mr: "द्राक्ष", hi: "अंगूर", aliases: ["grapes", "grape", "द्राक्ष", "अंगूर", "draksh", "angoor", "द्राक्षा", "draksha"] },
  { key: "Banana", en: "Banana", mr: "केळी", hi: "केला", aliases: ["banana", "केळी", "केला", "keli", "kela", "केळ", "केले", "kel"] },
  { key: "Mango", en: "Mango", mr: "आंबा", hi: "आम", aliases: ["mango", "आंबा", "आम", "amba", "aam", "आंब्या", "ambya", "aambya"] },
  { key: "Orange", en: "Orange", mr: "संत्रा", hi: "संतरा", aliases: ["orange", "संत्रा", "संत्री", "संतरा", "santra", "संत्र्या", "santrya"] },
  { key: "Turmeric", en: "Turmeric", mr: "हळद", hi: "हल्दी", aliases: ["turmeric", "हळद", "हल्दी", "halad", "haldi", "हळदी", "haladi"] },
  { key: "Garlic", en: "Garlic", mr: "लसूण", hi: "लहसुन", aliases: ["garlic", "लसूण", "लहसुन", "lasun", "lahsun", "लसणा", "lasna"] },
  { key: "Bhindi(Okra/Ladysfinger)", en: "Okra", mr: "भेंडी", hi: "भिंडी", aliases: ["okra", "ladysfinger", "ladyfinger", "भेंडी", "भिंडी", "bhendi", "bhindi", "भेंडीव"] },
  { key: "Cucumber", en: "Cucumber", mr: "काकडी", hi: "खीरा", aliases: ["cucumber", "काकडी", "खीरा", "kakdi", "kheera"] },
  { key: "Cauliflower", en: "Cauliflower", mr: "फुलकोबी", hi: "फूलगोभी", aliases: ["cauliflower", "फुलकोबी", "फूलगोभी", "phulkobi", "phoolgobhi"] },
  { key: "Cabbage", en: "Cabbage", mr: "कोबी", hi: "पत्तागोभी", aliases: ["cabbage", "कोबी", "पत्तागोभी", "kobi", "pattagobhi"] },
  { key: "Green Gram (Moong Bean/ Moong)", en: "Green gram", mr: "मूग", hi: "मूंग", aliases: ["green gram", "moong bean", "मूग", "मूंग", "mug", "moong"] },
  { key: "Black Gram (urd bean)", en: "Black gram", mr: "उडीद", hi: "उड़द", aliases: ["black gram", "urd bean", "उडीद", "उड़द", "udid", "urad"] },
  { key: "Sorghum (Jowar/Great Millet)", en: "Jowar", mr: "ज्वारी", hi: "ज्वार", aliases: ["sorghum", "great millet", "jowar", "ज्वारी", "ज्वार", "jwari", "jwar"] },
  { key: "Pearl Millet (Bajra/Bulrush Millet/Spiked Millet)", en: "Bajra", mr: "बाजरी", hi: "बाजरा", aliases: ["pearl millet", "bulrush millet", "spiked millet", "bajra", "बाजरी", "बाजरा", "bajri"] },
  { key: "Papaya", en: "Papaya", mr: "पपई", hi: "पपीता", aliases: ["papaya", "पपई", "पपीता", "papai", "papita"] },
  { key: "Guava", en: "Guava", mr: "पेरू", hi: "अमरूद", aliases: ["guava", "पेरू", "अमरूद", "peru", "amrud"] },
  { key: "Watermelon", en: "Watermelon", mr: "कलिंगड", hi: "तरबूज", aliases: ["watermelon", "कलिंगड", "तरबूज", "kalingad", "tarbuj"] },
  { key: "Bitter Gourd", en: "Bitter gourd", mr: "कारले", hi: "करेला", aliases: ["bitter gourd", "कारले", "करेला", "karle", "karela"] },
  { key: "Bottle Gourd", en: "Bottle gourd", mr: "दुधी भोपळा", hi: "लौकी", aliases: ["bottle gourd", "दुधी भोपळा", "लौकी", "dudhi bhopla", "lauki"] },
  { key: "Coriander", en: "Coriander", mr: "कोथिंबीर", hi: "धनिया", aliases: ["coriander", "कोथिंबीर", "धनिया", "kothimbir", "dhaniya"] },
  { key: "Ginger", en: "Ginger", mr: "आले", hi: "अदरक", aliases: ["ginger", "आले", "अदरक", "ale", "adrak"] },
  { key: "Lemon", en: "Lemon", mr: "लिंबू", hi: "नींबू", aliases: ["lemon", "लिंबू", "नींबू", "limbu", "nimbu", "लिंबा", "limba"] },
  { key: "Coconut", en: "Coconut", mr: "नारळ", hi: "नारियल", aliases: ["coconut", "नारळ", "नारियल", "naral", "nariyal"] },
  { key: "Apple", en: "Apple", mr: "सफरचंद", hi: "सेब", aliases: ["apple", "सफरचंद", "सेब", "safarchand", "seb"] },
  { key: "Sesame (Gingelly/Til)/Sesamum", en: "Sesame", mr: "तीळ", hi: "तिल", aliases: ["sesame", "gingelly", "sesamum", "तीळ", "तिल", "til"] },
  { key: "Pea (Vegetable)", en: "Peas", mr: "वाटाणा", hi: "मटर", aliases: ["peas", "pea", "वाटाणा", "मटर", "vatana", "matar"] },
  { key: "Capsicum", en: "Capsicum", mr: "ढोबळी मिरची", hi: "शिमला मिर्च", aliases: ["capsicum", "ढोबळी मिरची", "शिमला मिर्च", "dhobli mirchi", "shimla mirch"] },
  { key: "Marigold", en: "Marigold", mr: "झेंडू", hi: "गेंदा", aliases: ["marigold", "झेंडू", "गेंदा", "zendu", "genda"] },
  { key: "Citrus", en: "Citrus", mr: "लिंबूवर्गीय फळे", hi: "नींबू वर्गीय फल", aliases: ["citrus", "लिंबूवर्गीय फळे", "नींबू वर्गीय फल"] },
  { key: "Drum Stick", en: "Drum Stick", mr: "शेवगा", hi: "सहजन", aliases: ["drum stick", "drumstick", "शेवगा", "सहजन"] },
  { key: "Pumpkin", en: "Pumpkin", mr: "भोपळा", hi: "कद्दू", aliases: ["pumpkin", "भोपळा", "कद्दू"] },
];

const _CROP_NORM = s => (s || "").normalize("NFC")
  .replace(/अॅ/g, "ॲ").replace(/अॉ/g, "ऑ").replace(/आॅ/g, "ऑ").replace(/अा/g, "आ")
  .replace(/\u093c/g, "").toLowerCase();
const _CROP_TOKEN = /[\w\u0900-\u0963\u0966-\u097F\u200c\u200d]+/g;
const _EN_PRONOUN_BEFORE_US = new Set(["tell", "give", "help", "for", "with", "ask", "show", "let", "to", "of", "in", "by", "from", "about"]);

function _cropWordMatch(aliasWord, token, prevToken, uiLang) {
  if (aliasWord === "us" && (uiLang === "en" || _EN_PRONOUN_BEFORE_US.has(prevToken || ""))) return false;
  if (aliasWord === token) return true;
  if (/^[a-z]+$/.test(aliasWord) && /^[a-z]+$/.test(token)) {
    return token === aliasWord + "s" || token === aliasWord + "es";
  }
  if (/[\u0900-\u097F]/.test(aliasWord) && /[\u0900-\u097F]/.test(token)) {
    return aliasWord.length >= 3 && token.startsWith(aliasWord);
  }
  return false;
}

const _CROP_PATTERNS = CROP_GLOSSARY.flatMap(entry =>
  entry.aliases.map(raw => {
    const words = _CROP_NORM(raw).match(_CROP_TOKEN) || [];
    return { entry, words };
  })
).filter(p => p.words.length > 0).sort((a, b) => b.words.length - a.words.length);

function recognizeCrops(text, uiLang = "en") {
  const words = _CROP_NORM(text).match(_CROP_TOKEN) || [];
  if (!words.length) return [];
  const used = new Array(words.length).fill(false);
  const hits = [];
  const seen = new Set();
  for (const pat of _CROP_PATTERNS) {
    const len = pat.words.length;
    for (let i = 0; i <= words.length - len; i++) {
      let overlap = false;
      for (let j = 0; j < len; j++) { if (used[i + j]) { overlap = true; break; } }
      if (overlap) continue;
      let ok = true;
      for (let j = 0; j < len; j++) {
        if (!_cropWordMatch(pat.words[j], words[i + j], words[i + j - 1], uiLang)) { ok = false; break; }
      }
      if (ok) {
        for (let j = 0; j < len; j++) used[i + j] = true;
        if (!seen.has(pat.entry.key)) {
          seen.add(pat.entry.key);
          hits.push({ idx: i, entry: pat.entry });
        }
      }
    }
  }
  hits.sort((a, b) => a.idx - b.idx);
  return hits.map(h => h.entry);
}
