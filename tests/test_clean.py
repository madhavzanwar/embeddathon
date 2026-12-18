from scripts.clean_data import (answer_adds_little, is_junk_answer, display_answer, is_referral_only, norm_key, strip_prefix, answer_lang, build, clean_text, is_template, keep_record,
                                mask_pii, script_of)


def test_html_entities_decoded():
    assert clean_text("&#2406;&#2406;") == "००"


def test_mask_phone_keeps_helpline():
    s, n = mask_pii("call 9876543210 or 1800-180-1551, mail a@b.com")
    assert "9876543210" not in s and "1800-180-1551" in s and "a@b.com" not in s and n == 2


def test_long_digits_masked():
    s, n = mask_pii("acct 1234 5678 9012")
    assert "1234" not in s and n == 1


def test_template_and_generic():
    assert is_template("Farmer asked query on Weather") and is_template("agri info.")
    assert not is_template("control of thrips in onion")


def test_keep_record_filters():
    assert not keep_record("weather today", "clear sky today ok", "Weather", "x")
    assert not keep_record("ok", "spray something now please", "", "")
    assert keep_record("control of blight attack in cotton", "Spray Redomil Gold 30gm per 15 liter water", "Plant Protection", "Fibre")


def test_language_labels():
    assert answer_lang("Spray 30 ml water", "MAHARASHTRA") == "en"
    assert answer_lang("भुईमूग जाती टीएजी", "MAHARASHTRA") == "mr"
    assert answer_lang("गेहूं की किस्में", "UTTAR PRADESH") == "hi"
    assert answer_lang("गेहूं में यूरिया का प्रयोग करें", "MAHARASHTRA") == "hi"
    assert answer_lang("kisan ji coper oxiclorid 4 gram dawa pani ke hisab se spray kare", "UP") is None
    assert answer_lang("கேள்வி பதில்", "TAMILNADU") == "ta"
    assert answer_lang("നെല്ല് കൃഷി വിവരങ്ങൾ", "KERALA") is None
    assert answer_lang("गेहूं बाजरा", "TAMILNADU") is None
    assert answer_lang("गेहूं बाजरा", "TAMILNADU", return_ambiguous=True) == "ambiguous"
    assert script_of("123") == "none"


def _row(q, a, state="MAHARASHTRA", crop="Cotton", year=2019):
    return {"QueryText": q, "KccAns": a, "StateName": state, "DistrictName": "PUNE", "Crop": crop,
            "QueryType": "Plant Protection", "Category": "Fibre", "CreatedOn": f"{year}-03-02T10:00:00", "year": year}


def test_build_dedupes_and_drops_old():
    rows = [_row("control of blight attack cotton", "Spray Redomil Gold 30gm per 15 liter"),
            _row("Control of blight attack cotton!", "Spray Redomil Gold 30gm per 15 liter"),
            _row("control of blight attack cotton", "Spray something else entirely here"),
            _row("old question about cotton pests", "Spray something old enough here", year=2013)]
    corpus, held, stats = build(rows)
    assert stats["drop_dup_pair"] == 1 and stats["drop_dup_question"] == 1 and stats["drop_old"] == 1


def test_strip_prefix():
    assert strip_prefix("FARMER ASKED ABOUT SUCKING PEST IN COTTON ?") == "SUCKING PEST IN COTTON"
    assert strip_prefix("Asking about control of thrips in onion") == "control of thrips in onion"
    assert strip_prefix("control of blight") == "control of blight"


def test_farmer_lead_and_price_rows():
    assert strip_prefix("Farmer ask about attack of pink bollworm") == "attack of pink bollworm"
    assert strip_prefix("farmers wants to know about thrips control") == "thrips control"
    assert not keep_record("onion price today in pune market", "Rs 20 per kg today in market", "", "")
    assert not keep_record("wheat support information please", "17/02/2023 Mandi : Jodhpur Commodity wheat", "", "")


def test_registration_numbers_masked():
    s, n = mask_pii("पंजीकरण संख्या UP127592253 है")
    assert "UP127592253" not in s and n == 1


