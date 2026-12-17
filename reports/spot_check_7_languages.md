# Spot check: questions in 7 more Indian languages (17 Dec 2026)

**What this is:** a small, live check (real Param 2 Embedding calls, `SUBMISSION_MODE=1`) of what the app returns when the question is typed in a language the corpus has no answers in. The 45,000 past answers are only Marathi, Hindi and English, so these questions can only match by meaning across scripts.

**How:** 2 questions per language (pink bollworm in cotton; termites in wheat), 14 in total. The question texts were drafted with an AI assistant during development and were **not checked by native speakers**, so some may be poorly worded. Searched with the app's normal pipeline (language setting English, because the app does not offer these languages). Judged by the developer from the shown question and crop: "right" means a card answers the same problem.

**Result:** a right answer in the top 3 for **2 of 14** (Gujarati cotton, Bengali cotton). All 14 searches came back in the low-confidence ("weak") tier, so the app greys the cards and shows the KCC helpline beside them rather than presenting them as sure.

**Conclusion (fact vs. opinion):** fact: on this tiny sample, cross-script matching into Marathi/Hindi/English answers is poor. Opinion: these 7 languages should not be claimed as supported for answers until the corpus has answers in them or a larger test shows otherwise.

| Language | Question | Expected | Tier | Top-3 scores | Top-3 crops | Right? |
|---|---|---|---|---|---|---|
| Gujarati | કપાસમાં ગુલાબી ઇયળનું નિયંત્રણ કેવી રીતે કરવું | cotton | weak | 0.842, 0.827, 0.824 | Cotton (Kapas); Cotton (Kapas); Cotton (Kapas) | yes (all 3 are pink bollworm in cotton) |
| Gujarati | ઘઉંમાં ઉધઈનો ઉપાય | wheat | weak | 0.763, 0.761, 0.754 | Cowpea (Vegetable); Paddy (Dhan); Paddy (Dhan) | no |
| Punjabi | ਨਰਮੇ ਵਿੱਚ ਗੁਲਾਬੀ ਸੁੰਡੀ ਦੀ ਰੋਕਥਾਮ ਕਿਵੇਂ ਕਰੀਏ | cotton | weak | 0.722, 0.722, 0.718 | 0; Others; Soybean (bhat) | no |
| Punjabi | ਕਣਕ ਵਿੱਚ ਸਿਉਂਕ ਦਾ ਇਲਾਜ | wheat | weak | 0.742, 0.72, 0.711 | Cumin; Sugarcane (Noble Cane); Cumin | no |
| Bengali | তুলায় গোলাপি বোলওয়ার্ম কীভাবে দমন করব | cotton | weak | 0.787, 0.781, 0.785 | Pigeon pea (red gram/arhar/tur); Pigeon pea (red gram/arhar/tur); Cotton (Kapas) | yes (3rd card: pink bollworm on cotton) |
| Bengali | গমে উইপোকার প্রতিকার | wheat | weak | 0.748, 0.732, 0.726 | Ginger; Ginger; Ginger | no |
| Odia | କପାରେ ଗୋଲାପି ପୋକ କିପରି ନିୟନ୍ତ୍ରଣ କରିବା | cotton | weak | 0.736, 0.751, 0.757 | Papaya; Papaya; Guava | no |
| Odia | ଗହମରେ ଉଈ ପୋକର ପ୍ରତିକାର | wheat | weak | 0.763, 0.754, 0.768 | Paddy (Dhan); Ginger; Lemon | no |
| Tamil | பருத்தியில் இளஞ்சிவப்பு காய்ப்புழுவை எப்படி கட்டுப்படுத்துவது | cotton | weak | 0.796, 0.799, 0.8 | Pigeon pea (red gram/arhar/tur); Pigeon pea (red gram/arhar/tur); Pigeon pea (red gram/arhar/tur) | no |
| Tamil | கோதுமையில் கரையான் தீர்வு | wheat | weak | 0.743, 0.757, 0.752 | Paddy (Dhan); Cotton (Kapas); Wheat | no |
| Telugu | పత్తిలో గులాబీ రంగు పురుగును ఎలా నియంత్రించాలి | cotton | weak | 0.83, 0.827, 0.827 | Pigeon pea (red gram/arhar/tur); Pigeon pea (red gram/arhar/tur); Pigeon pea (red gram/arhar/tur) | no |
| Telugu | గోధుమలో చెదపురుగుల నివారణ | wheat | weak | 0.818, 0.814, 0.813 | Wheat; Wheat; Wheat | no |
| Kannada | ಹತ್ತಿಯಲ್ಲಿ ಗುಲಾಬಿ ಕಾಯಿಕೊರಕ ಹುಳುವನ್ನು ಹೇಗೆ ನಿಯಂತ್ರಿಸುವುದು | cotton | weak | 0.787, 0.776, 0.797 | Hibiscus (Gurhal); Hibiscus (Gurhal); Hibiscus (Gurhal) | no |
| Kannada | ಗೋಧಿಯಲ್ಲಿ ಗೆದ್ದಲು ಹುಳುವಿಗೆ ಪರಿಹಾರ | wheat | weak | 0.77, 0.777, 0.782 | Paddy (Dhan); Wheat; Wheat | no |
