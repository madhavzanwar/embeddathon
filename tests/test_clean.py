from scripts.clean_data import (strip_prefix, answer_lang, build, clean_text, is_template, keep_record,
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
            _row("old question about cotton pests", "Spray something old enough here", year=2010)]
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