def _many(n, lang_state, ans_word, crop_prefix="Crop"):
    # unique questions/answers/crops so nothing is de-duplicated or crop-capped
    tail = "उत्तर क्रमांक दिलेला" if ans_word != "spray" else "answer number given now"
    return [_row(f"question number {i} about pest {lang_state}", f"{ans_word} {tail} {i}", state=lang_state,
                 crop=f"{crop_prefix}{i}") for i in range(n)]


def test_round_robin_and_quota():
    rows = (_many(10, "UTTAR PRADESH", "गेहूं में करें") + _many(10, "MAHARASHTRA", "फवारणी करा आहे")
            + _many(10, "PUNJAB", "spray"))
    corpus, held, st = build(rows, quota={"mr": 3, "hi": 3, "en": 3}, heldout_per_lang=1)
    assert [c["answer_lang"] for c in corpus] == ["mr", "hi", "en"] * 3
    assert len(held) == 3 and st["available_en"] == 10 and st["short_of_quota_mr"] == 0
    assert not ({c["question"] for c in corpus} & {h["question"] for h in held})


def test_reservoir_bounded_and_short_quota_reported():
    corpus, held, st = build(_many(50, "PUNJAB", "spray"), quota={"mr": 2, "hi": 0, "en": 20},
                             heldout_per_lang=0, reservoir=10)
    assert st["available_en"] == 50 and len(corpus) == 10 and st["short_of_quota_en"] == 10
    assert st["short_of_quota_mr"] == 2


def test_iter_rows_renames_and_drops(tmp_path):
    import pyarrow as pa, pyarrow.parquet as pq
    from scripts.clean_data import iter_rows
    t = pa.table({"KCCCallID": [1], "QueryText": ["q"], "KccAns": ["a"], "_Year": [2019], "_StateCD": ["01"], "BlockName": ["X"]})
    pq.write_table(t, tmp_path / "part-0.parquet")
    r = list(iter_rows(str(tmp_path)))[0]
    assert r["year"] == 2019 and "KCCCallID" not in r and "BlockName" not in r and "_StateCD" not in r


def test_norm_key_keeps_devanagari_vowel_signs():
    assert norm_key("कीट") != norm_key("कट")
    assert norm_key("Control  of BLIGHT!") == "control of blight"
    assert norm_key("बोंडअळी, नियंत्रण।") == "बोंडअळी नियंत्रण"


def test_display_strips_salutation():
    assert display_answer("x y", "श्रीमान जी धान की फसल में यूरिया डालें") == "धान की फसल में यूरिया डालें"
    assert display_answer("x y", "प्रिय किसान भाई, गेहूं में सिंचाई करें") == "गेहूं में सिंचाई करें"


def test_display_sentence_case_keeps_doses_and_acronyms():
    d = display_answer("thrips in onion", "SPRAY FIPRONIL 5% SC 2 ML PER LITER WATER. USE NPK 19:19:19")
    assert d == "Spray fipronil 5% SC 2 ml per liter water. Use NPK 19:19:19"


def test_display_removes_echoed_question():
    q = "how to control fungal disease in radish"
    a = "Information regarding how to control fungal disease in radish ?spray mancozeb @ 2 gm per litre"
    assert display_answer(q, a) == "Spray mancozeb @ 2 gm per litre"


def test_display_leaves_normal_text():
    a = "Spray Redomil Gold 30gm per 15 liter water"
    assert display_answer("blight in cotton", a) == a


def test_referral_only():
    assert is_referral_only("please contact your nearest KVK")
    assert is_referral_only("कृषि विभाग से संपर्क करें")
    assert not is_referral_only("spray 2 ml imidacloprid and contact KVK if needed")


def test_answer_repeat_cap():
    rows = [_row(f"question number {i} about pests here", "spray carbendazim 2 gm per litre water", state="PUNJAB", crop=f"C{i}") for i in range(10)]
    corpus, held, st = build(rows, quota={"mr": 0, "hi": 0, "en": 10}, heldout_per_lang=0)
    assert len(corpus) == 3 and st["drop_answer_repeat_cap"] == 7


