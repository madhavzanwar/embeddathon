# Evaluation (DRAFT, generated; owner must review the manual CSV)

Backend: `param2` | model: Param 2 Embedding | dim 2048 | records 40422 | vectors created 2026-12-16T09:48:13+00:00

## 1. Test questions by language and script (weak automatic match; proxy, not a human judgement)

| Language | Written in | N | Answerable | Words hit@1 | Words hit@3 | Meaning hit@1 | Meaning hit@3 | Only meaning found it | Only words found it |
|---|---|---|---|---|---|---|---|---|---|
| mr | devanagari | 17 | 17 | 59% | 82% | 35% | 41% | 1 | 8 |
| mr | romanised | 17 | 17 | 6% | 6% | 12% | 24% | 3 | 0 |
| hi | devanagari | 17 | 17 | 53% | 65% | 41% | 65% | 4 | 4 |
| hi | romanised | 17 | 17 | 18% | 24% | 12% | 24% | 1 | 1 |
| en | english | 16 | 16 | 75% | 88% | 75% | 94% | 1 | 0 |

Hit rates are over *answerable* questions only. Unanswerable questions are listed under Failures.

## 2. Held-out KCC questions (never in the corpus; Latin script as typed by call-centre staff)

| Answer language | N | Words hit@3 | Meaning hit@3 |
|---|---|---|---|
| mr | 150 | 32% | 17% |
| hi | 150 | 18% | 27% |
| en | 150 | 19% | 19% |

## 3. Query latency, meaning search incl. embedding call (ms, p50 / p95): 445 / 520

## 4. "Not sure" cut-off (suggestion from this data; config.json is NOT changed automatically)

- In-scope top-1 cosine: median 0.846; out-of-scope: median 0.626
- Suggested `min_top1_cosine` = 0.7298 (answers 100% of in-scope, lets through 6% of out-of-scope; cap 10%)
- Sample sizes: 84 in-scope, 16 out-of-scope (small: indicative only).

## 5. Failures (verbatim, grouped by script)

**devanagari**

- q02: meaning: no weak match in top 3 (122 answerable records): कांद्यावर करपा रोगासाठी कोणती फवारणी करावी
- q04: words: no weak match in top 3 (128 answerable records): तुरीच्या पिकावर शेंगा पोखरणारी अळी कशी थांबवावी
- q04: meaning: no weak match in top 3 (128 answerable records): तुरीच्या पिकावर शेंगा पोखरणारी अळी कशी थांबवावी
- q05: meaning: no weak match in top 3 (103 answerable records): हरभऱ्याला घाटे अळी लागली आहे काय करावे
- q06: meaning: no weak match in top 3 (174 answerable records): ऊस पिकासाठी खत व्यवस्थापन कसे करावे
- q07: words: no weak match in top 3 (32 answerable records): टोमॅटो पिकावर पाने मुरडणे रोग उपाय
- q08: meaning: no weak match in top 3 (21 answerable records): डाळिंबावरील तेलकट डाग रोग नियंत्रण
- q11: meaning: no weak match in top 3 (17 answerable records): भुईमूग पिकावर टिक्का रोगाचे नियंत्रण
- q12: meaning: no weak match in top 3 (26 answerable records): केळी पिकावरील करपा रोग उपाय
- q13: words: no weak match in top 3 (67 answerable records): हळद पिकात कंदकुज रोग कसा टाळावा
- q13: meaning: no weak match in top 3 (67 answerable records): हळद पिकात कंदकुज रोग कसा टाळावा
- q15: meaning: no weak match in top 3 (101 answerable records): आंब्याला मोहर येण्यासाठी काय करावे
- q16: meaning: no weak match in top 3 (134 answerable records): वांगी पिकावरील शेंडा व फळ पोखरणारी अळी
- q19: words: no weak match in top 3 (359 answerable records): धान की फसल में पत्तियां पीली पड़ रही हैं क्या डालें
- q21: words: no weak match in top 3 (51 answerable records): चने की फसल में फली छेदक कीट से बचाव
- q21: meaning: no weak match in top 3 (51 answerable records): चने की फसल में फली छेदक कीट से बचाव
- q22: meaning: no weak match in top 3 (19 answerable records): सरसों में माहू कीट का नियंत्रण
- q23: meaning: no weak match in top 3 (61 answerable records): आलू में झुलसा रोग की रोकथाम
- q24: words: no weak match in top 3 (32 answerable records): टमाटर के पौधों में पत्ती मुड़ने की समस्या
- q25: meaning: no weak match in top 3 (61 answerable records): प्याज की फसल में थ्रिप्स का उपचार
- q27: words: no weak match in top 3 (19 answerable records): मक्का में फॉल आर्मीवर्म कीट का नियंत्रण
- q28: words: no weak match in top 3 (70 answerable records): मूंग की उन्नत किस्में कौन सी हैं
- q28: meaning: no weak match in top 3 (70 answerable records): मूंग की उन्नत किस्में कौन सी हैं
- q33: words: no weak match in top 3 (54 answerable records): अरहर की फसल में उकठा रोग से बचाव
- q34: meaning: no weak match in top 3 (131 answerable records): बैंगन में तना और फल छेदक कीट का नियंत्रण

