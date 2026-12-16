// UI strings in Marathi / Hindi / English. DRAFT translations by the developer: owner to review before submission.
// more / less / mon (month names) added 16 Dec for the card date column: also drafts.
const T = {
  mr: {title:"किसान सवाल", sub:"कृषी कॉल सेंटरने इतर शेतकऱ्यांना दिलेली खरी जुनी उत्तरे पहा.", label:"तुमची अडचण लिहा", go:"उत्तरे शोधा",
       ex:"उदाहरणे:", note:"ही जुनी उत्तरे आहेत. फवारणीपूर्वी कृषी विज्ञान केंद्राकडून किंवा 1800-180-1551 वर फोन करून खात्री करा.",
       back:"मागे", m:"अर्थावरून शोध", w:"फक्त शब्द", asked:"विचारलेला प्रश्न", date:"तारीख", nsTitle:"आम्हाला खात्री नाही",
       nsText:"या प्रश्नाचे जवळचे उत्तर सापडले नाही. चुकीचा सल्ला देण्यापेक्षा कृषी कॉल सेंटरला फोन करा.", call:"1800-180-1551 वर फोन करा",
       diff:n=>n?`अर्थावरून सापडलेली ${n} उत्तरे शब्द शोधात आली नाहीत.`:"", nores:"काही सापडले नाही.", loading:"शोधत आहे…",
       lang:{mr:"मराठी",hi:"हिन्दी",en:"English"}, same:(n,y)=>`${n} जुन्या कॉलमध्ये असाच सल्ला${y}`, dose:"मात्रा दिली आहे: लेबलवर तपासा", weakTitle:"हे तुमच्या अडचणीचे नेमके उत्तर असेलच असे नाही", weakText:"मिळतीजुळती जुनी उत्तरे खाली आहेत, पण खात्री कमी आहे. पीक निवडा किंवा फोन करा.", pickCrop:"पीक:", pickState:"राज्य:", all:"सर्व", ansLang:"उत्तराची भाषा", sugg:"थेट अर्थ-शोध आता बंद आहे. हे तयार प्रश्न अजूनही अर्थावरून शोधता येतात:",
       more:"पूर्ण उत्तर वाचा", less:"कमी दाखवा", mon:["जाने","फेब्रु","मार्च","एप्रि","मे","जून","जुलै","ऑग","सप्टें","ऑक्टो","नोव्हें","डिसें"],
       mic:"बोला", micStop:"थांबा", micListening:"ऐकत आहे… तुमचा प्रश्न बोला", micNoSupport:"या ब्राउझरमध्ये आवाज ओळख उपलब्ध नाही.", micErr:e=>`माइक सुरू होऊ शकला नाही (${e}).`,
       listen:"ऐका", stopListen:"थांबवा", cropMatchTitle:"पीक ओळखले", cropMatchDraft:"संदर्भ शब्दकोश (मसुदा)",
       codes:{Prepared:d=>`थेट अर्थ-शोध आता उपलब्ध नाही. हा प्रश्न आधीच तयार ठेवला होता: Param 2 ने तो ${d} रोजी संख्यांमध्ये बदलला, म्हणून हे खरे अर्थ-शोध निकाल आहेत.`, ApiEnded:()=>"थेट अर्थ-शोध संपला आहे (17 डिसेंबर 2026). तयार प्रश्न अजून चालतात; इतर प्रश्नांसाठी शब्द-शोध.", ApiUnavailable:()=>"अर्थावरून शोध आत्ता उपलब्ध नाही. शब्द-शोध चालू आहे.", RateLimited:()=>"खूप विनंत्या आल्या. थोडे थांबून पुन्हा प्रयत्न करा.", NotConfigured:()=>"अर्थावरून शोध अजून सुरू केलेला नाही.", BudgetExhausted:()=>"अर्थावरून शोधाची मर्यादा संपली आहे. तयार प्रश्न अजून चालतात; इतर प्रश्नांसाठी शब्द-शोध.", Saved:d=>`थेट शोध उपलब्ध नाही. हा ${d} रोजी जतन केलेला खरा निकाल आहे.`, Similar:(d,q)=>`थेट अर्थ-शोध आता उपलब्ध नाही. तुमच्या प्रश्नाशी सर्वात जुळणाऱ्या तयार प्रश्नाचे अर्थ-शोध निकाल दाखवत आहोत: "${q}" (Param 2 ने तो ${d} रोजी संख्यांमध्ये बदलला).`}},
  hi: {title:"किसान सवाल", sub:"किसान कॉल सेंटर ने दूसरे किसानों को दिए असली पुराने जवाब देखें.", label:"अपनी समस्या लिखें", go:"जवाब खोजें",
       ex:"उदाहरण:", note:"ये पुराने जवाब हैं. छिड़काव से पहले कृषि विज्ञान केंद्र से या 1800-180-1551 पर फोन करके पक्का करें.",
       back:"वापस", m:"मतलब से खोज", w:"सिर्फ शब्द", asked:"पूछा गया सवाल", date:"तारीख", nsTitle:"हमें पक्का नहीं पता",
       nsText:"इस सवाल का नज़दीकी जवाब नहीं मिला. गलत सलाह देने से बेहतर है कि कॉल सेंटर को फोन करें.", call:"1800-180-1551 पर फोन करें",
       diff:n=>n?`मतलब से मिले ${n} जवाब शब्द खोज में नहीं आए.`:"", nores:"कुछ नहीं मिला.", loading:"खोज रहे हैं…",
       lang:{mr:"मराठी",hi:"हिन्दी",en:"English"}, same:(n,y)=>`${n} पुराने कॉल में ऐसी ही सलाह${y}`, dose:"मात्रा दी है: लेबल पर जांचें", weakTitle:"हो सकता है यह आपकी समस्या का सही जवाब न हो", weakText:"मिलते-जुलते पुराने जवाब नीचे हैं, पर भरोसा कम है. फसल चुनें या फोन करें.", pickCrop:"फसल:", pickState:"राज्य:", all:"सभी", ansLang:"जवाब की भाषा", sugg:"सीधी मतलब-खोज अभी बंद है. ये तैयार सवाल अब भी मतलब से खोजे जा सकते हैं:",
       more:"पूरा जवाब पढ़ें", less:"कम दिखाएँ", mon:["जन","फ़र","मार्च","अप्रै","मई","जून","जुल","अग","सित","अक्टू","नव","दिस"],
       mic:"बोलकर पूछें", micStop:"रोकें", micListening:"सुन रहे हैं… अपना सवाल बोलें", micNoSupport:"इस ब्राउज़र में वॉइस इनपुट उपलब्ध नहीं है.", micErr:e=>`माइक शुरू नहीं हो सका (${e}).`,
       listen:"सुनें", stopListen:"रोकें", cropMatchTitle:"फसल पहचानी गई", cropMatchDraft:"संदर्भ शब्दावली (मसौदा)",
       codes:{Prepared:d=>`सीधी मतलब-खोज अभी उपलब्ध नहीं है. यह सवाल पहले से तैयार था: Param 2 ने इसे ${d} को संख्याओं में बदला, इसलिए ये असली मतलब-खोज नतीजे हैं.`, ApiEnded:()=>"सीधी मतलब-खोज बंद हो चुकी है (17 दिसंबर 2026). तैयार सवाल अब भी चलते हैं; बाकी सवालों के लिए शब्द-खोज.", ApiUnavailable:()=>"मतलब से खोज अभी उपलब्ध नहीं है. शब्द-खोज चल रही है.", RateLimited:()=>"बहुत ज़्यादा अनुरोध आए. थोड़ा रुककर फिर कोशिश करें.", NotConfigured:()=>"मतलब से खोज अभी शुरू नहीं की गई है.", BudgetExhausted:()=>"मतलब से खोज की सीमा खत्म हो गई है. तैयार सवाल अब भी चलते हैं; बाकी सवालों के लिए शब्द-खोज.", Saved:d=>`सीधी खोज उपलब्ध नहीं है. यह ${d} को सहेजा गया असली नतीजा है.`, Similar:(d,q)=>`सीधी मतलब-खोज अभी उपलब्ध नहीं है. आपके सवाल से सबसे मिलते तैयार सवाल के मतलब-खोज नतीजे दिखा रहे हैं: "${q}" (Param 2 ने इसे ${d} को संख्याओं में बदला).`}},
  en: {title:"Kisan Sawal", sub:"See real past answers the Kisan Call Centre gave other farmers with the same problem.", label:"Write your problem", go:"Find answers",
       ex:"Examples:", note:"These are old answers. Before spraying, confirm with your Krishi Vigyan Kendra or call 1800-180-1551.",
       back:"Back", m:"Meaning search", w:"Words only", asked:"Question asked", date:"Date", nsTitle:"We are not sure",
       nsText:"We did not find a close answer to this. A wrong tip can harm your crop, so please call the Kisan Call Centre.", call:"Call 1800-180-1551",
       diff:n=>n?`${n} answer(s) found by meaning were missed by word search.`:"", nores:"Nothing found.", loading:"Searching…",
       lang:{mr:"मराठी",hi:"हिन्दी",en:"English"}, same:(n,y)=>`Same advice in ${n} past calls${y}`, dose:"Has a dose: check the product label", weakTitle:"These may not match your problem", weakText:"Similar past answers are below, but we are less sure. Pick your crop, or call.", pickCrop:"Crop:", pickState:"State:", all:"All", ansLang:"Answer language", sugg:"Live meaning search is closed now. These prepared questions still get a meaning search:",
       more:"Read full answer", less:"Show less", mon:["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],
       mic:"Speak", micStop:"Stop", micListening:"Listening… speak your question", micNoSupport:"Voice input is not supported in this browser.", micErr:e=>`Could not start microphone (${e}).`,
       listen:"Listen", stopListen:"Stop", cropMatchTitle:"CROP RECOGNISED", cropMatchDraft:"Draft glossary",
       codes:{}},
};
const EXAMPLES = {
  en:["How to control pink bollworm in cotton","Yellow leaves in paddy, what to apply"],
  hi:["कपास में गुलाबी सुंडी का नियंत्रण कैसे करें","धान की पत्तियां पीली पड़ रही हैं"],
  mr:["कापसावरील बोंडअळी नियंत्रण कसे करावे","कांद्यावर करपा रोग उपाय"],
};
let lang = localStorage.getItem("lang") || "mr", last = null, view = "m", filt = {crop:null, state:null}, seq = 0;
const $ = id => document.getElementById(id);
const show = id => ["ask","results","notsure"].forEach(s => $(s).hidden = s !== id);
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
  mic: '<path d="M12 15a3.5 3.5 0 0 0 3.5-3.5v-5a3.5 3.5 0 0 0-7 0v5A3.5 3.5 0 0 0 12 15Z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3M8.5 21h7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
  speaker: '<path d="M4 9.5h3.5L13 5v14l-5.5-4.5H4z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
};
const SPEECH_LANG = { mr: "mr-IN", hi: "hi-IN", en: "en-IN" };
let rec = null, listening = false, activeSpeakBtn = null;