def test_junk_answers():
    for a in ("TEST CALL FROM KCC COIMBATORE MANAGER", "CALL DISCONNECTED DUE TO NET WORK PROBLEM", "--not sure about the question", "NA"):
        assert is_junk_answer(a)
    assert not is_junk_answer("Spray mancozeb 2 gm per litre")


def test_iter_rows_multiple_sources(tmp_path):
    import pyarrow as pa, pyarrow.parquet as pq
    from scripts.clean_data import iter_rows
    (tmp_path / "d").mkdir()
    pq.write_table(pa.table({"QueryText": ["a"], "_Year": [2019]}), tmp_path / "d" / "p.parquet")
    pq.write_table(pa.table({"QueryText": ["b"], "year": [2023]}), tmp_path / "m.parquet")
    rows = list(iter_rows(str(tmp_path / "d"), str(tmp_path / "m.parquet")))
    assert [r["year"] for r in rows] == [2019, 2023]


def test_display_leading_dashes_and_double_salutation():
    assert display_answer("x y", "--श्रीमान जी कृषि यंत्र किराए पर लें") == "कृषि यंत्र किराए पर लें"
    assert display_answer("x y", "किसान भाई किसान भाई आप एमपी किसान एप लें") == "आप एमपी किसान एप लें"


def test_price_and_echo_records_dropped():
    assert not keep_record("asked about cotton crop in parbhani", "कापूस पिकाचे आजचे बाजारभाव परभणी ४८०० रु /क्विंटल", "", "")
    assert not keep_record("tomato rate at bangalore market", "TOMATO RATE AT BANGALORE 1000-1500 RS PER QUINTLE", "", "")
    assert answer_adds_little("VOICE WAS NOT AUDIBLE PLEASE CALL", "Voice was not audible please call again")
    assert not answer_adds_little("thrips in onion", "thrips in onion spray fipronil 2 ml per litre")
    assert not keep_record("fertiliser use in different crops", "fertiliser use in different crops explained", "", "")


# ---- one person's own case (found in the 15 Dec audit). Invented names below, same shapes as the data.
import pytest as _pt
from scripts.clean_data import personal_case


@_pt.mark.parametrize("q,a", [
    ("PM kisan status", "RAMU KUMAR, आपका आवेदन पंचायत स्तर से रद्द कर दिया गया हैं |Remark: reject"),
    ("KALIA status of ABCD EFGH", "KALIA status of ABCD EFGH- Ineligible. Another member of the family got benefit."),
    ("PM Kisan status", "PM KISAN Scheme status of Abcd Efgh- You already got your installments."),
    ("wheat registration", "किसान भाई आपके पंजीयन को स्वीकार कर दिया गया है"),
    ("subsidy", "Searched Records: आवेदक का नाम :: ABCD EFGH जिला:: XYZ"),
    ("status", "Your Final verification is in progress. So advised to wait."),
    ("अर्ज", "तुमचा अर्ज मंजूर झाला आहे"),
])
def test_personal_case_dropped(q, a):
    assert personal_case(q, a)


@_pt.mark.parametrize("q,a", [
    ("pink bollworm control", "SPRAY EMAMECTIN BENZOATE 5 SG 4 GM PER 10 LITRE WATER"),
    ("bank loan", "contact with your nearest bank branch where you have your account"),
    ("FYM nutrient status of FYM", "FYM has 0.5% N"),
    ("PM Kisan scheme", "प्रधानमंत्री किसान सम्मान निधि योजना में आपको आवेदन करना होगा, नजदीकी CSC पर जाएं"),
    ("status of PM KISAN", "Visit pmkisan.gov.in"),
    ("onion blight", "श्री मान जी मैनकोजेब 2.5 ग्राम प्रति लीटर पानी में छिड़काव करें"),
])
def test_general_advice_kept(q, a):
    assert not personal_case(q, a)


