// Rule-based multilingual crop-name matcher backed by data/crop_name_aliases.json (no AI model, no translation).
const _CM_NORM = s => (s || "").normalize("NFC")
  .replace(/अॅ/g, "ॲ").replace(/अॉ/g, "ऑ").replace(/आॅ/g, "ऑ").replace(/अा/g, "आ")
  .replace(/\u093c/g, "").toLowerCase();
const _CM_TOKEN = /[\w\u0900-\u0963\u0966-\u097F\u0980-\u09FF\u0A00-\u0A7F\u0A80-\u0AFF\u0B00-\u0B7F\u0B80-\u0BFF\u0C00-\u0C7F\u0C80-\u0CFF\u0D00-\u0D7F\u200c\u200d]+/g;
const _CM_EN_BEFORE_US = new Set(["tell", "give", "help", "for", "with", "ask", "show", "let", "to", "of", "in", "by", "from", "about"]);
const _CM_SKIP_TOKENS = new Set(["आम्ही", "आम्हाला", "आमचा", "आमची", "आमचे", "आमच्या"]);
const _CM_DEV_STEMS_3 = new Set(["उसा", "आलू"]);

function _cmWordMatch(aliasWord, token, prevToken, uiLang) {
  if (_CM_SKIP_TOKENS.has(token)) return false;
  if (aliasWord === "us" && (uiLang === "en" || _CM_EN_BEFORE_US.has(prevToken || ""))) return false;
  if (aliasWord === token) return true;
  if (/^[a-z]+$/.test(aliasWord) && /^[a-z]+$/.test(token)) {
    return token === aliasWord + "s" || token === aliasWord + "es";
  }
  if (/[\u0900-\u097F]/.test(aliasWord) && /[\u0900-\u097F]/.test(token)) {
    return (aliasWord.length >= 4 || _CM_DEV_STEMS_3.has(aliasWord)) && token.startsWith(aliasWord);
  }
  return false;
}

function buildAliasPatterns(doc) {
  const patterns = [];
  for (const crop of (doc && doc.crops) || []) {
    const chips = [];
    const seenChip = new Set();
    for (const a of crop.aliases || []) {
      if (a.display_chip) {
        const k = `${a.language_code}:${a.name.toLowerCase()}`;
        if (!seenChip.has(k)) { seenChip.add(k); chips.push(a); }
      }
      const words = _CM_NORM(a.name).match(_CM_TOKEN) || [];
      if (words.length) patterns.push({ crop, chips, words, raw: a.name, candidate: false });
    }
    for (const c of crop.unverified_candidates || []) {
      if (c.verification_status === "unverified_candidate" && c.language_code === "hi-Latn") {
        const words = _CM_NORM(c.name).match(_CM_TOKEN) || [];
        if (words.length) patterns.push({ crop, chips, words, raw: c.name, candidate: true });
      }
    }
  }
  patterns.sort((a, b) => (b.words.length - a.words.length) || (Number(a.candidate) - Number(b.candidate)));
  return patterns;
}

function matchCrops(text, patterns, uiLang = "en") {
  const words = _CM_NORM(text).match(_CM_TOKEN) || [];
  if (!words.length || !patterns || !patterns.length) return [];
  const used = new Array(words.length).fill(false);
  const byCrop = new Map();
  for (const pat of patterns) {
    const len = pat.words.length;
    for (let i = 0; i <= words.length - len; i++) {
      let overlap = false;
      for (let j = 0; j < len; j++) { if (used[i + j]) { overlap = true; break; } }
      if (overlap) continue;
      let ok = true;
      for (let j = 0; j < len; j++) {
        if (!_cmWordMatch(pat.words[j], words[i + j], words[i + j - 1], uiLang)) { ok = false; break; }
      }
      if (ok) {
        for (let j = 0; j < len; j++) used[i + j] = true;
        if (!byCrop.has(pat.crop.crop_id)) {
          byCrop.set(pat.crop.crop_id, {
            idx: i,
            crop: pat.crop,
            chips: pat.chips,
            matchedViaCandidate: pat.candidate,
            matchedTerm: pat.raw,
          });
        }
      }
    }
  }
  return Array.from(byCrop.values()).sort((a, b) => a.idx - b.idx);
}