function stopSpeech() {
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  if (activeSpeakBtn) {
    activeSpeakBtn.setAttribute("aria-pressed", "false");
    withIcon(activeSpeakBtn, "speaker", T[lang].listen);
    activeSpeakBtn = null;
  }
}

function speakText(text, speakLang, btn) {
  if (!("speechSynthesis" in window) || !text) return;
  const wasSame = activeSpeakBtn === btn && window.speechSynthesis.speaking;
  stopSpeech();
  if (wasSame) return;
  const u = new SpeechSynthesisUtterance(text);
  u.lang = SPEECH_LANG[speakLang] || SPEECH_LANG[lang] || "en-IN";
  activeSpeakBtn = btn;
  btn.setAttribute("aria-pressed", "true");
  withIcon(btn, "speaker", T[lang].stopListen);
  u.onend = u.onerror = () => { if (activeSpeakBtn === btn) stopSpeech(); };
  window.speechSynthesis.speak(u);
}

function stopMic() {
  listening = false;
  if (rec) { try { rec.stop(); } catch (e) {} rec = null; }
  const b = $("mic-btn");
  if (b) { b.classList.remove("on"); b.setAttribute("aria-pressed", "false"); withIcon(b, "mic", T[lang].mic); }
}

function handleVoiceCommand(transcript) {
  const s = transcript.trim().toLowerCase();
  if (/^(back|go back|मागे|वापस)$/.test(s)) { stopSpeech(); seq++; busy(false); show("ask"); focusTo($("t-title")); return true; }
  if (/^(words|words only|फक्त शब्द|सिर्फ शब्द)$/.test(s) && last) { view = "w"; show("results"); renderCards(); return true; }
  if (/^(meaning|meaning search|अर्थावरून शोध|मतलब से खोज)$/.test(s) && last) { view = "m"; show("results"); renderCards(); return true; }
  if (/^(marathi|मराठी)$/.test(s)) { lang = "mr"; localStorage.setItem("lang", "mr"); paint(); return true; }
  if (/^(hindi|हिन्दी|हिंदी)$/.test(s)) { lang = "hi"; localStorage.setItem("lang", "hi"); paint(); return true; }
  if (/^(english|इंग्रजी|अंग्रेजी)$/.test(s)) { lang = "en"; localStorage.setItem("lang", "en"); paint(); return true; }
  return false;
}