def test_display_strips_spaced_shri_maan_ji():
    from scripts.clean_data import display_answer
    assert display_answer("q", "श्री मान जी यूरिया 25 किलो /एकर की दर से बुरकाव करे").startswith("यूरिया")
    assert display_answer("q", "श्रीमान जी, यूरिया 25 किलो").startswith("यूरिया")


def test_place_names_match_call_counter():
    from scripts.clean_data import place
    from scripts.aggregate_calls import norm
    for raw in ["Y S R ", "  NASIK", "EAST  NIMAR", "Jammu And Kashmir"]:
        assert place(raw) == norm(raw)
    assert place("Y S R ") == "Y S R"


import pytest as _pt2


@_pt2.mark.parametrize("a,start", [
    ("प्रिये किसान भाई आप अपनी धान फसल में माहु कीटो की रोकथाम", "आप अपनी"),
    ("प्रिय शेतकरी बंधू डिटेल आपल्याकडे उपलब्ध झालेले नाही", "डिटेल"),
    ("प्रिय श्रीमान जी अधिक बारिश की वजह से आप की फसल", "अधिक"),
    ("प्रिय किशान भाई धनिया की जल्दी अंकुरन के लिए", "धनिया"),
    ("Sir, it is not possible for us to provide contact number", "It is"),
    ("किसानों को सलाह दी जाती है कि यूरिया डालें", "किसानों"),      # not a greeting: whole word only
    ("प्रियंका ने पूछा यूरिया कितना डालें", "प्रियंका"),
    ("Sirsa district farmers should sow early", "Sirsa"),
    ("किसान सम्मान निधि के लिए आप अपने जिले के उप निदेशक से मिलें", "किसान सम्मान"),   # scheme name, not a greeting
    ("किसान क्रेडिट कार्ड लोन की जानकारी के लिए नजदीकी बैंक", "किसान क्रेडिट"),
    ("महोदया जी आप अपने लेखपाल या राजस्व विभाग में संपर्क करें", "महोदया"),
])
def test_salutation_variants_whole_word(a, start):
    from scripts.clean_data import display_answer
    assert display_answer("q", a).startswith(start)


# ---- standard vowel letters (UI request a, 16 Dec)
def test_display_uses_single_vowel_letters_and_keeps_original():
    from scripts.clean_data import display_answer
    a = "ह्युमिक अॅसिड 30 मिली व कॉपर अॉक्सिक्लोराईड 15 लिटर पाण्यात फवारणी करावी"
    d = display_answer("q", a)
    assert "ॲसिड" in d and "ऑक्सिक्लोराईड" in d and "अॅ" not in d and "अॉ" not in d
    assert "अॅ" in a                                                  # the original is not touched


def test_word_search_treats_both_spellings_alike():
    from app.textutil import tokens
    assert tokens("अॅसिड") == tokens("ॲसिड") == ["ॲसिड"]
    assert tokens("अाणि") == tokens("आणि")


def test_corpus_display_has_no_two_character_vowels():
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "data" / "corpus.jsonl"
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()]
    assert not [r["id"] for r in rows if any(b in r["answer_display"] for b in ("अॅ", "अॉ", "आॅ", "अा"))]


# ---- multilingual Indic support, boilerplate/crop rules, BM25 & facets
def test_multilingual_answer_lang_and_ambiguous_detection():
    assert answer_lang("કપાસમાં ગુલાબી ઈયળ માટે દવા છાંટો", "GUJARAT") == "gu"
    assert answer_lang("ਕਣਕ ਦੀ ਫ਼ਸਲ ਵਿੱਚ ਯੂਰੀਆ ਪਾਓ", "PUNJAB") == "pa"
    assert answer_lang("వరి పంటలో ఆకు ముడత నివారణ", "ANDHRA PRADESH") == "te"
    assert answer_lang("ଧାନ ଫସଲରେ ରୋଗ ନିୟନ୍ତ୍ରଣ କରନ୍ତୁ", "ODISHA") == "or"
    assert answer_lang("ಭತ್ತದ ಬೆಳೆಗೆ ರೋಗ ನಿರೋಧಕ ಸಿಂಪಡಿಸಿ", "KARNATAKA") == "kn"
    assert answer_lang("ধানের পোকা দমনের জন্য স্প্রে করুন", "WEST BENGAL") == "bn"
    assert answer_lang("ধান খেতিৰ বাবে ৰোগ নিয়ন্ত্ৰণ কৰক", "ASSAM") == "as"
    assert answer_lang("ধান পোক দমন", "BIHAR") is None
    assert answer_lang("ধান পোক দমন", "BIHAR", return_ambiguous=True) == "ambiguous_bn_as"
    assert answer_lang("Spray chlorantraniliprole వరి పంటలో పిచికారి చేయాలి", "ANDHRA PRADESH") is None
    assert answer_lang("Spray chlorantraniliprole వరి పంటలో పిచికారి చేయాలి", "ANDHRA PRADESH", return_ambiguous=True) == "ambiguous_code_mixed"


