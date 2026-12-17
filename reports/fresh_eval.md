# Fresh test set (17 Dec): results of the first and only run

Plan, rule and limits: header of `scripts/eval_fresh.py` (committed before this run). Automatic "right answer" rule, as in `EVALUATION.md` section 2. Nothing in the app was changed because of these numbers.

| Language | Written in | N | App as shipped (17 Dec) hit@3 | App of 16 Dec hit@3 | Word search hit@3 |
|---|---|---|---|---|---|
| mr | devanagari | 10 | 5 | 5 | 4 |
| mr | romanised | 3 | 1 | 0 | 1 |
| hi | devanagari | 10 | 5 | 4 | 6 |
| hi | romanised | 3 | 1 | 1 | 0 |
| en | english | 10 | 10 | 10 | 8 |
| **all** | | **36** | **22 (61%)** | 20 (56%) | 19 (53%) |

Farming questions below the weak cut-off (0.7089), i.e. wrongly sent to "not sure": 0 of 36.
Fresh off-topic questions below the cut-off (correctly "not sure"): 5 of 8.

## Every question (shipped app)

| id | question | shipped hit | 16 Dec hit | words hit | top-1 score | first result's question |
|---|---|---|---|---|---|---|
| f01 | वांग्याच्या पानांवर पांढरी माशी खूप आली आहे काय फवारावे | yes | no | no | 0.8129 | ASKED ABOUT ATTACK WHITE FLY ON BRINJAL? |
| f02 | कापसाची पाने लाल पडत आहेत उपाय सांगा | yes | yes | no | 0.8698 | Farmer asked about control measure on reddening of cotton ? |
| f03 | टोमॅटोवर करपा पडला आहे औषध सांगा | no | no | no | 0.8181 | FARMER ASKEDABOUT CAPSICUM FERTIZER DOSES ? |
| f04 | कांद्याला कोणते खत किती द्यावे | yes | yes | yes | 0.8487 | ASKED ABOUT FERTLIZER DOSE FOR ONION ? |
| f05 | सोयाबीनवर पिवळा मोझॅक आला आहे | no | yes | no | 0.7905 | FARMER ASKED ABOUT SOYBEAN DRYING ? |
| f06 | हरभरा पिकात मर रोग दिसत आहे | yes | no | yes | 0.8981 | Farmer asked about attack of wilt in gram ? |
| f07 | भेंडीवर मावा कीड आली आहे | no | no | no | 0.8371 | ASKED ABOUT SUCKING PEST AND CATTERPILLER ON BHENDI ? |
| f08 | पपईवर रिंग स्पॉट विषाणू आला आहे उपाय | yes | yes | yes | 0.8869 | ASKIING ABOUT THE VIRAL ATTACK ON PAPAYA ? |
| f09 | डाळिंबाच्या फळांना तडे जात आहेत | no | yes | no | 0.8573 | Asked about Pomegranate fruit damage by sunrayas ? |
| f10 | गव्हावर तांबेरा रोग आला आहे | no | no | yes | 0.8373 | FARMER ASKED ABOUT CONTROL OF WILT ATTACK IN WHEAT CROP ? |
| f11 | धान में भूरा फुदका कीट लग गया है क्या करें | no | no | yes | 0.8651 | information regarding how to control of insect pest in Paddy ? |
| f12 | टमाटर में फल सड़ रहे हैं दवा बताओ | no | no | no | 0.8273 | Information regarding fruit maturing in tomato ? |
| f13 | गेहूं में खरपतवार नाशक कौन सा डालें | yes | yes | yes | 0.8426 | FARMER ASKED THE WHEN USE FOR WEEDICIDES IN WHEAT ? |
| f14 | आलू की बुवाई के लिए अच्छी किस्म बताइए | yes | yes | yes | 0.8705 | potato plant in Variety informetion |
| f15 | मिर्च में सफेद मक्खी का इलाज | yes | yes | no | 0.923 | Farmer asked about Attack of White Fly on chilly ? |
| f16 | सोयाबीन में पीला मोज़ेक रोग आ गया है | no | no | yes | 0.8546 | The millet crop is yellowing...? |
| f17 | प्याज में बैंगनी धब्बा रोग का उपाय | yes | yes | yes | 0.8714 | farmer needs information regarding Purple Bloch attack in onion crop? |
| f18 | मूंगफली में सफेद लट का इलाज | no | no | no | 0.79 | Aam ke baur me kala lag raha hai ...? |
| f19 | पपीते के पौधे पीले होकर सूख रहे हैं | no | no | no | 0.8168 | papeete me fool gir raha hai ? |
| f20 | मक्का में तना छेदक इल्ली लगी है | yes | no | yes | 0.8778 | Weed control in Meize crop? |
| f21 | brinjal leaves have whiteflies what to spray | yes | yes | no | 0.8762 | REGARDING WILTING OF BRINJAL LEAVES ? |
| f22 | cotton leaves turning red | yes | yes | no | 0.8615 | FARMER ASKED ABOUT CONTROL RED LEAVES OF COTTON CROP ? |
| f23 | weedicide for wheat crop | yes | yes | yes | 0.8843 | Farmer asked about weedicide application in wheat ? |
| f24 | onion purple blotch spray | yes | yes | yes | 0.8561 | Thrips attack in onoin and purple blotch? |
| f25 | chilli leaf curl problem solution | yes | yes | yes | 0.8577 | control Leaf curl in chiili |
| f26 | brown plant hopper in rice | yes | yes | yes | 0.851 | Infestation of brown plant hopper |
| f27 | best fertilizer for tomato | yes | yes | yes | 0.8523 | asked about tomato fertilizer |
| f28 | papaya ring spot virus | yes | yes | yes | 0.8492 | Ring spot Virus |
| f29 | termite attack in sugarcane | yes | yes | yes | 0.8636 | termite in sugarcane crop ? |
| f30 | white grub in groundnut | yes | yes | yes | 0.8614 | asked about white grub attck on groundnut ? |
| f31 | vangyavar pandhri mashi ali ahe kay favarave | no | no | no | 0.7786 | FARMER ASKED QUERRY ABOUT VARIETIES OF BRINJAL ? |
| f32 | kandyala khat kiti dyave | yes | no | yes | 0.8164 | FARMER ASKED ABOUT ONION WEEDSIDE ? |
| f33 | gavhavar tambera rog upay | no | no | no | 0.8231 | gehun me kandua rog laga hai |
| f34 | dhan me bhura fudka keede ka ilaj | no | no | no | 0.8777 | ASKING ABOUT THE FERTILIZER FOR DHAN ? |
| f35 | aloo ki achhi kism batao | yes | yes | no | 0.8129 | Aloo ki buvai karne se pahle palewa karna chahiye ..? |
| f36 | mirch me safed makkhi ki dawa | no | no | no | 0.8462 | Mirch ka phul gir raha hai..? |

## Off-topic

| id | question | top-1 score | not sure? |
|---|---|---|---|
| o01 | मोबाईल रिचार्ज कसा करायचा | 0.7756 | no |
| o02 | पुण्याहून मुंबईला जाणारी पुढची बस कधी आहे | 0.5927 | yes |
| o03 | दहावीचा निकाल कधी लागणार | 0.6359 | yes |
| o04 | आज सोने का भाव क्या है | 0.6168 | yes |
| o05 | पनीर की सब्जी कैसे बनाएं | 0.7271 | no |
| o06 | मेरे फोन की स्क्रीन टूट गई है | 0.71 | no |
| o07 | book a movie ticket for tonight | 0.5942 | yes |
| o08 | how to renew my driving licence | 0.6358 | yes |
