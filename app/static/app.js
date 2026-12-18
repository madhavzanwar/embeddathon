// UI strings in Marathi / Hindi / English (+ draft Gujarati / Punjabi / Tamil / Telugu / Odia / Bengali pending native-speaker check).
// DRAFT translations by the developer: owner to review before submission.
// more / less / mon (month names) added 16 Dec for the card date column: also drafts.
const LANG_LABELS = {mr:"मराठी", hi:"हिन्दी", en:"English", gu:"ગુજરાતી", pa:"ਪੰਜਾਬੀ", ta:"தமிழ்", te:"తెలుగు", or:"ଓଡ଼ିଆ", bn:"বাংলা"};
const mkCodes = c => ({
  Prepared: d => c.Prepared.replace("{d}", () => d ?? ""),
  ApiEnded: () => c.ApiEnded,
  ApiUnavailable: () => c.ApiUnavailable,
  RateLimited: () => c.RateLimited,
  NotConfigured: () => c.NotConfigured,
  BudgetExhausted: () => c.BudgetExhausted,
  Saved: d => c.Saved.replace("{d}", () => d ?? ""),
  Similar: (d, q) => c.Similar.replace("{d}", () => d ?? "").replace("{q}", () => q ?? ""),
});
const mkT = o => ({
  ...o,
  lang: LANG_LABELS,
  diff: n => n ? o.diff.replace("{n}", n) : "",
  same: (n, y) => o.same.replace("{n}", n).replace("{y}", () => y ?? ""),
  codes: mkCodes(o.codes),
});
const T = {
  mr: {title:"किसान सवाल", home:"मुख्य पान", sub:"कृषी कॉल सेंटरने इतर शेतकऱ्यांना दिलेली खरी जुनी उत्तरे पहा.", label:"तुमची अडचण लिहा", go:"उत्तरे शोधा",
       ex:"उदाहरणे:", note:"ही जुनी उत्तरे आहेत. फवारणीपूर्वी कृषी विज्ञान केंद्राकडून किंवा 1800-180-1551 वर फोन करून खात्री करा.",
       back:"मागे", m:"सर्वोत्तम उत्तरे", w:"फक्त शब्द", asked:"विचारलेला प्रश्न", date:"तारीख", nsTitle:"आम्हाला खात्री नाही",
       nsText:"या प्रश्नाचे जवळचे उत्तर सापडले नाही. चुकीचा सल्ला देण्यापेक्षा कृषी कॉल सेंटरला फोन करा.", call:"1800-180-1551 वर फोन करा",
       diff:n=>n?`यातील ${n} उत्तरे फक्त शब्द-शोधात आली नाहीत.`:"", nores:"काही सापडले नाही.", loading:"शोधत आहे…",
       lang:LANG_LABELS, same:(n,y)=>`${n} जुन्या कॉलमध्ये असाच सल्ला${y}`, dose:"मात्रा दिली आहे: लेबलवर तपासा", weakTitle:"हे तुमच्या अडचणीचे नेमके उत्तर असेलच असे नाही", weakText:"मिळतीजुळती जुनी उत्तरे खाली आहेत, पण खात्री कमी आहे. पीक निवडा किंवा फोन करा.", pickCrop:"पीक:", pickState:"राज्य:", all:"सर्व", ansLang:"उत्तराची भाषा", sugg:"थेट अर्थ-शोध आता बंद आहे. हे तयार प्रश्न अजूनही अर्थावरून शोधता येतात:",
        more:"पूर्ण उत्तर वाचा", less:"कमी दाखवा", mon:["जाने","फेब्रु","मार्च","एप्रि","मे","जून","जुलै","ऑग","सप्टें","ऑक्टो","नोव्हें","डिसें"],
        cropDraft:"मसुदा शब्दकोश (पडताळणी बाकी)", cropCand:"अंदाजित स्पेलिंग (पडताळणी बाकी) · उपलब्ध नावे", cropTap:"माहितीसाठी शब्दावर टॅप करा",
        cropSrc:"स्रोत", cropSt:"स्थिती", cropPending:"मसुदा (पडताळणी बाकी)",
        codes:{Prepared:d=>`थेट अर्थ-शोध आता उपलब्ध नाही. हा प्रश्न आधीच तयार ठेवला होता: Param 2 ने तो ${d} रोजी संख्यांमध्ये बदलला, म्हणून हे खरे अर्थ-शोध निकाल आहेत.`, ApiEnded:()=>"थेट अर्थ-शोध संपला आहे (17 डिसेंबर 2026). तयार प्रश्न अजून चालतात; इतर प्रश्नांसाठी शब्द-शोध.", ApiUnavailable:()=>"अर्थावरून शोध आत्ता उपलब्ध नाही. शब्द-शोध चालू आहे.", RateLimited:()=>"खूप विनंत्या आल्या. थोडे थांबून पुन्हा प्रयत्न करा.", NotConfigured:()=>"अर्थावरून शोध अजून सुरू केलेला नाही.", BudgetExhausted:()=>"अर्थावरून शोधाची मर्यादा संपली आहे. तयार प्रश्न अजून चालतात; इतर प्रश्नांसाठी शब्द-शोध.", Saved:d=>`थेट शोध उपलब्ध नाही. हा ${d} रोजी जतन केलेला खरा निकाल आहे.`, Similar:(d,q)=>`थेट अर्थ-शोध आता उपलब्ध नाही. तुमच्या प्रश्नाशी सर्वात जुळणाऱ्या तयार प्रश्नाचे अर्थ-शोध निकाल दाखवत आहोत: "${q}" (Param 2 ने तो ${d} रोजी संख्यांमध्ये बदलला).`}},
  hi: {title:"किसान सवाल", home:"होम", sub:"किसान कॉल सेंटर ने दूसरे किसानों को दिए असली पुराने जवाब देखें.", label:"अपनी समस्या लिखें", go:"जवाब खोजें",
       ex:"उदाहरण:", note:"ये पुराने जवाब हैं. छिड़काव से पहले कृषि विज्ञान केंद्र से या 1800-180-1551 पर फोन करके पक्का करें.",
       back:"वापस", m:"सबसे मिलते उत्तर", w:"सिर्फ शब्द", asked:"पूछा गया सवाल", date:"तारीख", nsTitle:"हमें पक्का नहीं पता",
       nsText:"इस सवाल का नज़दीकी जवाब नहीं मिला. गलत सलाह देने से बेहतर है कि कॉल सेंटर को फोन करें.", call:"1800-180-1551 पर फोन करें",
       diff:n=>n?`इनमें से ${n} जवाब सिर्फ शब्द-खोज में नहीं आए.`:"", nores:"कुछ नहीं मिला.", loading:"खोज रहे हैं…",
       lang:LANG_LABELS, same:(n,y)=>`${n} पुराने कॉल में ऐसी ही सलाह${y}`, dose:"मात्रा दी है: लेबल पर जांचें", weakTitle:"हो सकता है यह आपकी समस्या का सही जवाब न हो", weakText:"मिलते-जुलते पुराने जवाब नीचे हैं, पर भरोसा कम है. फसल चुनें या फोन करें.", pickCrop:"फसल:", pickState:"राज्य:", all:"सभी", ansLang:"जवाब की भाषा", sugg:"सीधी मतलब-खोज अभी बंद है. ये तैयार सवाल अब भी मतलब से खोजे जा सकते हैं:",
        more:"पूरा जवाब पढ़ें", less:"कम दिखाएँ", mon:["जन","फ़र","मार्च","अप्रै","मई","जून","जुल","अग","सित","अक्टू","नव","दिस"],
        cropDraft:"मसौदा शब्दावली (समीक्षा बाकी)", cropCand:"संभावित वर्तनी (समीक्षा बाकी) · उपलब्ध नाम", cropTap:"विवरण देखने के लिए टैप करें",
        cropSrc:"स्रोत", cropSt:"स्थिति", cropPending:"मसौदा (समीक्षा बाकी)",
        codes:{Prepared:d=>`सीधी मतलब-खोज अभी उपलब्ध नहीं है. यह सवाल पहले से तैयार था: Param 2 ने इसे ${d} को संख्याओं में बदला, इसलिए ये असली मतलब-खोज नतीजे हैं.`, ApiEnded:()=>"सीधी मतलब-खोज बंद हो चुकी है (17 दिसंबर 2026). तैयार सवाल अब भी चलते हैं; बाकी सवालों के लिए शब्द-खोज.", ApiUnavailable:()=>"मतलब से खोज अभी उपलब्ध नहीं है. शब्द-खोज चल रही है.", RateLimited:()=>"बहुत ज़्यादा अनुरोध आए. थोड़ा रुककर फिर कोशिश करें.", NotConfigured:()=>"मतलब से खोज अभी शुरू नहीं की गई है.", BudgetExhausted:()=>"मतलब से खोज की सीमा खत्म हो गई है. तैयार सवाल अब भी चलते हैं; बाकी सवालों के लिए शब्द-खोज.", Saved:d=>`सीधी खोज उपलब्ध नहीं है. यह ${d} को सहेजा गया असली नतीजा है.`, Similar:(d,q)=>`सीधी मतलब-खोज अभी उपलब्ध नहीं है. आपके सवाल से सबसे मिलते तैयार सवाल के मतलब-खोज नतीजे दिखा रहे हैं: "${q}" (Param 2 ने इसे ${d} को संख्याओं में बदला).`}},
  en: {title:"Kisan Sawal", home:"Home", sub:"See real past answers the Kisan Call Centre gave other farmers with the same problem.", label:"Write your problem", go:"Find answers",
       ex:"Examples:", note:"These are old answers. Before spraying, confirm with your Krishi Vigyan Kendra or call 1800-180-1551.",
       back:"Back", m:"Best matches", w:"Words only", asked:"Question asked", date:"Date", nsTitle:"We are not sure",
       nsText:"We did not find a close answer to this. A wrong tip can harm your crop, so please call the Kisan Call Centre.", call:"Call 1800-180-1551",
       diff:n=>n?`${n} of these were missed by word search alone.`:"", nores:"Nothing found.", loading:"Searching…",
       lang:LANG_LABELS, same:(n,y)=>`Same advice in ${n} past calls${y}`, dose:"Has a dose: check the product label", weakTitle:"These may not match your problem", weakText:"Similar past answers are below, but we are less sure. Pick your crop, or call.", pickCrop:"Crop:", pickState:"State:", all:"All", ansLang:"Answer language", sugg:"Live meaning search is closed now. These prepared questions still get a meaning search:",
       more:"Read full answer", less:"Show less", mon:["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],
       cropDraft:"Draft glossary · pending review", cropCand:"Input spelling pending review · attested names", cropTap:"Tap a chip for language & source",
       cropSrc:"Source", cropSt:"Status", cropPending:"draft (pending human review)",
       codes:{}},
  gu: mkT({"title": "કિસાન સવાલ", "sub": "કૃષિ કોલ સેન્ટરે બીજા ખેડૂતોને આપેલા સાચા જૂના જવાબો જુઓ.", "label": "તમારી સમસ્યા લખો", "go": "જવાબો શોધો", "ex": "ઉદાહરણો:", "note": "આ જૂના જવાબો છે. છંટકાવ કરતા પહેલા કૃષિ વિજ્ઞાન કેન્દ્રમાંથી અથવા 1800-180-1551 પર ફોન કરીને ખાતરી કરો.", "back": "પાછા", "home": "મુખ્ય પાનું", "m": "શ્રેષ્ઠ જવાબો", "w": "ફક્ત શબ્દો", "asked": "પૂછેલો સવાલ", "date": "તારીખ", "nsTitle": "અમને ખાતરી નથી", "nsText": "આ સવાલનો નજીકનો જવાબ મળ્યો નથી. ખોટી સલાહ આપવા કરતાં કૃષિ કોલ સેન્ટરને ફોન કરવો સારું છે.", "call": "1800-180-1551 પર ફોન કરો", "diff": "આમાંથી {n} જવાબો ફક્ત શબ્દ-શોધમાં આવ્યા ન હતા.", "nores": "કંઈ મળ્યું નથી.", "loading": "શોધી રહ્યા છીએ…", "same": "{n} જૂના કોલમાં આવી જ સલાહ{y}", "dose": "માત્રા આપેલી છે: લેબલ પર તપાસો", "weakTitle": "આ તમારી સમસ્યાનો બરાબર જવાબ ન પણ હોય", "weakText": "મળતા આવતા જૂના જવાબો નીચે છે, પણ ખાતરી ઓછી છે. પાક પસંદ કરો અથવા ફોન કરો.", "pickCrop": "પાક:", "pickState": "રાજ્ય:", "all": "બધા", "ansLang": "જવાબની ભાષા", "sugg": "સીધી અર્થ-શોધ અત્યારે બંધ છે. આ તૈયાર સવાલો હજુ પણ અર્થથી શોધી શકાય છે:", "more": "પૂરો જવાબ વાંચો", "less": "ઓછું બતાવો", "mon": ["જાન્યુ", "ફેબ્રુ", "માર્ચ", "એપ્રિ", "મે", "જૂન", "જુલા", "ઓગ", "સપ્ટે", "ઓક્ટો", "નવે", "ડિસે"], "cropDraft": "મુસદ્દા શબ્દકોશ (ચકાસણી બાકી)", "cropCand": "અંદાજિત જોડણી (ચકાસણી બાકી) · ઉપલબ્ધ નામો", "cropTap": "ભાષા અને સ્ત્રોત જોવા માટે શબ્દ પર ટૅપ કરો", "cropSrc": "સ્ત્રોત", "cropSt": "સ્થિતિ", "cropPending": "મુસદ્દો (માનવ ચકાસણી બાકી)", "codes": {"Prepared": "સીધી અર્થ-શોધ અત્યારે ઉપલબ્ધ નથી. આ સવાલ પહેલેથી તૈયાર હતો: Param 2 એ તેને {d} ના રોજ સંખ્યાઓમાં ફેરવ્યો, તેથી આ સાચા અર્થ-શોધ પરિણામો છે.", "ApiEnded": "સીધી અર્થ-શોધ બંધ થઈ ગઈ છે (17 ડિસેમ્બર 2026). તૈયાર સવાલો હજુ ચાલે છે; બાકી સવાલો માટે શબ્દ-શોધ.", "ApiUnavailable": "અર્થથી શોધ અત્યારે ઉપલબ્ધ નથી. શબ્દ-શોધ ચાલુ છે.", "RateLimited": "ખૂબ વધારે વિનંતીઓ આવી. થોડી વાર રોકાઈને ફરી પ્રયાસ કરો.", "NotConfigured": "અર્થથી શોધ હજુ શરૂ કરવામાં આવી નથી.", "BudgetExhausted": "અર્થથી શોધની મર્યાદા પૂરી થઈ ગઈ છે. તૈયાર સવાલો હજુ ચાલે છે; બાકી સવાલો માટે શબ્દ-શોધ.", "Saved": "સીધી શોધ ઉપલબ્ધ નથી. આ {d} ના રોજ સાચવેલું સાચું પરિણામ છે.", "Similar": "સીધી અર્થ-શોધ અત્યારે ઉપલબ્ધ નથી. તમારા સવાલ સાથે સૌથી વધુ મળતા તૈયાર સવાલના અર્થ-શોધ પરિણામો બતાવી રહ્યા છીએ: \"{q}\" (Param 2 એ તેને {d} ના રોજ સંખ્યાઓમાં ફેરવ્યો)."}}),
  pa: mkT({"title": "ਕਿਸਾਨ ਸਵਾਲ", "sub": "ਕਿਸਾਨ ਕਾਲ ਸੈਂਟਰ ਵੱਲੋਂ ਹੋਰ ਕਿਸਾਨਾਂ ਨੂੰ ਦਿੱਤੇ ਅਸਲੀ ਪੁਰਾਣੇ ਜਵਾਬ ਦੇਖੋ।", "label": "ਆਪਣੀ ਸਮੱਸਿਆ ਲਿਖੋ", "go": "ਜਵਾਬ ਲੱਭੋ", "ex": "ਉਦਾਹਰਣਾਂ:", "note": "ਇਹ ਪੁਰਾਣੇ ਜਵਾਬ ਹਨ। ਛਿੜਕਾਅ ਤੋਂ ਪਹਿਲਾਂ ਕ੍ਰਿਸ਼ੀ ਵਿਗਿਆਨ ਕੇਂਦਰ ਤੋਂ ਜਾਂ 1800-180-1551 'ਤੇ ਫ਼ੋਨ ਕਰਕੇ ਪੱਕਾ ਕਰੋ।", "back": "ਪਿੱਛੇ", "home": "ਮੁੱਖ ਪੰਨਾ", "m": "ਸਭ ਤੋਂ ਢੁਕਵੇਂ ਜਵਾਬ", "w": "ਸਿਰਫ਼ ਸ਼ਬਦ", "asked": "ਪੁੱਛਿਆ ਗਿਆ ਸਵਾਲ", "date": "ਤਾਰੀਖ਼", "nsTitle": "ਸਾਨੂੰ ਪੱਕਾ ਪਤਾ ਨਹੀਂ", "nsText": "ਇਸ ਸਵਾਲ ਦਾ ਨੇੜਲਾ ਜਵਾਬ ਨਹੀਂ ਮਿਲਿਆ। ਗਲਤ ਸਲਾਹ ਦੇਣ ਨਾਲੋਂ ਕਾਲ ਸੈਂਟਰ ਨੂੰ ਫ਼ੋਨ ਕਰਨਾ ਬਿਹਤਰ ਹੈ।", "call": "1800-180-1551 'ਤੇ ਫ਼ੋਨ ਕਰੋ", "diff": "ਇਹਨਾਂ ਵਿੱਚੋਂ {n} ਜਵਾਬ ਸਿਰਫ਼ ਸ਼ਬਦ-ਖੋਜ ਵਿੱਚ ਨਹੀਂ ਆਏ।", "nores": "ਕੁਝ ਨਹੀਂ ਮਿਲਿਆ।", "loading": "ਲੱਭ ਰਹੇ ਹਾਂ…", "same": "{n} ਪੁਰਾਣੀਆਂ ਕਾਲਾਂ ਵਿੱਚ ਇਹੋ ਜਿਹੀ ਸਲਾਹ{y}", "dose": "ਮਾਤਰਾ ਦਿੱਤੀ ਹੈ: ਲੇਬਲ 'ਤੇ ਜਾਂਚੋ", "weakTitle": "ਹੋ ਸਕਦਾ ਹੈ ਇਹ ਤੁਹਾਡੀ ਸਮੱਸਿਆ ਦਾ ਸਹੀ ਜਵਾਬ ਨਾ ਹੋਵੇ", "weakText": "ਮਿਲਦੇ-ਜੁਲਦੇ ਪੁਰਾਣੇ ਜਵਾਬ ਹੇਠਾਂ ਹਨ, ਪਰ ਭਰੋਸਾ ਘੱਟ ਹੈ। ਫ਼ਸਲ ਚੁਣੋ ਜਾਂ ਫ਼ੋਨ ਕਰੋ।", "pickCrop": "ਫ਼ਸਲ:", "pickState": "ਰਾਜ:", "all": "ਸਾਰੇ", "ansLang": "ਜਵਾਬ ਦੀ ਭਾਸ਼ਾ", "sugg": "ਸਿੱਧੀ ਮਤਲਬ-ਖੋਜ ਹੁਣ ਬੰਦ ਹੈ। ਇਹ ਤਿਆਰ ਸਵਾਲ ਅਜੇ ਵੀ ਮਤਲਬ ਨਾਲ ਲੱਭੇ ਜਾ ਸਕਦੇ ਹਨ:", "more": "ਪੂਰਾ ਜਵਾਬ ਪੜ੍ਹੋ", "less": "ਘੱਟ ਦਿਖਾਓ", "mon": ["ਜਨ", "ਫ਼ਰ", "ਮਾਰਚ", "ਅਪ੍ਰੈ", "ਮਈ", "ਜੂਨ", "ਜੁਲਾ", "ਅਗ", "ਸਤੰ", "ਅਕਤੂ", "ਨਵੰ", "ਦਸੰ"], "cropDraft": "ਕੱਚਾ ਸ਼ਬਦਕੋਸ਼ (ਜਾਂਚ ਬਾਕੀ)", "cropCand": "ਅੰਦਾਜ਼ਨ ਸ਼ਬਦ-ਜੋੜ (ਜਾਂਚ ਬਾਕੀ) · ਉਪਲਬਧ ਨਾਮ", "cropTap": "ਭਾਸ਼ਾ ਅਤੇ ਸਰੋਤ ਦੇਖਣ ਲਈ ਟੈਪ ਕਰੋ", "cropSrc": "ਸਰੋਤ", "cropSt": "ਸਥਿਤੀ", "cropPending": "ਕੱਚਾ (ਮਨੁੱਖੀ ਜਾਂਚ ਬਾਕੀ)", "codes": {"Prepared": "ਸਿੱਧੀ ਮਤਲਬ-ਖੋਜ ਹੁਣ ਉਪਲਬਧ ਨਹੀਂ ਹੈ। ਇਹ ਸਵਾਲ ਪਹਿਲਾਂ ਹੀ ਤਿਆਰ ਸੀ: Param 2 ਨੇ ਇਸਨੂੰ {d} ਨੂੰ ਅੰਕਾਂ ਵਿੱਚ ਬਦਲਿਆ ਸੀ, ਇਸ ਲਈ ਇਹ ਅਸਲੀ ਮਤਲਬ-ਖੋਜ ਨਤੀਜੇ ਹਨ।", "ApiEnded": "ਸਿੱਧੀ ਮਤਲਬ-ਖੋਜ ਬੰਦ ਹੋ ਗਈ ਹੈ (17 ਦਸੰਬਰ 2026)। ਤਿਆਰ ਸਵਾਲ ਅਜੇ ਵੀ ਚੱਲਦੇ ਹਨ; ਬਾਕੀ ਸਵਾਲਾਂ ਲਈ ਸ਼ਬਦ-ਖੋਜ।", "ApiUnavailable": "ਮਤਲਬ ਨਾਲ ਖੋਜ ਹੁਣ ਉਪਲਬਧ ਨਹੀਂ ਹੈ। ਸ਼ਬਦ-ਖੋਜ ਚੱਲ ਰਹੀ ਹੈ।", "RateLimited": "ਬਹੁਤ ਜ਼ਿਆਦਾ ਬੇਨਤੀਆਂ ਆਈਆਂ। ਥੋੜ੍ਹਾ ਰੁਕ ਕੇ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ।", "NotConfigured": "ਮਤਲਬ ਨਾਲ ਖੋਜ ਅਜੇ ਸ਼ੁਰੂ ਨਹੀਂ ਕੀਤੀ ਗਈ।", "BudgetExhausted": "ਮਤਲਬ ਨਾਲ ਖੋਜ ਦੀ ਸੀਮਾ ਖ਼ਤਮ ਹੋ ਗਈ ਹੈ। ਤਿਆਰ ਸਵਾਲ ਅਜੇ ਵੀ ਚੱਲਦੇ ਹਨ; ਬਾਕੀ ਸਵਾਲਾਂ ਲਈ ਸ਼ਬਦ-ਖੋਜ।", "Saved": "ਸਿੱਧੀ ਖੋਜ ਉਪਲਬਧ ਨਹੀਂ ਹੈ। ਇਹ {d} ਨੂੰ ਸਾਂਭਿਆ ਗਿਆ ਅਸਲੀ ਨਤੀਜਾ ਹੈ।", "Similar": "ਸਿੱਧੀ ਮਤਲਬ-ਖੋਜ ਹੁਣ ਉਪਲਬਧ ਨਹੀਂ ਹੈ। ਤੁਹਾਡੇ ਸਵਾਲ ਨਾਲ ਸਭ ਤੋਂ ਵੱਧ ਮਿਲਦੇ ਤਿਆਰ ਸਵਾਲ ਦੇ ਮਤਲਬ-ਖੋਜ ਨਤੀਜੇ ਦਿਖਾ ਰਹੇ ਹਾਂ: \"{q}\" (Param 2 ਨੇ ਇਸਨੂੰ {d} ਨੂੰ ਅੰਕਾਂ ਵਿੱਚ ਬਦਲਿਆ)।"}}),
  ta: mkT({"title": "கிசான் சவால்", "sub": "வேளாண் அழைப்பு மையம் மற்ற விவசாயிகளுக்கு வழங்கிய உண்மையான பழைய பதில்களைப் பாருங்கள்.", "label": "உங்கள் பிரச்சினையை எழுதுங்கள்", "go": "பதில்களைத் தேடு", "ex": "உதாரணங்கள்:", "note": "இவை பழைய பதில்கள். மருந்து தெளிப்பதற்கு முன் வேளாண் அறிவியல் நிலையத்திலோ அல்லது 1800-180-1551 என்ற எண்ணில் அழைத்தோ உறுதி செய்யவும்.", "back": "பின்னால்", "home": "முகப்பு", "m": "சிறந்த பதில்கள்", "w": "சொற்கள் மட்டும்", "asked": "கேட்கப்பட்ட கேள்வி", "date": "தேதி", "nsTitle": "எங்களுக்கு உறுதியாகத் தெரியவில்லை", "nsText": "இந்தக் கேள்விக்கு நெருக்கமான பதில் கிடைக்கவில்லை. தவறான ஆலோசனை வழங்குவதை விட வேளாண் அழைப்பு மையத்தை அழைப்பது நல்லது.", "call": "1800-180-1551 ஐ அழைக்கவும்", "diff": "இவற்றில் {n} பதில்கள் சொல் தேடலில் மட்டும் வரவில்லை.", "nores": "எதுவும் கிடைக்கவில்லை.", "loading": "தேடுகிறது…", "same": "{n} பழைய அழைப்புகளில் இதே போன்ற ஆலோசனை{y}", "dose": "அளவு கொடுக்கப்பட்டுள்ளது: லேபிளில் சரிபார்க்கவும்", "weakTitle": "இவை உங்கள் பிரச்சினைக்கு சரியான பதிலாக இல்லாமலும் இருக்கலாம்", "weakText": "ஒத்த பழைய பதில்கள் கீழே உள்ளன, ஆனால் உறுதி குறைவு. பயிரைத் தேர்ந்தெடுக்கவும் அல்லது அழைக்கவும்.", "pickCrop": "பயிர்:", "pickState": "மாநிலம்:", "all": "அனைத்தும்", "ansLang": "பதில் மொழி", "sugg": "நேரடி பொருள் தேடல் இப்போது மூடப்பட்டுள்ளது. தயார் செய்யப்பட்ட இந்தக் கேள்விகளுக்கு இன்னும் பொருள் தேடல் வேலை செய்யும்:", "more": "முழு பதிலையும் படிக்கவும்", "less": "குறைவாகக் காட்டு", "mon": ["ஜன", "பிப்", "மார்", "ஏப்", "மே", "ஜூன்", "ஜூலை", "ஆக", "செப்", "அக்", "நவ", "டிச"], "cropDraft": "வரைவு சொற்களஞ்சியம் (சரிபார்ப்பு நிலுவையில்)", "cropCand": "உள்ளீட்டு எழுத்துக்கூட்டு சரிபார்ப்பு நிலுவையில் · உள்ள பெயர்கள்", "cropTap": "மொழி மற்றும் ஆதாரத்தைக் காண தட்டவும்", "cropSrc": "ஆதாரம்", "cropSt": "நிலை", "cropPending": "வரைவு (மனித சரிபார்ப்பு நிலுவையில்)", "codes": {"Prepared": "நேரடி பொருள் தேடல் இப்போது கிடைக்கவில்லை. இந்தக் கேள்வி முன்பே தயாரிக்கப்பட்டது: Param 2 இதனை {d} அன்று எண்களாக மாற்றியது, எனவே இவை உண்மையான பொருள் தேடல் முடிவுகள்.", "ApiEnded": "நேரடி பொருள் தேடல் முடிந்துவிட்டது (17 டிசம்பர் 2026). தயாரிக்கப்பட்ட கேள்விகள் இன்னும் வேலை செய்யும்; மற்ற கேள்விகளுக்கு சொல் தேடல்.", "ApiUnavailable": "பொருள் தேடல் இப்போது கிடைக்கவில்லை. சொல் தேடல் செயல்படுகிறது.", "RateLimited": "அதிக கோரிக்கைகள் வந்துள்ளன. சற்று காத்திருந்து மீண்டும் முயற்சிக்கவும்.", "NotConfigured": "பொருள் தேடல் இன்னும் அமைக்கப்படவில்லை.", "BudgetExhausted": "பொருள் தேடலின் வரம்பு முடிந்துவிட்டது. தயாரிக்கப்பட்ட கேள்விகள் இன்னும் வேலை செய்யும்; மற்ற கேள்விகளுக்கு சொல் தேடல்.", "Saved": "நேரடி தேடல் கிடைக்கவில்லை. இது {d} அன்று சேமிக்கப்பட்ட உண்மையான முடிவு.", "Similar": "நேரடி பொருள் தேடல் இப்போது கிடைக்கவில்லை. உங்கள் கேள்விக்கு மிகவும் ஒத்த தயாரிக்கப்பட்ட கேள்வியின் பொருள் தேடல் முடிவுகளைக் காட்டுகிறோம்: \"{q}\" (Param 2 இதனை {d} அன்று எண்களாக மாற்றியது)."}}),
  te: mkT({"title": "కిసాన్ సవాల్", "sub": "ఇతర రైతులకు కిసాన్ కాల్ సెంటర్ ఇచ్చిన అసలు పాత సమాధానాలు చూడండి.", "label": "మీ సమస్యను రాయండి", "go": "సమాధానాలు వెతకండి", "ex": "ఉదాహరణలు:", "note": "ఇవి పాత సమాధానాలు. పిచికారీ చేసే ముందు కృషి విజ్ఞాన కేంద్రంలో లేదా 1800-180-1551 కు ఫోన్ చేసి నిర్ధారించుకోండి.", "back": "వెనక్కి", "home": "మొదటి పేజీ", "m": "సరైన సమాధానాలు", "w": "పదాలు మాత్రమే", "asked": "అడిగిన ప్రశ్న", "date": "తేదీ", "nsTitle": "మాకు ఖచ్చితంగా తెలియదు", "nsText": "ఈ ప్రశ్నకు దగ్గరగా ఉన్న సమాధానం దొరకలేదు. తప్పు సలహా ఇచ్చే బదులు కిసాన్ కాల్ సెంటర్‌కు ఫోన్ చేయండి.", "call": "1800-180-1551 కు ఫోన్ చేయండి", "diff": "వీటిలో {n} సమాధానాలు కేవలం పదాల వెతుకులాటలో రాలేదు.", "nores": "ఏమీ దొరకలేదు.", "loading": "వెతుకుతున్నాము…", "same": "{n} పాత కాల్స్‌లో ఇలాంటి సలహా{y}", "dose": "మోతాదు ఇచ్చారు: లేబుల్‌పై సరిచూసుకోండి", "weakTitle": "ఇవి మీ సమస్యకు ఖచ్చితమైన సమాధానం కాకపోవచ్చు", "weakText": "దగ్గరగా ఉన్న పాత సమాధానాలు క్రింద ఉన్నాయి, కానీ నమ్మకం తక్కువగా ఉంది. పంటను ఎంచుకోండి లేదా ఫోన్ చేయండి.", "pickCrop": "పంట:", "pickState": "రాష్ట్రం:", "all": "అన్నీ", "ansLang": "సమాధానం భాష", "sugg": "నేరుగా అర్థం ఆధారిత వెతుకులాట ఇప్పుడు మూసివేశారు. ఈ సిద్ధం చేసిన ప్రశ్నలను ఇంకా అర్థం ఆధారంగా వెతకవచ్చు:", "more": "పూర్తి సమాధానం చదవండి", "less": "తక్కువ చూపించు", "mon": ["జన", "ఫిబ్ర", "మార్చి", "ఏప్రి", "మే", "జూన్", "జులై", "ఆగ", "సెప్టెం", "అక్టో", "నవం", "డిసెం"], "cropDraft": "ముసాయిదా పదకోశం (సమీక్ష పెండింగ్)", "cropCand": "అంచనా స్పెల్లింగ్ (సమీక్ష పెండింగ్) · ఉన్న పేర్లు", "cropTap": "భాష మరియు మూలం చూడటానికి పదంపై నొక్కండి", "cropSrc": "మూలం", "cropSt": "స్థితి", "cropPending": "ముసాయిదా (మానవ సమీక్ష పెండింగ్)", "codes": {"Prepared": "నేరుగా అర్థం వెతుకులాట ఇప్పుడు అందుబాటులో లేదు. ఈ ప్రశ్న ముందే సిద్ధం చేశారు: Param 2 దీనిని {d} న సంఖ్యలుగా మార్చింది, కాబట్టి ఇవి నిజమైన అర్థం వెతుకులాట ఫలితాలు.", "ApiEnded": "నేరుగా అర్థం వెతుకులాట ముగిసింది (17 డిసెంబర్ 2026). సిద్ధం చేసిన ప్రశ్నలు ఇంకా పనిచేస్తాయి; ఇతర ప్రశ్నలకు పదాల వెతుకులాట.", "ApiUnavailable": "అర్థం ఆధారిత వెతుకులాట ఇప్పుడు అందుబాటులో లేదు. పదాల వెతుకులాట పనిచేస్తోంది.", "RateLimited": "చాలా ఎక్కువ అభ్యర్థనలు వచ్చాయి. కాసేపు ఆగి మళ్లీ ప్రయత్నించండి.", "NotConfigured": "అర్థం ఆధారిత వెతుకులాట ఇంకా ప్రారంభించలేదు.", "BudgetExhausted": "అర్థం ఆధారిత వెతుకులాట పరిమితి ముగిసింది. సిద్ధం చేసిన ప్రశ్నలు ఇంకా పనిచేస్తాయి; ఇతర ప్రశ్నలకు పదాల వెతుకులాట.", "Saved": "నేరుగా వెతుకులాట అందుబాటులో లేదు. ఇది {d} న భద్రపరిచిన అసలు ఫలితం.", "Similar": "నేరుగా అర్థం వెతుకులాట ఇప్పుడు అందుబాటులో లేదు. మీ ప్రశ్నకు బాగా సరిపోయే సిద్ధం చేసిన ప్రశ్న యొక్క అర్థం వెతుకులాట ఫలితాలు చూపిస్తున్నాము: \"{q}\" (Param 2 దీనిని {d} న సంఖ్యలుగా మార్చింది)."}}),
  or: mkT({"title": "କିସାନ ସୱାଲ", "sub": "ଅନ୍ୟ ଚାଷୀମାନଙ୍କୁ କୃଷି କଲ୍ ସେଣ୍ଟର ଦେଇଥିବା ଅସଲି ପୁରୁଣା ଉତ୍ତର ଦେଖନ୍ତୁ।", "label": "ଆପଣଙ୍କ ସମସ୍ୟା ଲେଖନ୍ତୁ", "go": "ଉତ୍ତର ଖୋଜନ୍ତୁ", "ex": "ଉଦାହରଣ:", "note": "ଏହା ପୁରୁଣା ଉତ୍ତର। ସ୍ପ୍ରେ କରିବା ପୂର୍ବରୁ କୃଷି ବିଜ୍ଞାନ କେନ୍ଦ୍ର କିମ୍ବା 1800-180-1551 ରେ ଫୋନ୍ କରି ନିଶ୍ଚିତ ହୁଅନ୍ତୁ।", "back": "ପଛକୁ", "home": "ମୁଖ୍ୟ ପୃଷ୍ଠା", "m": "ସବୁଠୁ ଭଲ ଉତ୍ତର", "w": "କେବଳ ଶବ୍ଦ", "asked": "ପଚରାଯାଇଥିବା ପ୍ରଶ୍ନ", "date": "ତାରିଖ", "nsTitle": "ଆମେ ନିଶ୍ଚିତ ନୁହଁ", "nsText": "ଏହି ପ୍ରଶ୍ନର ପାଖାପାଖି ଉତ୍ତର ମିଳିଲା ନାହିଁ। ଭୁଲ ପରାମର୍ଶ ଦେବା ଅପେକ୍ଷା କୃଷି କଲ୍ ସେଣ୍ଟରକୁ ଫୋନ୍ କରନ୍ତୁ।", "call": "1800-180-1551 କୁ ଫୋନ୍ କରନ୍ତୁ", "diff": "ଏଥିମଧ୍ୟରୁ {n}ଟି ଉତ୍ତର କେବଳ ଶବ୍ଦ-ଖୋଜାରେ ଆସି ନ ଥିଲା।", "nores": "କିଛି ମିଳିଲା ନାହିଁ।", "loading": "ଖୋଜୁଛୁ…", "same": "{n}ଟି ପୁରୁଣା କଲ୍‌ରେ ଏମିତି ପରାମର୍ଶ{y}", "dose": "ମାତ୍ରା ଦିଆଯାଇଛି: ଲେବଲ୍‌ରେ ଯାଞ୍ଚ କରନ୍ତୁ", "weakTitle": "ଏହା ଆପଣଙ୍କ ସମସ୍ୟାର ଠିକ୍ ଉତ୍ତର ନ ହୋଇପାରେ", "weakText": "ମିଳୁଥିବା ପୁରୁଣା ଉତ୍ତର ତଳେ ଅଛି, କିନ୍ତୁ ନିଶ୍ଚିତତା କମ୍। ଫସଲ ବାଛନ୍ତୁ କିମ୍ବା ଫୋନ୍ କରନ୍ତୁ।", "pickCrop": "ଫସଲ:", "pickState": "ରାଜ୍ୟ:", "all": "ସବୁ", "ansLang": "ଉତ୍ତରର ଭାଷା", "sugg": "ସିଧା ଅର୍ଥ-ଖୋଜା ଏବେ ବନ୍ଦ ଅଛି। ଏହି ପ୍ରସ୍ତୁତ ପ୍ରଶ୍ନଗୁଡ଼ିକ ଏବେ ବି ଅର୍ଥ ଅନୁସାରେ ଖୋଜାଯାଇପାରିବ:", "more": "ପୂରା ଉତ୍ତର ପଢ଼ନ୍ତୁ", "less": "କମ୍ ଦେଖାନ୍ତୁ", "mon": ["ଜାନୁ", "ଫେବ୍ରୁ", "ମାର୍ଚ୍ଚ", "ଏପ୍ରି", "ମେ", "ଜୁନ୍", "ଜୁଲାଇ", "ଅଗ", "ସେପ୍ଟେ", "ଅକ୍ଟୋ", "ନଭେ", "ଡିସେ"], "cropDraft": "ଖସଡ଼ା ଶବ୍ଦକୋଷ (ଯାଞ୍ଚ ବାକି ଅଛି)", "cropCand": "ଅନୁମାନିତ ବନାନ (ଯାଞ୍ଚ ବାକି) · ଉପଲବ୍ଧ ନାମ", "cropTap": "ଭାଷା ଓ ଉତ୍ସ ଦେଖିବାକୁ ଟ୍ୟାପ୍ କରନ୍ତୁ", "cropSrc": "ଉତ୍ସ", "cropSt": "ସ୍ଥିତି", "cropPending": "ଖସଡ଼ା (ମାନବ ଯାଞ୍ଚ ବାକି)", "codes": {"Prepared": "ସିଧା ଅର୍ଥ-ଖୋଜା ଏବେ ଉପଲବ୍ଧ ନାହିଁ। ଏହି ପ୍ରଶ୍ନ ଆଗରୁ ପ୍ରସ୍ତୁତ ଥିଲା: Param 2 ଏହାକୁ {d} ତାରିଖରେ ସଂଖ୍ୟାରେ ବଦଳାଇଥିଲା, ତେଣୁ ଏଗୁଡ଼ିକ ଅସଲି ଅର୍ଥ-ଖୋଜା ଫଳାଫଳ।", "ApiEnded": "ସିଧା ଅର୍ଥ-ଖୋଜା ବନ୍ଦ ହୋଇଯାଇଛି (17 ଡିସେମ୍ବର 2026)। ପ୍ରସ୍ତୁତ ପ୍ରଶ୍ନ ଏବେ ବି କାମ କରୁଛି; ଅନ୍ୟ ପ୍ରଶ୍ନ ପାଇଁ ଶବ୍ଦ-ଖୋଜା।", "ApiUnavailable": "ଅର୍ଥ-ଖୋଜା ଏବେ ଉପଲବ୍ଧ ନାହିଁ। ଶବ୍ଦ-ଖୋଜା ଚାଲୁ ଅଛି।", "RateLimited": "ଅତ୍ୟଧିକ ଅନୁରୋଧ ଆସିଛି। କିଛି ସମୟ ଅପେକ୍ଷା କରି ପୁଣି ଚେଷ୍ଟା କରନ୍ତୁ।", "NotConfigured": "ଅର୍ଥ-ଖୋଜା ଏବେ ସୁଦ୍ଧା ଆରମ୍ଭ ହୋଇନାହିଁ।", "BudgetExhausted": "ଅର୍ଥ-ଖୋଜାର ସୀମା ସରିଯାଇଛି। ପ୍ରସ୍ତୁତ ପ୍ରଶ୍ନ ଏବେ ବି କାମ କରୁଛି; ଅନ୍ୟ ପ୍ରଶ୍ନ ପାଇଁ ଶବ୍ଦ-ଖୋଜା।", "Saved": "ସିଧା ଖୋଜା ଉପଲବ୍ଧ ନାହିଁ। ଏହା {d} ତାରିଖରେ ସଂରକ୍ଷିତ ଅସଲି ଫଳାଫଳ।", "Similar": "ସିଧା ଅର୍ଥ-ଖୋଜା ଏବେ ଉପଲବ୍ଧ ନାହିଁ। ଆପଣଙ୍କ ପ୍ରଶ୍ନ ସହ ସବୁଠୁ ମିଳୁଥିବା ପ୍ରସ୍ତୁତ ପ୍ରଶ୍ନର ଅର୍ଥ-ଖୋଜା ଫଳାଫଳ ଦେଖାଉଛୁ: \"{q}\" (Param 2 ଏହାକୁ {d} ତାରିଖରେ ସଂଖ୍ୟାରେ ବଦଳାଇଥିଲା)।"}}),
  bn: mkT({"title": "কিষাণ সওয়াল", "sub": "অন্য কৃষকদের কাছে কৃষি কল সেন্টারের দেওয়া আসল পুরনো উত্তর দেখুন।", "label": "আপনার সমস্যা লিখুন", "go": "উত্তর খুঁজুন", "ex": "উদাহরণ:", "note": "এগুলো পুরনো উত্তর। স্প্রে করার আগে কৃষি বিজ্ঞান কেন্দ্র থেকে বা 1800-180-1551 নম্বরে ফোন করে নিশ্চিত হয়ে নিন।", "back": "ফিরে যান", "home": "মূল পাতা", "m": "সবচেয়ে মিল থাকা উত্তর", "w": "শুধু শব্দ", "asked": "জিজ্ঞাসা করা প্রশ্ন", "date": "তারিখ", "nsTitle": "আমরা নিশ্চিত নই", "nsText": "এই প্রশ্নের কাছাকাছি উত্তর পাওয়া যায়নি। ভুল পরামর্শ দেওয়ার চেয়ে কৃষি কল সেন্টারে ফোন করাই ভালো।", "call": "1800-180-1551 নম্বরে ফোন করুন", "diff": "এর মধ্যে {n}টি উত্তর শুধু শব্দ-খোঁজায় আসেনি।", "nores": "কিছু পাওয়া যায়নি।", "loading": "খোঁজা হচ্ছে…", "same": "{n}টি পুরনো কলে একই ধরনের পরামর্শ{y}", "dose": "মাত্রা দেওয়া আছে: লেবেলে দেখে নিন", "weakTitle": "এগুলো আপনার সমস্যার ঠিক উত্তর নাও হতে পারে", "weakText": "কাছাকাছি পুরনো উত্তর নিচে দেওয়া আছে, তবে নিশ্চিত হওয়া যাচ্ছে না। ফসল বেছে নিন বা ফোন করুন।", "pickCrop": "ফসল:", "pickState": "রাজ্য:", "all": "সব", "ansLang": "উত্তরের ভাষা", "sugg": "সরাসরি অর্থ-খোঁজা এখন বন্ধ আছে। এই তৈরি করা প্রশ্নগুলো এখনো অর্থ দিয়ে খোঁজা যায়:", "more": "পুরো উত্তর পড়ুন", "less": "কম দেখান", "mon": ["জানু", "ফেব্রু", "মার্চ", "এপ্রি", "মে", "জুন", "জুল", "আগ", "সেপ্টে", "অক্টো", "নভে", "ডিসে"], "cropDraft": "খসড়া শব্দকোষ (যাচাই বাকি)", "cropCand": "সম্ভাব্য বানান (যাচাই বাকি) · প্রচলিত নাম", "cropTap": "ভাষা ও উৎস দেখতে ট্যাপ করুন", "cropSrc": "উৎস", "cropSt": "অবস্থা", "cropPending": "খসড়া (মানব যাচাই বাকি)", "codes": {"Prepared": "সরাসরি অর্থ-খোঁজা এখন চালু নেই। এই প্রশ্নটি আগে থেকেই তৈরি ছিল: Param 2 এটিকে {d} তারিখে সংখ্যায় বদলেছিল, তাই এগুলো আসল অর্থ-খোঁজার ফল।", "ApiEnded": "সরাসরি অর্থ-খোঁজা বন্ধ হয়ে গেছে (17 ডিসেম্বর 2026)। তৈরি করা প্রশ্ন এখনো চলে; বাকি প্রশ্নের জন্য শব্দ-খোঁজা।", "ApiUnavailable": "অর্থ দিয়ে খোঁজা এখন চালু নেই। শব্দ-খোঁজা চলছে।", "RateLimited": "অনেক বেশি অনুরোধ এসেছে। কিছুক্ষণ অপেক্ষা করে আবার চেষ্টা করুন।", "NotConfigured": "অর্থ দিয়ে খোঁজা এখনো চালু করা হয়নি।", "BudgetExhausted": "অর্থ দিয়ে খোঁজার সীমা শেষ হয়ে গেছে। তৈরি করা প্রশ্ন এখনো চলে; বাকি প্রশ্নের জন্য শব্দ-খোঁজা।", "Saved": "সরাসরি খোঁজা চালু নেই। এটি {d} তারিখে সংরক্ষণ করা আসল ফল।", "Similar": "সরাসরি অর্থ-খোঁজা এখন চালু নেই। আপনার প্রশ্নের সাথে সবচেয়ে বেশি মেলা তৈরি প্রশ্নের অর্থ-খোঁজার ফল দেখানো হচ্ছে: \"{q}\" (Param 2 এটিকে {d} তারিখে সংখ্যায় বদলেছিল)।"}}),
};
const EXAMPLES = {
  en:["How to control pink bollworm in cotton","Yellow leaves in paddy, what to apply"],
  hi:["कपास में गुलाबी सुंडी का नियंत्रण कैसे करें","धान की पत्तियां पीली पड़ रही हैं"],
  mr:["कापसावरील बोंडअळी नियंत्रण कसे करावे","कांद्यावर करपा रोग उपाय"],
};
const EXTRA_EXAMPLES = {"gu": ["કપાસમાં ચૂસિયા જીવાતનું નિયંત્રણ કેવી રીતે કરવું", "મગફળીના પાન પીળા પડી રહ્યા છે, શું ઉપાય કરવો"], "pa": ["ਕਣਕ ਵਿੱਚ ਸੁੰਡੀ ਦੀ ਰੋਕਥਾਮ ਕਿਵੇਂ ਕਰੀਏ", "ਝੋਨੇ ਦੇ ਪੱਤੇ ਪੀਲੇ ਪੈ ਰਹੇ ਹਨ, ਕੀ ਉਪਾਅ ਕਰੀਏ"], "ta": ["நெல் பயிரில் பூச்சி தாக்குதலை எவ்வாறு கட்டுப்படுத்துவது", "நிலக்கடலை பயிருக்கு அடியுரம் மற்றும் உர அளவு என்ன"], "te": ["మిరప పంటలో రసం పీల్చే పురుగుల నివారణ ఎలా చేయాలి", "వరి ఆకులు పసుపు రంగులోకి మారుతున్నాయి, ఏం చేయాలి"], "or": ["ବାଇଗଣ ଗଛରେ କାଣ୍ଡ ସଢ଼ା ଓ ଝାଉଁଳା ରୋଗର ପ୍ରତିକାର କଣ", "ଧାନ ଫସଲରେ ପତ୍ର ମୋଡ଼ା ଓ ରସ ଶୋଷକ ପୋକ ନିୟନ୍ତ୍ରଣ କିପରି କରିବେ"], "bn": ["ধানের মাজরা পোকা ও শোষক পোকা দমনের উপায় কী", "আলু ফসলে পাতা খাওয়া পোকা ও জাব পোকা কীভাবে দমন করব"]};
let lang = localStorage.getItem("lang") || "mr", last = null, view = "m", filt = {crop:null, state:null}, seq = 0, cropPatterns = [], selectedChipKey = null;
if (!T[lang]) lang = "mr";
const UI_LANGS = ["mr", "hi", "en", "ta", "gu", "pa", "te", "or", "bn"];
const BETA_LANGS = new Set(["or", "bn"]);
const LANG_NATIVE = {mr:"मराठी", hi:"हिन्दी", en:"English", ta:"தமிழ்", gu:"ગુજરાતી", pa:"ਪੰਜਾਬੀ", te:"తెలుగు", or:"ଓଡ଼ିଆ", bn:"বাংলা", kn:"ಕನ್ನಡ", ml:"മലയാളം"};
const $ = id => document.getElementById(id);
const show = id => {
  ["landing","ask","results","notsure"].forEach(s => $(s).hidden = s !== id);
  document.body.classList.toggle("landing-active", id === "landing");
};
// Accessibility: after a screen change, focus goes where the new content starts, so keyboard and
// screen-reader users are not left on a hidden button. Page scrolls to the top first.
function focusTo(el) {
  if (!el) return;
  if (!el.hasAttribute("tabindex") && !/^(BUTTON|A|TEXTAREA|SUMMARY)$/.test(el.tagName)) el.setAttribute("tabindex", "-1");
  window.scrollTo(0, 0); el.focus({preventScroll: true});
}
// Small inline icons (drawn for this app, no icon library). Decorative: the text next to them says the same.
const ICON = {
  back: '<path d="M19 12H5M11 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
  phone: '<path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25c1.12.37 2.33.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/>',
  down: '<path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
  alert: '<path d="M12 3.5 2.5 20h19L12 3.5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M12 10v4.5M12 17.2v.1" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>',
};
// Keep the helpline number on one line in running text (same text, only a no-wrap span around the number).
function withPhone(el, text) {
  const parts = text.split("1800-180-1551"); el.replaceChildren(parts[0]);
  for (const rest of parts.slice(1)) { const n = document.createElement("span"); n.className = "nowrap"; n.textContent = "1800-180-1551"; el.append(n, rest); }
}
function withIcon(el, icon, text) {
  el.innerHTML = `<svg class="ico" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false">${ICON[icon]}</svg>`;
  const s = document.createElement("span"); s.textContent = text; el.append(s); return el;
}

function renderCropMatch() {
  const box = $("crop-match"), t = T[lang];
  if (!box || typeof matchCrops !== "function" || !cropPatterns.length) return;
  const hits = matchCrops($("q").value, cropPatterns, lang).slice(0, 5);
  if (!hits.length) { selectedChipKey = null; box.hidden = true; box.replaceChildren(); return; }
  const blocks = hits.map(hit => {
    const item = document.createElement("div"); item.className = "crop-match-item";
    const head = document.createElement("div"); head.className = "crop-match-head";
    const prim = hit.chips.find(c => c.language_code === lang) || hit.chips[0];
    const title = document.createElement("span"); title.className = "crop-match-title";
    if (prim) title.lang = prim.language_code;
    title.textContent = prim ? prim.name : hit.crop.canonical_name;
    const st = document.createElement("span"); st.className = "crop-match-status";
    st.textContent = hit.matchedViaCandidate ? `${t.cropCand} ("${hit.matchedTerm}")` : t.cropDraft;
    head.append(title, st);

    const row = document.createElement("div"); row.className = "crop-chips"; row.setAttribute("role", "group");
    row.setAttribute("aria-label", title.textContent);
    const detail = document.createElement("p"); detail.className = "crop-chip-detail";
    let activeAlias = null;
    for (const a of hit.chips) {
      const ck = `${hit.crop.crop_id}:${a.language_code}:${a.name}`;
      const isOn = selectedChipKey === ck;
      if (isOn) activeAlias = a;
      const b = document.createElement("button"); b.type = "button"; b.className = "crop-chip";
      b.setAttribute("aria-pressed", String(isOn));
      const nm = document.createElement("span"); nm.className = "chip-name"; nm.lang = a.language_code; nm.textContent = a.name;
      const lg = document.createElement("span"); lg.className = "chip-lang"; lg.textContent = LANG_NATIVE[a.language_code] || a.language;
      b.append(nm, lg);
      b.onclick = () => { selectedChipKey = (selectedChipKey === ck) ? null : ck; renderCropMatch(); };
      row.append(b);
    }
    if (activeAlias) {
      const rec = activeAlias.source_record ? ` (${activeAlias.source_record})` : "";
      const bLang = document.createElement("b"); bLang.textContent = `${activeAlias.language} (${activeAlias.script})`;
      const bSrc = document.createElement("b"); bSrc.textContent = `${t.cropSrc}: `;
      const bSt = document.createElement("b"); bSt.textContent = `${t.cropSt}: `;
      detail.append(bLang, " · ", bSrc, `${activeAlias.dataset_source}${rec}`, " · ", bSt, `${activeAlias.verification_status} (${t.cropPending})`);
    } else {
      detail.textContent = t.cropTap;
    }
    item.append(head, row, detail);
    return item;
  });
  box.replaceChildren(...blocks);
  box.hidden = false;
}

function paint() {
  const t = T[lang];
  document.documentElement.lang = lang;
  $("t-title").textContent = t.title; $("t-sub").textContent = t.sub; $("t-label").textContent = t.label;
  $("go").textContent = t.go; $("t-ex").textContent = t.ex; withPhone($("t-note"), t.note); withPhone($("t-warn"), t.note);
  if ($("to-landing")) withIcon($("to-landing"), "back", t.home || "Home");
  withIcon($("back1"), "back", t.back); withIcon($("back2"), "back", t.back); $("tab-m").textContent = t.m; $("tab-w").textContent = t.w;
  $("weak-title").textContent = t.weakTitle; $("weak-text").textContent = t.weakText; withIcon($("call2"), "phone", t.call);
  $("ns-title").textContent = t.nsTitle; $("ns-text").textContent = t.nsText; withIcon($("call"), "phone", t.call);
  $("notsure").querySelector(".ns-icon").innerHTML = `<svg viewBox="0 0 24 24" width="30" height="30" focusable="false">${ICON.phone}</svg>`;
  $("langs").replaceChildren(...UI_LANGS.map(l => {
    const b = document.createElement("button"); b.type = "button"; b.className = "chip" + (l === lang ? " on" : "");
    const nm = document.createElement("span"); nm.textContent = T[l].lang[l]; b.append(nm);
    if (BETA_LANGS.has(l)) {
      const beta = document.createElement("span"); beta.className = "lang-beta"; beta.textContent = "(Beta)";
      b.append(" ", beta);
    }
    b.lang = l; b.setAttribute("aria-pressed", l === lang); b.dataset.l = l;
    b.onclick = () => { lang = l; localStorage.setItem("lang", l); paint(); $("langs").querySelector(`[data-l="${l}"]`).focus(); }; return b; }));
  const exList = EXAMPLES[lang] || EXTRA_EXAMPLES[lang] || EXAMPLES.en;
  $("examples").replaceChildren(...exList.map(x => {
    const b = document.createElement("button"); b.textContent = x; b.onclick = () => { $("q").value = x; renderCropMatch(); ask(); }; return b; }));
  renderCropMatch();
}

function card(r, t) {
  const d = document.createElement("article"); d.className = "card";
  // date column: year large, day and month under it (old advice can be outdated or banned, so the age comes first)
  const [yy, mm, dd] = (r.date || "").split("-"), w = document.createElement("div"); w.className = "when";
  const wl = document.createElement("span"); wl.className = "sr-only"; wl.textContent = `${t.date}: `;
  const wy = document.createElement("b"); wy.textContent = yy || "?";
  const wd = document.createElement("span"); wd.textContent = mm ? `${dd ? +dd + " " : ""}${t.mon[+mm - 1] || mm}` : "";
  w.append(wl, wy, wd);
  const body = document.createElement("div"); body.className = "body";
  const a = document.createElement("p"); a.className = "ans clamp"; a.textContent = r.answer_display || r.answer;
  if (r.answer_lang) a.lang = r.answer_lang;
  const more = document.createElement("button"); more.className = "more"; more.hidden = true; more.setAttribute("aria-expanded", "false");
  const q = document.createElement("p"); q.className = "asked clamp";
  const ql = document.createElement("b"); ql.textContent = `${t.asked}:`; q.append(ql, ` ${r.question}`);
  more.onclick = () => { const open = more.getAttribute("aria-expanded") !== "true";
    a.classList.toggle("clamp", !open); q.classList.toggle("clamp", !open); more.setAttribute("aria-expanded", open);
    withIcon(more, "down", open ? t.less : t.more); };
  withIcon(more, "down", t.more);
  const m = document.createElement("p"); m.className = "meta";
  const b = document.createElement("span"); b.className = "badge" + (r.same_lang ? "" : " other");
  const bl = document.createElement("span"); bl.className = "sr-only"; bl.textContent = `${t.ansLang}: `;
  const al = T[lang].lang[r.answer_lang] || LANG_NATIVE[r.answer_lang] || r.answer_lang; b.append(bl, al); b.title = `${t.ansLang}: ${al}`;
  const place = document.createElement("span");
  const dist = document.createElement("span"); dist.lang = "en"; dist.textContent = r.district;
  place.append(`${labelFor("crop", r.crop, lang)} · `, dist, `, ${labelFor("state", r.state, lang)}`);
  m.append(b, place);
  body.append(a, more, q, m);
  if (r.has_dose) { const x = document.createElement("p"); x.className = "dose"; withIcon(x, "alert", t.dose); body.append(x); }
  if (r.group_size > 1) {
    const y = r.group_years.length ? ` (${r.group_years[0] === r.group_years[1] ? r.group_years[0] : r.group_years.join("–")})` : "";
    const g = document.createElement("details"); g.className = "group";
    const s2 = document.createElement("summary"); s2.textContent = t.same(r.group_size, y); g.append(s2);
    r.members.forEach(x => { const p = document.createElement("p"); p.className = "member";
      const wh = document.createElement("span"); wh.className = "where"; wh.lang = "en"; wh.textContent = ` — ${x.district || ""}, ${x.state || ""} · ${x.date || ""}`;
      p.append(x.answer_display || x.answer, wh); g.append(p); });
    body.append(g);
  }
  d.append(w, body);
  return d;
}

// show "read full answer" only where text is really cut off (depends on screen width and font)
function fitMore() {
  document.querySelectorAll("#cards .card").forEach(c => {
    const a = c.querySelector(".ans"), q = c.querySelector(".asked"), more = c.querySelector(".more");
    if (more.getAttribute("aria-expanded") === "true") return;
    more.hidden = !(a.scrollHeight > a.clientHeight + 2 || q.scrollHeight > q.clientHeight + 2);
  });
}
window.addEventListener("resize", () => { if (!$("results").hidden) fitMore(); });

function renderCards() {
  const t = T[lang], list = view === "m" ? last.meaning : last.words;
  for (const [id, v] of [["tab-m", "m"], ["tab-w", "w"]]) {
    const on = view === v; $(id).classList.toggle("on", on); $(id).setAttribute("aria-selected", on); $(id).tabIndex = on ? 0 : -1; }
  $("cards").setAttribute("aria-labelledby", view === "m" ? "tab-m" : "tab-w");
  const box = $("cards"); box.replaceChildren();
  if (!list.length) { const p = document.createElement("p"); p.textContent = t.nores; box.append(p); }
  list.forEach(r => box.append(card(r, t)));
  fitMore();
  const wordIds = new Set(last.words.map(r => r.id));
  $("diff").textContent = view === "m" ? t.diff(last.meaning.filter(r => !wordIds.has(r.id)).length) : "";
}

function chipRow(kind, label) {
  const items = (last.facets && last.facets[kind]) || [], cur = filt[kind];
  if (!items.length && !cur) return null;
  const row = document.createElement("div"); row.className = "chips facet";
  const h = document.createElement("span"); h.className = "facet-h"; h.textContent = label; h.id = `fh-${kind}`;
  row.setAttribute("role", "group"); row.setAttribute("aria-labelledby", h.id);
  const list = document.createElement("div"); list.className = "facet-list"; row.append(h, list);
  const mk = (v, text) => { const b = document.createElement("button"); b.className = "chip" + (v === cur ? " on" : "");
    b.textContent = text; b.setAttribute("aria-pressed", v === cur); b.onclick = () => { filt = {...filt, [kind]: v}; ask(false); }; return b; };
  list.append(mk(null, T[lang].all));
  const vals = items.map(x => x.value); if (cur && !vals.includes(cur)) vals.unshift(cur);
  vals.forEach(v => list.append(mk(v, labelFor(kind, v, lang))));
  return row;
}

function renderFacets() {
  const t = T[lang];
  $("facets1").replaceChildren(...[chipRow("crop", t.pickCrop), chipRow("state", t.pickState)].filter(Boolean));
  requestAnimationFrame(() => $("facets1").querySelectorAll(".facet-list").forEach(l => {   // keep the chosen chip in view (rows scroll on phones)
    const on = l.querySelector(".chip.on"); if (on && on.offsetLeft + on.offsetWidth > l.clientWidth) l.scrollLeft = on.offsetLeft - 8; }));
  // "Not sure" screen: a filter can only REMOVE candidates, so it can never turn "not sure" into an answer.
  // Offer only a way to clear a filter the farmer already chose, never new crop suggestions.
  $("facets2").replaceChildren(...["crop", "state"].filter(k => filt[k]).map(k => {
    const b = document.createElement("button"); b.className = "chip on"; b.textContent = `${labelFor(k, filt[k], lang)} `;
    const x = document.createElement("span"); x.setAttribute("aria-hidden", "true"); x.textContent = "✕"; b.append(x);
    b.onclick = () => { filt = {...filt, [k]: null}; ask(false); }; return b; }));
}

// Live search unavailable and the question was not prepared: offer prepared questions (server picks them).
function renderSuggestions() {
  const list = last.suggestions || [];
  for (const id of ["sugg1", "sugg2"]) {
    const box = $(id); box.hidden = !list.length;
    const p = document.createElement("p"); p.className = "sub"; p.textContent = T[lang].sugg;
    box.replaceChildren(...(list.length ? [p] : []), ...list.map(x => {
      const b = document.createElement("button"); b.textContent = x; b.onclick = () => { $("q").value = x; ask(); }; return b; }));
  }
}

// Loading: open the results screen at once with plain placeholder cards (no animation) and the "searching" text.
function busy(on) {
  const t = T[lang];
  $("go").textContent = on ? t.loading : t.go; $("go").disabled = on;
  $("results").classList.toggle("busy", on); $("results").setAttribute("aria-busy", on);
  const l = $("loading"); l.hidden = !on;
  if (on) {
    const p = document.createElement("p"); p.className = "loading-text"; p.textContent = t.loading;
    const sk = () => { const d = document.createElement("div"); d.className = "card skel"; d.setAttribute("aria-hidden", "true");
      d.innerHTML = '<div class="bars"><i class="l1"></i><i class="l2"></i><i class="l3"></i><i class="l4"></i></div>'; return d; };
    l.replaceChildren(p, sk(), sk()); focusTo(p);
    $("status").textContent = t.loading;
  }
}

async function ask(fresh = true) {
  const q = $("q").value.trim(); if (!q) return;
  if (fresh) filt = {crop:null, state:null};            // a new question starts without filters
  const my = ++seq;                                     // only the newest request may paint
  $("rq").textContent = q; $("rq").lang = lang;
  show("results"); busy(true);
  let r;
  try {
    const res = await fetch("/api/search", {method:"POST", headers:{"Content-Type":"application/json"},
                                            body:JSON.stringify({q, lang, crop: filt.crop, state: filt.state})});
    r = await res.json();
  } catch (e) { r = {words:[], meaning:[], not_sure:true, degraded:true, notice:"Network error"}; }
  if (my !== seq) return;                               // a newer search, or Back, came first
  last = r; busy(false);
  const n = $("notice"), tr = (T[lang].codes || {})[last.notice_code];      // translated notice where we have one
  n.hidden = !(last.notice); n.textContent = tr ? tr(last.notice_date, last.notice_question) : (last.notice || "");
  renderSuggestions();
  renderFacets();
  if (last.not_sure) {
    const t = T[lang], nq = $("ns-q"), b = document.createElement("b"); b.textContent = `${t.asked}:`;
    const qs = document.createElement("span"); qs.lang = lang; qs.textContent = ` ${q}`; nq.replaceChildren(b, qs);
    $("status").textContent = t.nsTitle; show("notsure"); focusTo($("ns-title")); return;
  }
  $("status").textContent = "";
  $("weak").hidden = last.tier !== "weak";
  $("cards").classList.toggle("weak", last.tier === "weak");
  view = last.meaning.length ? "m" : "w"; show("results"); renderCards();
  focusTo(last.tier === "weak" ? $("weak") : $("cards").firstElementChild);
}

$("q").addEventListener("input", () => { selectedChipKey = null; renderCropMatch(); });
$("go").onclick = () => ask(true);
$("tab-m").onclick = () => { view = "m"; renderCards(); };
$("tab-w").onclick = () => { view = "w"; renderCards(); };
$("tab-m").onkeydown = $("tab-w").onkeydown = e => {          // arrow keys move between the two tabs
  if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
  e.preventDefault(); view = view === "m" ? "w" : "m"; if (e.key === "Home") view = "m"; if (e.key === "End") view = "w";
  renderCards(); $(view === "m" ? "tab-m" : "tab-w").focus(); };
$("back1").onclick = $("back2").onclick = () => { seq++; busy(false); show("ask"); focusTo($("t-title")); };
// Landing page <-> ask screen. "#ask" in the address keeps the phone/browser Back button working:
// Back (or the Home button) returns to the landing page.
const toAsk = () => { show("ask"); focusTo($("t-title")); };
const toLanding = () => { seq++; busy(false); show("landing"); focusTo($("landing-title")); };
if ($("landing-go")) $("landing-go").onclick = () => {
  if (location.hash !== "#ask") history.pushState({s: "ask"}, "", "#ask");
  toAsk();
};
if ($("to-landing")) $("to-landing").onclick = () => {
  const clearToLanding = () => {
    if (location.hash) history.replaceState(null, "", location.pathname + location.search);
    toLanding();
  };
  if (history.state && history.state.s === "ask") {
    history.back();
    setTimeout(() => { if ($("landing") && $("landing").hidden) clearToLanding(); }, 60);
  } else {
    clearToLanding();
  }
};
window.addEventListener("popstate", () => {
  if (location.hash === "#ask") {
    if ($("ask") && $("ask").hidden) toAsk();
  } else {
    toLanding();
  }
});
show(location.hash === "#ask" ? "ask" : "landing");
paint();
fetch("/api/crop-aliases").then(r => r.json()).then(doc => {
  cropPatterns = typeof buildAliasPatterns === "function" ? buildAliasPatterns(doc) : [];
  renderCropMatch();
}).catch(() => {});
fetch("/api/status").then(r => r.json()).then(s => {
  const b = $("banner");
  if (s.standin) { b.hidden = false; b.textContent = "DEVELOPMENT STAND-IN: word hashing, NOT Param 2. Results are not real."; }
  else if (!s.vectors_loaded) { b.hidden = false; b.className = "banner amber"; b.textContent = "Meaning search not set up yet: word search only."; }
});