def test_script_counts_combining_marks_and_code_mixed_boundary():
    from scripts.clean_data import _script_counts
    # Combining marks/vowel signs count toward Indic script; dandas and Indic digits are excluded.
    assert _script_counts("వరి।॥ ౧౨౩") == {"te": 3}
    assert _script_counts("நெல்।॥ ௦௧௨") == {"ta": 4}
    assert _script_counts("કપાસ।॥ ૦૧૨") == {"gu": 4}
    # 30% secondary script (7 Telugu chars/marks + 3 Latin = 30% lat) -> stays 'te', not code-mixed
    assert script_of("వరిపిచి abc") == "te"
    assert answer_lang("వరిపిచి abc", "ANDHRA PRADESH") == "te"
    # 35% secondary script (13 Telugu chars/marks + 7 Latin = 35% lat) -> ambiguous_code_mixed
    assert script_of("వరిపంటలోపిచిక abcdefg") == "ambiguous_code_mixed"
    assert answer_lang("వరిపంటలోపిచిక abcdefg", "ANDHRA PRADESH") is None
    assert answer_lang("వరిపంటలోపిచిక abcdefg", "ANDHRA PRADESH", return_ambiguous=True) == "ambiguous_code_mixed"


def test_indic_vowel_signs_preserved_in_tokens_and_norm_key():
    from app.textutil import content_tokens, tokens
    assert tokens("કપાસમાં દવા છાંટો।") == ["કપાસમાં", "દવા", "છાંટો"]
    assert tokens("ਕਣਕ ਦੀ ਖੇਤੀ॥") == ["ਕਣਕ", "ਦੀ", "ਖੇਤੀ"]
    assert tokens("நெல் பயிர் மேலாண்மை") == ["நெல்", "பயிர்", "மேலாண்மை"]
    assert tokens("వరి పంట తెగులు") == ["వరి", "పంట", "తెగులు"]
    assert tokens("ধানের রোগ দমন") == ["ধানের", "রোগ", "দমন"]
    assert tokens("ଧାନ ରୋଗ ନିୟନ୍ତ୍ରଣ") == ["ଧାନ", "ରୋଗ", "ନିୟନ୍ତ୍ରଣ"]
    assert norm_key("કીટ") != norm_key("કટ")
    assert norm_key("ਕੀਟ") != norm_key("ਕਟ")
    assert norm_key("நெல்") != norm_key("நல்")
    assert norm_key("వరి") != norm_key("వర")
    assert norm_key("ধান") != norm_key("ধন")
    assert norm_key("ଧାନ") != norm_key("ଧନ")
    assert norm_key("ಭತ್ತ") != norm_key("ಭತ")
    assert content_tokens("કપાસમાં ગુલાબી ઈયળ માટે શું કરવું") == ["કપાસમાં", "ગુલાબી", "ઈયળ"]


