from scripts.clean_data import (answer_lang, build, clean_text, is_template, keep_record,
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