function toggleMic() {
  const t = T[lang], st = $("mic-status"), SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { st.hidden = false; st.textContent = t.micNoSupport; return; }
  if (listening) { stopMic(); st.hidden = true; return; }
  stopSpeech();
  rec = new SR();
  rec.lang = SPEECH_LANG[lang] || "en-IN";
  rec.interimResults = true;
  rec.maxAlternatives = 1;
  listening = true;
  const b = $("mic-btn");
  b.classList.add("on"); b.setAttribute("aria-pressed", "true"); withIcon(b, "mic", t.micStop);
  st.hidden = false; st.textContent = t.micListening;
  let finalText = "", gotResult = false, hadError = false;
  rec.onresult = ev => {
    let interim = "";
    for (let i = ev.resultIndex; i < ev.results.length; i++) {
      const chunk = ev.results[i][0].transcript;
      if (ev.results[i].isFinal) finalText += (finalText ? " " : "") + chunk;
      else interim += chunk;
    }
    gotResult = true;
    $("q").value = [finalText, interim].filter(Boolean).join(" ").trim().slice(0, 300);
    renderCropMatch();
  };
  rec.onerror = ev => { hadError = true; st.hidden = false; st.textContent = t.micErr(ev.error); stopMic(); };
  rec.onend = () => {
    const q = $("q").value.trim();
    stopMic();
    if (hadError || !gotResult || !q) return;
    st.hidden = true;
    if (!handleVoiceCommand(q)) ask(true);
  };
  try { rec.start(); } catch (e) { st.hidden = false; st.textContent = t.micErr(e.message || "start"); stopMic(); }
}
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
  if (!box || typeof recognizeCrops !== "function") return;
  const matches = recognizeCrops($("q").value, lang).slice(0, 3);
  if (!matches.length) { box.hidden = true; box.replaceChildren(); return; }
  const head = document.createElement("div"); head.className = "crop-match-head";
  const title = document.createElement("span"); title.className = "crop-match-title"; title.textContent = t.cropMatchTitle;
  const note = document.createElement("span"); note.className = "crop-match-note"; note.textContent = t.cropMatchDraft;
  head.append(title, note);
  const items = matches.map(c => {
    const row = document.createElement("div"); row.className = "crop-match-item";
    const prim = document.createElement("p"); prim.className = "crop-match-primary"; prim.lang = lang; prim.textContent = c[lang];
    const ul = document.createElement("ul"); ul.className = "crop-match-langs";
    for (const [code, lbl, val] of [["en", "English", c.en], ["mr", "मराठी", c.mr], ["hi", "हिन्दी", c.hi]]) {
      const li = document.createElement("li"); li.lang = code;
      const b = document.createElement("b"); b.textContent = `${lbl}: `;
      li.append(b, val); ul.append(li);
    }
    row.append(prim, ul);
    return row;
  });
  box.replaceChildren(head, ...items);
  box.hidden = false;
}