def test_gujarati_npk_digits_not_dropped_as_pii():
    s, n = mask_pii("કપાસમાં ખાતર ૨૦-૨૦-૦૦-૧૩ અને ૧૯-૧૯-૧૯ આપવું")
    assert n == 0 and "૨૦-૨૦-૦૦-૧૩" in s
    rows = [_row("fertilizer dose in cotton crop", "કપાસમાં ખાતર ૨૦-૨૦-૦૦-૧૩ અને ૧૯-૧૯-૧૯ આપવું", state="GUJARAT", crop="Cotton")]
    corpus, _, st = build(rows, quota={"gu": 1}, heldout_per_lang=0)
    assert st.get("drop_pii", 0) == 0 and len(corpus) == 1 and corpus[0]["answer_lang"] == "gu"
    assert not keep_record("૯૮૭૬૫૪૩૨૧૦ ૯૮૭૬૫", "કપાસમાં ખાતર ૨૦-૨૦-૦૦-૧૩ આપવું", "", "")


def test_regional_thank_you_boilerplate_and_bad_crop_filtered():
    assert is_junk_answer("Thank you for calling Kisan Call Centre")
    assert is_junk_answer("કિસાન કોલ સેન્ટરમાં કોલ કરવા બદલ ધન્યવાદ")
    assert is_junk_answer("ધન્યવાદ કિસાન કોલ સેંટર માં કોલ કરવા બદલ")
    assert is_junk_answer("કિસાન કોલ સેન્ટર માં કોલ કર્યા બદલ આપનો આભાર.")
    assert not is_junk_answer("કપાસમાં દવા વાપરેલ છે જેથી 2-5 દિવસ રાહ જોવી અને પછી કિસાન કોલ સેંટર માં સંપર્ક કરવો.")
    assert not keep_record("ask about cotton crop", "Thank you for calling Kisan Call Centre today", "", "")
    assert not keep_record("ask about cotton crop", "કિસાન કોલ સેન્ટરમાં કોલ કરવા બદલ આપનો આભાર", "", "")
    assert not keep_record("control of blight in cotton", "Spray mancozeb 2 gm per litre water", "", "", crop="0")
    assert not keep_record("control of blight in cotton", "Spray mancozeb 2 gm per litre water", "", "", crop="10702")
    rows = [
        _row("control of blight attack in cotton", "Spray Redomil Gold 30gm per 15 liter water", crop="0"),
        _row("control of rust attack in wheat", "Spray propiconazole 1 ml per liter water", crop="10702"),
        _row("control of thrips attack in onion", "Spray fipronil 2 ml per liter water", crop="Onion"),
    ]
    corpus, _, st = build(rows, quota={"en": 2}, heldout_per_lang=0)
    assert st["drop_bad_crop"] == 2 and len(corpus) == 1 and corpus[0]["crop"] == "Onion"


