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
