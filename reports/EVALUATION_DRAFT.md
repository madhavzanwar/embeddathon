# Evaluation (DRAFT, generated; owner must review the manual CSV)

Backend: `param2` | model: Param 2 Embedding | dim 2048 | records 45000 | vectors created 2026-12-16T14:07:47+00:00

## 1. Test questions by language and script (weak automatic match; proxy, not a human judgement)

| Language | Written in | N | Answerable | Words hit@1 | Words hit@3 | Meaning hit@1 | Meaning hit@3 | Only meaning found it | Only words found it |
|---|---|---|---|---|---|---|---|---|---|
| mr | devanagari | 17 | 17 | 59% | 82% | 29% | 53% | 1 | 6 |
| mr | romanised | 17 | 17 | 6% | 6% | 6% | 18% | 2 | 0 |
| hi | devanagari | 17 | 17 | 65% | 76% | 59% | 71% | 2 | 3 |
| hi | romanised | 17 | 17 | 6% | 24% | 12% | 41% | 4 | 1 |
| en | english | 16 | 16 | 75% | 88% | 81% | 88% | 1 | 1 |

Hit rates are over *answerable* questions only. Unanswerable questions are listed under Failures.

## 2. Held-out KCC questions (never in the corpus; Latin script as typed by call-centre staff)

| Answer language | N | Words hit@3 | Meaning hit@3 |
|---|---|---|---|
| mr | 150 | 31% | 16% |
| hi | 150 | 20% | 27% |
| en | 150 | 19% | 15% |

## 3. Query latency, meaning search incl. embedding call (ms, p50 / p95): 766 / 2245

## 4. "Not sure" cut-off (suggestion from this data; config.json is NOT changed automatically)

- In-scope top-1 cosine: median 0.822; out-of-scope: median 0.596
- Suggested `min_top1_cosine` = 0.7089 (answers 98% of in-scope, lets through 6% of out-of-scope; cap 10%)
- Sample sizes: 84 in-scope, 16 out-of-scope (small: indicative only).

## 5. Failures (verbatim, grouped by script)

**devanagari**

- q02: meaning: no weak match in top 3 (131 answerable records): कांद्यावर करपा रोगासाठी कोणती फवारणी करावी
- q04: words: no weak match in top 3 (139 answerable records): तुरीच्या पिकावर शेंगा पोखरणारी अळी कशी थांबवावी
- q04: meaning: no weak match in top 3 (139 answerable records): तुरीच्या पिकावर शेंगा पोखरणारी अळी कशी थांबवावी
- q05: meaning: no weak match in top 3 (120 answerable records): हरभऱ्याला घाटे अळी लागली आहे काय करावे
- q06: meaning: no weak match in top 3 (191 answerable records): ऊस पिकासाठी खत व्यवस्थापन कसे करावे
- q07: words: no weak match in top 3 (34 answerable records): टोमॅटो पिकावर पाने मुरडणे रोग उपाय
- q08: meaning: no weak match in top 3 (24 answerable records): डाळिंबावरील तेलकट डाग रोग नियंत्रण
- q12: meaning: no weak match in top 3 (31 answerable records): केळी पिकावरील करपा रोग उपाय
- q13: words: no weak match in top 3 (76 answerable records): हळद पिकात कंदकुज रोग कसा टाळावा
- q13: meaning: no weak match in top 3 (76 answerable records): हळद पिकात कंदकुज रोग कसा टाळावा
- q16: meaning: no weak match in top 3 (155 answerable records): वांगी पिकावरील शेंडा व फळ पोखरणारी अळी
- q19: words: no weak match in top 3 (406 answerable records): धान की फसल में पत्तियां पीली पड़ रही हैं क्या डालें
- q20: meaning: no weak match in top 3 (54 answerable records): गेहूं में पीला रतुआ रोग का इलाज बताइए
- q21: words: no weak match in top 3 (58 answerable records): चने की फसल में फली छेदक कीट से बचाव
- q21: meaning: no weak match in top 3 (58 answerable records): चने की फसल में फली छेदक कीट से बचाव
- q22: meaning: no weak match in top 3 (22 answerable records): सरसों में माहू कीट का नियंत्रण
- q24: words: no weak match in top 3 (34 answerable records): टमाटर के पौधों में पत्ती मुड़ने की समस्या
- q25: meaning: no weak match in top 3 (65 answerable records): प्याज की फसल में थ्रिप्स का उपचार
- q27: words: no weak match in top 3 (19 answerable records): मक्का में फॉल आर्मीवर्म कीट का नियंत्रण
- q27: meaning: no weak match in top 3 (19 answerable records): मक्का में फॉल आर्मीवर्म कीट का नियंत्रण

**romanised**