def test_keep_call_id_provenance_opt_in(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from scripts.clean_data import iter_rows
    t = pa.table({
        "KCCCallID": [4757412],
        "QueryText": ["top dressing fertilizer management for groundnut"],
        "KccAns": ["கேள்வி நிலக்கடலை உர மேலாண்மை யூரியா கிலோ இடவும்"],
        "StateName": ["TAMILNADU"],
        "DistrictName": ["SALEM"],
        "Crop": ["Groundnut"],
        "QueryType": ["Nutrient Management"],
        "Category": ["Oilseeds"],
        "CreatedOn": ["2021-06-01"],
        "_Year": [2021],
    })
    pq.write_table(t, tmp_path / "part-0.parquet")
    default_rows = list(iter_rows(str(tmp_path)))
    assert "KCCCallID" not in default_rows[0]
    kept_rows = list(iter_rows(str(tmp_path), keep_call_id=True))
    assert kept_rows[0]["KCCCallID"] == 4757412
    corpus, _, _ = build(kept_rows, quota={"ta": 1}, heldout_per_lang=0, keep_call_id=True)
    assert len(corpus) == 1 and corpus[0]["kcc_call_id"] == 4757412


def test_multilingual_bm25_word_hits_use_bm25_ans_and_facets_keep_indic_crops():
    from app.param2 import Embedder
    from app.search import Searcher, _is_devanagari, _is_indic

    corpus = [
        {"id": "t1", "question": "paddy leaf folder control", "answer": "நெல் இலை சுருட்டு புழு கட்டுப்பாடு தெளிக்கவும்", "crop": "நெல்", "state": "TAMILNADU", "answer_lang": "ta", "embed_text": "Paddy: paddy leaf folder control"},
        {"id": "t2", "question": "paddy stem borer control", "answer": "వరి కాండం తొలుచు పురుగు నివారణకు మందు పిచికారి చేయాలి", "crop": "వరి", "state": "ANDHRA PRADESH", "answer_lang": "te", "embed_text": "Paddy: paddy stem borer control"},
        {"id": "t3", "question": "pink bollworm in cotton", "answer": "કપાસમાં ગુલાબી ઈયળ નિયંત્રણ માટે દવા છાંટો", "crop": "કપાસ", "state": "GUJARAT", "answer_lang": "gu", "embed_text": "Cotton: pink bollworm in cotton"},
        {"id": "t4", "question": "yellow rust in wheat", "answer": "ਕਣਕ ਵਿੱਚ ਪੀਲੀ ਕੁੰਗੀ ਦੀ ਰੋਕਥਾਮ ਲਈ ਛਿੜਕਾਅ ਕਰੋ", "crop": "ਕਣਕ", "state": "PUNJAB", "answer_lang": "pa", "embed_text": "Wheat: yellow rust in wheat"},
        {"id": "t5", "question": "cabbage aphid control", "answer": "गोभी में माहू नियंत्रण के लिए छिड़काव करें", "crop": "गोभी", "state": "UTTAR PRADESH", "answer_lang": "hi", "embed_text": "Cabbage: cabbage aphid control"},
        {"id": "t6", "question": "sesame pest control", "answer": "तीळ पिकावरील किडीचे नियंत्रण करावे", "crop": "तीळ", "state": "MAHARASHTRA", "answer_lang": "mr", "embed_text": "Sesame: sesame pest control"},
        {"id": "bad1", "question": "bad crop zero", "answer": "spray water only", "crop": "0", "state": "0", "answer_lang": "en", "embed_text": "0: bad crop zero"},
        {"id": "bad2", "question": "bad crop digits", "answer": "spray water only", "crop": "१०७०२", "state": "10702", "answer_lang": "en", "embed_text": "10702: bad crop digits"},
        {"id": "bad3", "question": "bad crop short", "answer": "spray water only", "crop": "का", "state": "A", "answer_lang": "en", "embed_text": "A: bad crop short"},
        {"id": "bad4", "question": "bad crop mixed code", "answer": "spray water only", "crop": "क१२ख", "state": "1A", "answer_lang": "en", "embed_text": "1A: bad crop mixed code"},
        {"id": "bad5", "question": "bad crop tamil numeral", "answer": "spray water only", "crop": "௰௱", "state": "Others", "answer_lang": "en", "embed_text": "Others: bad crop tamil numeral"},
    ]
    cfg = {"top_k_show": 3, "top_k_candidates": 20, "same_language_bonus": 0.0, "helpline": "1800-180-1551",
           "max_facets": 10, "not_sure": {"min_top1_cosine": None, "min_margin_top1_top3": None}}
    e = Embedder(backend="hash_standin")
    s = Searcher(corpus, e.embed([c["embed_text"] for c in corpus], kind="document"), {"backend": "hash_standin"}, e, cfg)

    assert _is_devanagari is _is_indic
    for query, want_id in [("நெல் சுருட்டு புழு", "t1"), ("వరి కాండం పురుగు", "t2"), ("કપાસમાં ગુલાબી ઈયળ", "t3"), ("ਕਣਕ ਪੀਲੀ ਕੁੰਗੀ", "t4")]:
        assert _is_indic(query)
        assert s.bm25.search(query) == []
        order, _ = s._word_hits(query)
        assert order and corpus[order[0]]["id"] == want_id

    facets = s._facets(list(range(len(corpus))))
    crop_vals = {x["value"] for x in facets["crop"]}
    assert {"நெல்", "వరి", "કપાસ", "ਕਣਕ", "गोभी", "तीळ"} == crop_vals
    assert not (crop_vals & {"0", "१०७०२", "का", "क१२ख", "௰௱", "Others", "Na", "NA"})

