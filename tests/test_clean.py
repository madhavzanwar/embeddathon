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
    assert answer_lang("கேள்வி பதில்", "TAMILNADU") is None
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