- r02: words: no weak match in top 3 (131 answerable records): kanda pikavar karpa rog sathi konti favarni karavi
- r02: meaning: no weak match in top 3 (131 answerable records): kanda pikavar karpa rog sathi konti favarni karavi
- r03: words: no weak match in top 3 (151 answerable records): soyabean var pane khanari ali ali ahe upay
- r03: meaning: no weak match in top 3 (151 answerable records): soyabean var pane khanari ali ali ahe upay
- r04: words: no weak match in top 3 (139 answerable records): tur var shenga pokharnari ali kashi thambvavi
- r04: meaning: no weak match in top 3 (139 answerable records): tur var shenga pokharnari ali kashi thambvavi
- r05: words: no weak match in top 3 (120 answerable records): harbhara la ghate ali lagli ahe kay karave
- r05: meaning: no weak match in top 3 (120 answerable records): harbhara la ghate ali lagli ahe kay karave
- r06: words: no weak match in top 3 (49 answerable records): mirchi pikavar fulkide thrips niyantran
- r06: meaning: no weak match in top 3 (49 answerable records): mirchi pikavar fulkide thrips niyantran
- r07: words: no weak match in top 3 (24 answerable records): dalimb var telkat dag rog niyantran
- r07: meaning: no weak match in top 3 (24 answerable records): dalimb var telkat dag rog niyantran
- r08: words: no weak match in top 3 (191 answerable records): uss pikasathi khat vyavasthapan kase karave
- r08: meaning: no weak match in top 3 (191 answerable records): uss pikasathi khat vyavasthapan kase karave
- r10: words: no weak match in top 3 (406 answerable records): dhan ki fasal me patti peeli pad rahi hai kya dale
- r10: meaning: no weak match in top 3 (406 answerable records): dhan ki fasal me patti peeli pad rahi hai kya dale
- r11: words: no weak match in top 3 (54 answerable records): gehu me peela ratua rog ka ilaj batao
- r11: meaning: no weak match in top 3 (54 answerable records): gehu me peela ratua rog ka ilaj batao
- r12: words: no weak match in top 3 (58 answerable records): chane ki fasal me fali chhedak keet se bachav
- r12: meaning: no weak match in top 3 (58 answerable records): chane ki fasal me fali chhedak keet se bachav
- r13: words: no weak match in top 3 (22 answerable records): sarson me mahu keet ka niyantran
- r13: meaning: no weak match in top 3 (22 answerable records): sarson me mahu keet ka niyantran
- r14: words: no weak match in top 3 (63 answerable records): aloo me jhulsa rog ki roktham
- r14: meaning: no weak match in top 3 (63 answerable records): aloo me jhulsa rog ki roktham
- r15: words: no weak match in top 3 (65 answerable records): pyaz ki fasal me thrips ka upchar
- r15: meaning: no weak match in top 3 (65 answerable records): pyaz ki fasal me thrips ka upchar
- r16: words: no weak match in top 3 (34 answerable records): tamatar ke paudhe me patti mudne ki samasya
- r16: meaning: no weak match in top 3 (34 answerable records): tamatar ke paudhe me patti mudne ki samasya
- r17: words: no weak match in top 3 (34 answerable records): tomato var pane mudne rog upay
- r17: meaning: no weak match in top 3 (34 answerable records): tomato var pane mudne rog upay
- r18: words: no weak match in top 3 (373 answerable records): gahu che sudharit van konte ahet
- r18: meaning: no weak match in top 3 (373 answerable records): gahu che sudharit van konte ahet
- r19: words: no weak match in top 3 (19 answerable records): bhuimug var tikka rog niyantran
- r19: meaning: no weak match in top 3 (19 answerable records): bhuimug var tikka rog niyantran
- r20: words: no weak match in top 3 (31 answerable records): keli pikavaril karpa rog upay
- r20: meaning: no weak match in top 3 (31 answerable records): keli pikavaril karpa rog upay
- r21: words: no weak match in top 3 (76 answerable records): halad pikat kandkuj rog kasa talava
- r21: meaning: no weak match in top 3 (76 answerable records): halad pikat kandkuj rog kasa talava
- r22: words: no weak match in top 3 (148 answerable records): maka pikavaril lashkari ali niyantran
- r23: words: no weak match in top 3 (111 answerable records): ambyala mohar yenyasathi kay karave
- r24: words: no weak match in top 3 (155 answerable records): vangi pikavaril shenda va fal pokharnari ali
- r24: meaning: no weak match in top 3 (155 answerable records): vangi pikavaril shenda va fal pokharnari ali
- r25: words: no weak match in top 3 (205 answerable records): bhat pikavar khodkida niyantran
- r25: meaning: no weak match in top 3 (205 answerable records): bhat pikavar khodkida niyantran
- r26: words: no weak match in top 3 (16 answerable records): gannay me laal sadan rog se kaise bache
- r27: meaning: no weak match in top 3 (19 answerable records): makka me fall armyworm keet ka niyantran
- r28: words: no weak match in top 3 (81 answerable records): moong ki unnat kisme kaun si hai
- r31: words: no weak match in top 3 (137 answerable records): mirch me patti mudne aur phool jhadne ki samasya
- r31: meaning: no weak match in top 3 (137 answerable records): mirch me patti mudne aur phool jhadne ki samasya
- r32: words: no weak match in top 3 (71 answerable records): lahsun ki fasal me khad kab aur kitni dale
- r32: meaning: no weak match in top 3 (71 answerable records): lahsun ki fasal me khad kab aur kitni dale
- r33: words: no weak match in top 3 (63 answerable records): arhar ki fasal me ukatha rog se bachav
- r34: words: no weak match in top 3 (152 answerable records): baingan me tana aur fal chhedak keet ka niyantran

**english**

- q41: words: no weak match in top 3 (131 answerable records): Pod borer attack in gram what to spray
- q41: meaning: no weak match in top 3 (131 answerable records): Pod borer attack in gram what to spray
- q45: meaning: no weak match in top 3 (5 answerable records): Fruit fly control in mango or pomegranate
- q50: words: no weak match in top 3 (57 answerable records): Seed treatment for groundnut before sowing

## 6. Caveats
- Weak matches use crop + keyword rules; they can be wrong both ways. The manual CSV is the real judgement.
- Test questions were drafted by the developer, not collected from farmers; owner review pending.
- Corpus questions are Latin-script (typed by call-centre staff); Devanagari queries test cross-script matching.
- Small samples per cell (about 16-17); no confidence intervals. Treat differences under ~3 questions as noise.