**romanised**

- r02: words: no weak match in top 3 (122 answerable records): kanda pikavar karpa rog sathi konti favarni karavi
- r02: meaning: no weak match in top 3 (122 answerable records): kanda pikavar karpa rog sathi konti favarni karavi
- r03: words: no weak match in top 3 (134 answerable records): soyabean var pane khanari ali ali ahe upay
- r03: meaning: no weak match in top 3 (134 answerable records): soyabean var pane khanari ali ali ahe upay
- r04: words: no weak match in top 3 (128 answerable records): tur var shenga pokharnari ali kashi thambvavi
- r04: meaning: no weak match in top 3 (128 answerable records): tur var shenga pokharnari ali kashi thambvavi
- r05: words: no weak match in top 3 (103 answerable records): harbhara la ghate ali lagli ahe kay karave
- r05: meaning: no weak match in top 3 (103 answerable records): harbhara la ghate ali lagli ahe kay karave
- r06: words: no weak match in top 3 (47 answerable records): mirchi pikavar fulkide thrips niyantran
- r07: words: no weak match in top 3 (21 answerable records): dalimb var telkat dag rog niyantran
- r07: meaning: no weak match in top 3 (21 answerable records): dalimb var telkat dag rog niyantran
- r08: words: no weak match in top 3 (174 answerable records): uss pikasathi khat vyavasthapan kase karave
- r08: meaning: no weak match in top 3 (174 answerable records): uss pikasathi khat vyavasthapan kase karave
- r10: words: no weak match in top 3 (359 answerable records): dhan ki fasal me patti peeli pad rahi hai kya dale
- r10: meaning: no weak match in top 3 (359 answerable records): dhan ki fasal me patti peeli pad rahi hai kya dale
- r11: words: no weak match in top 3 (47 answerable records): gehu me peela ratua rog ka ilaj batao
- r11: meaning: no weak match in top 3 (47 answerable records): gehu me peela ratua rog ka ilaj batao
- r12: words: no weak match in top 3 (51 answerable records): chane ki fasal me fali chhedak keet se bachav
- r12: meaning: no weak match in top 3 (51 answerable records): chane ki fasal me fali chhedak keet se bachav
- r13: words: no weak match in top 3 (19 answerable records): sarson me mahu keet ka niyantran
- r13: meaning: no weak match in top 3 (19 answerable records): sarson me mahu keet ka niyantran
- r14: words: no weak match in top 3 (61 answerable records): aloo me jhulsa rog ki roktham
- r14: meaning: no weak match in top 3 (61 answerable records): aloo me jhulsa rog ki roktham
- r15: words: no weak match in top 3 (61 answerable records): pyaz ki fasal me thrips ka upchar
- r15: meaning: no weak match in top 3 (61 answerable records): pyaz ki fasal me thrips ka upchar
- r16: words: no weak match in top 3 (32 answerable records): tamatar ke paudhe me patti mudne ki samasya
- r16: meaning: no weak match in top 3 (32 answerable records): tamatar ke paudhe me patti mudne ki samasya
- r17: words: no weak match in top 3 (32 answerable records): tomato var pane mudne rog upay
- r17: meaning: no weak match in top 3 (32 answerable records): tomato var pane mudne rog upay
- r18: words: no weak match in top 3 (329 answerable records): gahu che sudharit van konte ahet
- r18: meaning: no weak match in top 3 (329 answerable records): gahu che sudharit van konte ahet
- r19: words: no weak match in top 3 (17 answerable records): bhuimug var tikka rog niyantran
- r19: meaning: no weak match in top 3 (17 answerable records): bhuimug var tikka rog niyantran
- r20: words: no weak match in top 3 (26 answerable records): keli pikavaril karpa rog upay
- r20: meaning: no weak match in top 3 (26 answerable records): keli pikavaril karpa rog upay
- r21: words: no weak match in top 3 (67 answerable records): halad pikat kandkuj rog kasa talava
- r21: meaning: no weak match in top 3 (67 answerable records): halad pikat kandkuj rog kasa talava
- r22: words: no weak match in top 3 (135 answerable records): maka pikavaril lashkari ali niyantran
- r23: words: no weak match in top 3 (101 answerable records): ambyala mohar yenyasathi kay karave
- r23: meaning: no weak match in top 3 (101 answerable records): ambyala mohar yenyasathi kay karave
- r24: words: no weak match in top 3 (134 answerable records): vangi pikavaril shenda va fal pokharnari ali
- r24: meaning: no weak match in top 3 (134 answerable records): vangi pikavaril shenda va fal pokharnari ali
- r25: words: no weak match in top 3 (176 answerable records): bhat pikavar khodkida niyantran
- r26: words: no weak match in top 3 (16 answerable records): gannay me laal sadan rog se kaise bache
- r26: meaning: no weak match in top 3 (16 answerable records): gannay me laal sadan rog se kaise bache
- r28: words: no weak match in top 3 (70 answerable records): moong ki unnat kisme kaun si hai
- r28: meaning: no weak match in top 3 (70 answerable records): moong ki unnat kisme kaun si hai
- r30: meaning: no weak match in top 3 (15 answerable records): bhindi me peela mosaic rog ka ilaj
- r31: words: no weak match in top 3 (130 answerable records): mirch me patti mudne aur phool jhadne ki samasya
- r31: meaning: no weak match in top 3 (130 answerable records): mirch me patti mudne aur phool jhadne ki samasya
- r32: words: no weak match in top 3 (68 answerable records): lahsun ki fasal me khad kab aur kitni dale
- r32: meaning: no weak match in top 3 (68 answerable records): lahsun ki fasal me khad kab aur kitni dale
- r33: words: no weak match in top 3 (54 answerable records): arhar ki fasal me ukatha rog se bachav
- r33: meaning: no weak match in top 3 (54 answerable records): arhar ki fasal me ukatha rog se bachav
- r34: words: no weak match in top 3 (131 answerable records): baingan me tana aur fal chhedak keet ka niyantran

**english**

- q41: words: no weak match in top 3 (114 answerable records): Pod borer attack in gram what to spray
- q41: meaning: no weak match in top 3 (114 answerable records): Pod borer attack in gram what to spray
- q50: words: no weak match in top 3 (55 answerable records): Seed treatment for groundnut before sowing

## 6. Caveats
- Weak matches use crop + keyword rules; they can be wrong both ways. The manual CSV is the real judgement.
- Test questions were drafted by the developer, not collected from farmers; owner review pending.
- Corpus questions are Latin-script (typed by call-centre staff); Devanagari queries test cross-script matching.
- Small samples per cell (about 16-17); no confidence intervals. Treat differences under ~3 questions as noise.