function paint() {
  const t = T[lang];
  document.documentElement.lang = lang;
  $("t-title").textContent = t.title; $("t-sub").textContent = t.sub; $("t-label").textContent = t.label;
  withIcon($("mic-btn"), "mic", listening ? t.micStop : t.mic);
  withIcon($("speak-results"), "speaker", t.listen); withIcon($("speak-ns"), "speaker", t.listen);
  $("go").textContent = t.go; $("t-ex").textContent = t.ex; withPhone($("t-note"), t.note); withPhone($("t-warn"), t.note);
  withIcon($("back1"), "back", t.back); withIcon($("back2"), "back", t.back); $("tab-m").textContent = t.m; $("tab-w").textContent = t.w;
  $("weak-title").textContent = t.weakTitle; $("weak-text").textContent = t.weakText; withIcon($("call2"), "phone", t.call);
  $("ns-title").textContent = t.nsTitle; $("ns-text").textContent = t.nsText; withIcon($("call"), "phone", t.call);
  $("notsure").querySelector(".ns-icon").innerHTML = `<svg viewBox="0 0 24 24" width="30" height="30" focusable="false">${ICON.phone}</svg>`;
  $("langs").replaceChildren(...["mr","hi","en"].map(l => {
    const b = document.createElement("button"); b.className = "chip" + (l === lang ? " on" : ""); b.textContent = T[l].lang[l];
    b.lang = l; b.setAttribute("aria-pressed", l === lang); b.dataset.l = l;
    b.onclick = () => { lang = l; localStorage.setItem("lang", l); paint(); $("langs").querySelector(`[data-l="${l}"]`).focus(); }; return b; }));
  $("examples").replaceChildren(...EXAMPLES[lang].map(x => {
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
  b.append(bl, T[lang].lang[r.answer_lang] || r.answer_lang); b.title = `${t.ansLang}: ${T[lang].lang[r.answer_lang] || r.answer_lang}`;
  const place = document.createElement("span");
  const dist = document.createElement("span"); dist.lang = "en"; dist.textContent = r.district;
  place.append(`${labelFor("crop", r.crop, lang)} · `, dist, `, ${labelFor("state", r.state, lang)}`);
  m.append(b, place);
  const sp = document.createElement("button"); sp.type = "button"; sp.className = "speak-card"; sp.setAttribute("aria-pressed", "false");
  withIcon(sp, "speaker", t.listen);
  sp.onclick = () => speakText(r.answer_display || r.answer, r.answer_lang || lang, sp);
  body.append(a, more, q, m, sp);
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

$("q").addEventListener("input", renderCropMatch);
$("go").onclick = () => { stopSpeech(); ask(true); };
$("mic-btn").onclick = toggleMic;
$("speak-results").onclick = () => {
  const list = last ? (view === "m" ? last.meaning : last.words) : [];
  const text = list.length ? list.map((r, i) => `${i + 1}. ${r.answer_display || r.answer}`).join(". ") : T[lang].nores;
  speakText(text, (list[0] && list[0].answer_lang) || lang, $("speak-results"));
};
$("speak-ns").onclick = () => speakText(`${T[lang].nsTitle}. ${T[lang].nsText}`, lang, $("speak-ns"));
$("tab-m").onclick = () => { stopSpeech(); view = "m"; renderCards(); };
$("tab-w").onclick = () => { stopSpeech(); view = "w"; renderCards(); };
$("tab-m").onkeydown = $("tab-w").onkeydown = e => {          // arrow keys move between the two tabs
  if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
  e.preventDefault(); view = view === "m" ? "w" : "m"; if (e.key === "Home") view = "m"; if (e.key === "End") view = "w";
  renderCards(); $(view === "m" ? "tab-m" : "tab-w").focus(); };
$("back1").onclick = $("back2").onclick = () => { stopSpeech(); stopMic(); seq++; busy(false); show("ask"); focusTo($("t-title")); };
paint();
fetch("/api/status").then(r => r.json()).then(s => {
  const b = $("banner");
  if (s.standin) { b.hidden = false; b.textContent = "DEVELOPMENT STAND-IN: word hashing, NOT Param 2. Results are not real."; }
  else if (!s.vectors_loaded) { b.hidden = false; b.className = "banner amber"; b.textContent = "Meaning search not set up yet: word search only."; }
});
