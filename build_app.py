#!/usr/bin/env python3
"""
build_app.py
============
Bakes the dictionary into a single self-contained HTML rhyme app.

It compresses word->pronunciation data and the frequency list with gzip,
base64-encodes them, and embeds them in index.html.  The browser
decompresses them with DecompressionStream and rebuilds the same indices and
scoring used by the Python engine, so the app runs fully offline (file://).

    python build_app.py
"""

import base64
import datetime
import gzip
import os

from rhymer.builder import Dictionary
from rhymer.engine import Rhymer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "index.html")


def build_blobs():
    # Load the dictionary through the engine so data/custom_words.txt is baked
    # into the app exactly as the Python CLI sees it.
    rhymer = Rhymer(Dictionary.load())
    added, failed = rhymer.teach_from_file()
    if added:
        print(f"Baked in {len(added)} custom word(s): {', '.join(sorted(added))}")
    if failed:
        print(f"WARNING unreadable in data/custom_words.txt: {', '.join(failed)}")

    pron = rhymer.dict.pron
    freq = rhymer.dict.freq_rank
    lines = []
    for w, prons in pron.items():
        for ph in prons:
            lines.append(w + "\t" + " ".join(ph))
    dict_text = "\n".join(lines)
    freq_text = "\n".join(sorted(freq, key=lambda w: freq[w]))
    enc = lambda s: base64.b64encode(gzip.compress(s.encode("utf-8"), 9)).decode("ascii")
    return enc(dict_text), enc(freq_text), len(pron)


def main():
    dict_b64, freq_b64, nwords = build_blobs()
    html = (TEMPLATE
            .replace("__DICT_B64__", dict_b64)
            .replace("__FREQ_B64__", freq_b64)
            .replace("__WORDCOUNT__", f"{nwords:,}")
            .replace("__BUILD_DATE__", datetime.date.today().isoformat()))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"Wrote {OUT}  ({os.path.getsize(OUT)/1e6:.2f} MB, {nwords:,} words)")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rhyme Studio — IWannaBeASongWriter</title>
<style>
  :root{
    --bg:#1a1726; --bg1:#2a2340; --panel:#241f33; --panel2:#2c2640; --ink:#efe9ff; --muted:#a99fc7;
    --line:#3a3350; --accent:#ffb454; --accent2:#7c6cff; --good:#7ee0a8;
    --perfect:#ffb454; --slant:#7c6cff; --assonance:#56c2e6; --consonance:#e88bd0; --weak:#8a83a6;
  }
  html[data-theme="light"]{
    --bg:#f5f2fb; --bg1:#e9e2f6; --panel:#ffffff; --panel2:#f1ecf9; --ink:#241f33; --muted:#6b6286;
    --line:#d9d0ec; --accent:#d07c00; --accent2:#5a48e0; --good:#1f8f55;
    --perfect:#d07c00; --slant:#5a48e0; --assonance:#0e7fa8; --consonance:#b03d92; --weak:#8a83a6;
  }
  *{box-sizing:border-box}
  body{margin:0;background:radial-gradient(1200px 600px at 50% -10%,var(--bg1),var(--bg));
    color:var(--ink);font:16px/1.5 ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,Helvetica,Arial;
    -webkit-font-smoothing:antialiased;min-height:100vh}
  .wrap{max-width:920px;margin:0 auto;padding:28px 20px 80px}
  header{position:relative}
  header h1{margin:0 0 2px;font-size:26px;letter-spacing:.2px}
  #theme{position:absolute;top:0;right:0;background:var(--panel);border:1px solid var(--line);
    color:var(--muted);border-radius:999px;width:38px;height:38px;cursor:pointer;font-size:17px;line-height:1}
  #theme:hover{border-color:var(--accent2);color:var(--ink)}
  header h1 .pen{color:var(--accent)}
  header p{margin:0;color:var(--muted);font-size:14px}
  .searchbar{display:flex;gap:10px;margin:22px 0 6px;position:sticky;top:0;
    background:linear-gradient(var(--bg),var(--bg) 70%,transparent);padding-top:8px;z-index:5}
  #word{flex:1;background:var(--panel);border:1px solid var(--line);color:var(--ink);
    font-size:18px;padding:14px 16px;border-radius:12px;outline:none}
  #word:focus{border-color:var(--accent2);box-shadow:0 0 0 3px rgba(124,108,255,.25)}
  #go{background:var(--accent);color:#2a1c00;border:0;font-weight:700;font-size:16px;
    padding:0 22px;border-radius:12px;cursor:pointer}
  #go:disabled{opacity:.5;cursor:wait}
  .status{color:var(--muted);font-size:13px;min-height:18px;margin:2px 2px 14px}
  .meta{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin:6px 0 16px;
    padding:12px 14px;background:var(--panel);border:1px solid var(--line);border-radius:12px}
  .meta .w{font-size:20px;font-weight:700}
  .meta .pron{color:var(--accent);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13px}
  .meta .syl{color:var(--muted);font-size:13px}
  .filters{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 18px}
  .chip{background:var(--panel);border:1px solid var(--line);color:var(--muted);
    padding:6px 12px;border-radius:999px;cursor:pointer;font-size:13px}
  .chip.on{background:var(--accent2);border-color:var(--accent2);color:#fff}
  .cat{margin:0 0 20px;border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--panel)}
  .cat h2{margin:0;font-size:15px;padding:12px 16px;display:flex;align-items:center;gap:10px;
    background:var(--panel2);cursor:pointer;user-select:none}
  .cat h2 .dot{width:10px;height:10px;border-radius:3px}
  .cat h2 .count{margin-left:auto;color:var(--muted);font-weight:500;font-size:13px}
  .cat .desc{color:var(--muted);font-weight:400;font-size:12px}
  .grid{display:flex;flex-wrap:wrap;gap:8px;padding:14px 16px}
  .r{display:inline-flex;align-items:baseline;gap:7px;background:var(--panel2);
    border:1px solid var(--line);border-radius:10px;padding:7px 11px;cursor:pointer;transition:.12s}
  .r:hover{border-color:var(--accent);transform:translateY(-1px)}
  .r b{font-weight:600}
  .r .s{color:var(--muted);font-size:11px;font-family:ui-monospace,monospace}
  .more{margin:0 16px 14px;color:var(--accent2);cursor:pointer;font-size:13px;display:inline-block}
  .empty{color:var(--muted);padding:0 16px 14px;font-size:14px}
  footer{color:var(--muted);font-size:12px;text-align:center;margin-top:30px;line-height:1.7}
  a{color:var(--accent2)}
  .hint{color:var(--muted);font-size:14px;margin-top:24px;text-align:center}
  .hint b{color:var(--ink)}
  .didyou{margin:2px 0 0;font-size:14px;color:var(--muted)}
  .didyou b{color:var(--accent2);cursor:pointer;font-weight:600}
  .didyou b:hover{text-decoration:underline}
  .teach{margin:6px 0 16px;padding:12px 14px;background:var(--panel);
    border:1px solid var(--line);border-radius:12px}
  .teach .row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
  .teach input{flex:1;min-width:200px;background:var(--panel2);border:1px solid var(--line);
    color:var(--ink);font-size:15px;padding:9px 12px;border-radius:10px;outline:none}
  .teach input:focus{border-color:var(--accent2)}
  .teach button{background:var(--accent2);color:#fff;border:0;font-weight:600;font-size:14px;
    padding:9px 16px;border-radius:10px;cursor:pointer}
  .teach button:disabled{opacity:.45;cursor:not-allowed}
  .teach .tip{color:var(--muted);font-size:12.5px;margin-top:8px;line-height:1.6}
  .teach .tip code{background:var(--panel2);border:1px solid var(--line);
    border-radius:5px;padding:1px 5px;font-size:12px}
  .teach .prev{margin-top:8px;font-size:13px;font-family:ui-monospace,Menlo,Consolas,monospace}
  .teach .prev.ok{color:var(--good)}
  .teach .prev.bad{color:var(--muted)}
  .mine{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:0 0 14px;font-size:13px}
  .mine .lab{color:var(--muted)}
  .mine .chip{cursor:default}
  .mine .x{color:var(--muted);cursor:pointer;font-weight:700;margin-left:2px}
  .mine .x:hover{color:var(--accent)}
  .r .mark{color:var(--good);font-size:10px}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Rhyme <span class="pen">Studio</span></h1>
    <p>Type a word. Get perfect rhymes, slant rhymes, assonance and more — ranked by how close they sound.</p>
    <button id="theme" title="Switch light / dark">☀</button>
  </header>

  <div class="searchbar">
    <input id="word" placeholder="Loading dictionary…" autocomplete="off" spellcheck="false" disabled>
    <button id="go" disabled>Rhyme</button>
  </div>
  <div class="status" id="status">Warming up…</div>

  <div id="meta"></div>
  <div id="teach" class="teach" style="display:none">
    <div class="row">
      <span>Teach it <b id="teachword"></b> —</span>
      <input id="teachrecipe" autocomplete="off" spellcheck="false"
             placeholder="spell it with words it knows, e.g. vibe -ing">
      <button id="teachgo">Add word</button>
    </div>
    <div class="prev bad" id="teachprev">&nbsp;</div>
    <div class="tip">
      Say it out loud and spell it with words the dictionary already has:
      <code>tiktok = tick tock</code>. Put a <code>-</code> in front of a piece
      that isn’t a beat, so the stress stays put: <code>vibing = vibe -ing</code>.
      Stuck? Give phonemes directly: <code>yeet = /Y IY1 T/</code>.
      Your words are saved in this browser.
    </div>
  </div>
  <div class="mine" id="mine" style="display:none"></div>
  <div class="filters" id="filters" style="display:none">
    <span class="chip on" data-syl="any">Any length</span>
    <span class="chip" data-syl="1">1 syllable</span>
    <span class="chip" data-syl="2">2</span>
    <span class="chip" data-syl="3">3</span>
    <span class="chip" data-syl="4">4+</span>
    <span class="chip" id="strict" title="Hide words that sound identical to yours (ate / eight)">Hide homophones</span>
  </div>

  <div id="results"></div>

  <div class="hint" id="hint">
    Try <b>songwriter</b>, <b>love</b>, <b>orange</b>, <b>fire</b>, <b>music</b> — or a phrase like <b>buy a car</b>.
  </div>

  <footer>
    Built from the CMU Pronouncing Dictionary · __WORDCOUNT__ words · offline · __BUILD_DATE__<br>
    Click any rhyme to jump to its rhymes. Missing a word? It’ll offer to learn it.
  </footer>
</div>

<script>
const DICT_B64="__DICT_B64__";
const FREQ_B64="__FREQ_B64__";

// ---- ARPABET phonetics (mirrors rhymer/phonetics.py) ----------------------
const VOWELS=new Set(["AA","AE","AH","AO","AW","AY","EH","ER","EY","IH","IY","OW","OY","UH","UW"]);
const VOWEL_SPACE={IY:[0,0,0],IH:[0,.3,0],EY:[0,.7,0],EH:[0,1,0],AE:[0,2,0],AA:[2,2,0],
  AO:[2,1.5,1],AH:[1,1,0],ER:[1,1,0],UH:[2,.3,1],UW:[2,0,1],OW:[2,.8,1],AW:[1,1.5,.5],AY:[1,1.5,0],OY:[1.5,1,.5]};
const CONS={P:["bilabial","stop",0],B:["bilabial","stop",1],T:["alveolar","stop",0],D:["alveolar","stop",1],
  K:["velar","stop",0],G:["velar","stop",1],CH:["postalv","affricate",0],JH:["postalv","affricate",1],
  F:["labiodental","fricative",0],V:["labiodental","fricative",1],TH:["dental","fricative",0],DH:["dental","fricative",1],
  S:["alveolar","fricative",0],Z:["alveolar","fricative",1],SH:["postalv","fricative",0],ZH:["postalv","fricative",1],
  HH:["glottal","fricative",0],M:["bilabial","nasal",1],N:["alveolar","nasal",1],NG:["velar","nasal",1],
  L:["alveolar","liquid",1],R:["postalv","liquid",1],W:["bilabial","glide",1],Y:["palatal","glide",1]};

function stripStress(p){const c=p.charCodeAt(p.length-1);return (c>=48&&c<=57)?p.slice(0,-1):p;}
function isVowel(p){return VOWELS.has(stripStress(p));}
function stressOf(p){const c=p.charCodeAt(p.length-1);return (c>=48&&c<=57)?c-48:null;}

// ---- typed text -> dictionary words (mirrors rhymer/text.py) --------------
// People paste lyrics: commas still attached, curly quotes from a word
// processor, accents, hyphens.  CMU head-words only ever contain letters,
// ' - and . — so clean down to that, then let the dictionary decide the split.
const KEEP=new Set("abcdefghijklmnopqrstuvwxyz'.-/".split(""));
const LOOKALIKE={"‘":"'","’":"'","‛":"'","ʼ":"'","´":"'",
  "“":'"',"”":'"',"‐":"-","‑":"-","‒":"-","–":"-",
  "—":"-","―":"-","−":"-"," ":" ","…":" "};
function basicClean(s){
  if(!s)return "";
  let t="";for(const ch of s)t+=(LOOKALIKE[ch]!==undefined?LOOKALIKE[ch]:ch);
  t=t.normalize("NFKD").replace(/\p{M}/gu,"").toLowerCase();
  let out="";for(const ch of t)out+=(KEEP.has(ch)||/\s/.test(ch))?ch:" ";
  return out;
}
function stripEdges(t){return t.replace(/^['.\-\/]+/,"").replace(/['.\-\/]+$/,"");}
function splitParts(t){return t.split(/[-\/]/).map(stripEdges).filter(Boolean);}
function hasCompound(t){return t.indexOf("-")>=0||t.indexOf("/")>=0;}
function esc(s){return String(s).replace(/[&<>"']/g,c=>
  ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}


function decompose(phones){
  let syll=0,vidx=[];
  for(let i=0;i<phones.length;i++){if(isVowel(phones[i])){syll++;vidx.push(i);}}
  if(vidx.length===0) return {phones,syll,pk:"",sv:"",sc:"",fc:"",fr:""};
  let lsi=null;
  for(const i of vidx){const s=stressOf(phones[i]); if(s===1||s===2) lsi=i;}
  if(lsi===null) lsi=vidx[vidx.length-1];
  const tail=phones.slice(lsi).map(stripStress);
  const sv=stripStress(phones[lsi]);
  let j=lsi+1, sc=[];
  while(j<phones.length && !isVowel(phones[j])){sc.push(stripStress(phones[j]));j++;}
  const lvi=vidx[vidx.length-1];
  const fc=phones.slice(lvi+1).map(stripStress).join(" ");
  const fr=phones.slice(lvi).map(stripStress).join(" ");
  return {phones,syll,pk:tail.join(" "),sv,sc:sc.join(" "),fc,fr};
}
function vowelDistance(a,b){a=stripStress(a);b=stripStress(b);if(a===b)return 0;
  const pa=VOWEL_SPACE[a],pb=VOWEL_SPACE[b];if(!pa||!pb)return 9;
  let s=0;for(let i=0;i<3;i++){const d=pa[i]-pb[i];s+=d*d;}return Math.sqrt(s);}
function consSim(a,b){a=stripStress(a);b=stripStress(b);if(a===b)return 1;
  const fa=CONS[a],fb=CONS[b];if(!fa||!fb)return 0;
  let s=0;if(fa[1]===fb[1])s+=.5;if(fa[0]===fb[0])s+=.3;if(fa[2]===fb[2])s+=.2;return s;}
function clusterSim(c1,c2){
  if(c1.length===0&&c2.length===0)return 1;
  if(c1.length===0||c2.length===0)return 0;
  if(c1.length===c2.length&&c1.every((x,i)=>x===c2[i]))return 1;
  const n=Math.min(c1.length,c2.length);let s=0;
  for(let i=0;i<n;i++)s+=consSim(c1[c1.length-1-i],c2[c2.length-1-i]);
  return s/Math.max(c1.length,c2.length);}
function matchedSyllables(a,b){let v=0;const n=Math.min(a.length,b.length);
  for(let i=0;i<n;i++){const pa=a[a.length-1-i],pb=b[b.length-1-i];
    if(stripStress(pa)!==stripStress(pb))break; if(isVowel(pa))v++;}return v;}

function scorePair(t,c){
  if(!t.pk||!c.pk)return null;
  if(t.pk===c.pk){return ["perfect",100+matchedSyllables(t.phones,c.phones)];}
  const vd=vowelDistance(t.sv,c.sv), vowelSame=t.sv===c.sv, scodaSame=t.sc===c.sc;
  const scodaSim=clusterSim(t.sc?t.sc.split(" "):[], c.sc?c.sc.split(" "):[]);
  if(vowelSame){
    if(scodaSame)return ["slant",80];
    if(scodaSim>=.5)return ["slant",68+10*scodaSim];
    return ["assonance",56];
  }
  if(scodaSame&&t.sc){
    if(vd<=2.0)return ["slant",58+(2.0-vd)*5];
    return ["consonance",50];
  }
  if(vd<=.8&&scodaSim>=.5)return ["slant",52];
  if(t.fr&&t.fr===c.fr)return ["weak",42];
  if(t.fc&&t.fc===c.fc)return ["consonance",46];
  return null;
}

function whyText(cat,t,c){
  if(cat==="perfect")return "sounds the same from the stressed vowel: "+c.pk;
  if(cat==="slant")return "near tail: "+t.pk+" ↔ "+c.pk;
  if(cat==="assonance")return "shares the stressed vowel "+c.sv;
  if(cat==="consonance")return (t.sc&&t.sc===c.sc)
    ?"shares the consonants after the vowel: "+c.sc
    :"shares the final consonants: "+(c.fc||t.fc);
  return "shares the loose ending: "+c.fr;
}

// ---- 'did you mean' distance (mirrors rhymer/text.py) --------------------
// Mis-spellings and song-writer spellings mangle vowels far more often than
// consonants (luv/love, gitar/guitar), so a vowel-for-vowel swap costs half.
const VOWEL_LETTERS=new Set(["a","e","i","o","u","y"]);
function subCost(x,y){
  if(x===y)return 0;
  if(VOWEL_LETTERS.has(x)&&VOWEL_LETTERS.has(y))return .5;
  return 1;
}
function editDistance(a,b,maxd){
  const la=a.length,lb=b.length;
  if(Math.abs(la-lb)>maxd)return maxd+1;
  if(a===b)return 0;
  let prev=new Array(lb+1);for(let j=0;j<=lb;j++)prev[j]=j;
  for(let i=1;i<=la;i++){
    const cur=new Array(lb+1);cur[0]=i;let rowBest=i;
    for(let j=1;j<=lb;j++){
      const v=Math.min(prev[j]+1,cur[j-1]+1,prev[j-1]+subCost(a[i-1],b[j-1]));
      cur[j]=v;if(v<rowBest)rowBest=v;
    }
    if(rowBest>maxd)return maxd+1;
    prev=cur;
  }
  return prev[lb];
}
const RARE_PENALTY=1.25, SAME_START_BONUS=0.1;

// ---- data stores ----------------------------------------------------------
const WORDS=new Map();           // word -> [decomp,...]
const IDX={perfect:new Map(),vowel:new Map(),coda:new Map(),rime:new Map()};
const RANK=new Map();            // word -> commonness rank
const CATS=["perfect","slant","assonance","consonance","weak"];
const CAT_LABEL={perfect:"Perfect rhymes",slant:"Slant / near rhymes",
  assonance:"Assonance (same vowel)",consonance:"Consonance (same ending)",weak:"Loose / family endings"};
const CAT_DESC={perfect:"sound identical from the stressed beat",
  slant:"almost there — a near vowel or near ending",
  assonance:"share the stressed vowel sound",
  consonance:"share the closing consonants",
  weak:"a looser, distant echo"};

let DICT_TEXT=null;               // kept so we can rebuild after editing words
let SPELL=null;                   // lazy first/last-letter buckets for suggest()
const CUSTOM={};                  // word -> recipe, yours, saved in this browser
const MYWORDS=new Set();          // the same words, for marking results
const CUSTOM_KEY="rhyme-custom";

function pushIdx(m,k,w){if(!k)return;let a=m.get(k);if(!a){a=[];m.set(k,a);}a.push(w);}

function indexDecomp(w,d){
  let arr=WORDS.get(w);if(!arr){arr=[];WORDS.set(w,arr);}
  for(const e of arr)if(e.phones.join(" ")===d.phones.join(" "))return false;
  arr.push(d);
  pushIdx(IDX.perfect,d.pk,w);pushIdx(IDX.vowel,d.sv,w);
  pushIdx(IDX.coda,d.fc,w);pushIdx(IDX.rime,d.fr,w);
  SPELL=null;
  return true;
}
function buildIndices(){
  WORDS.clear();IDX.perfect.clear();IDX.vowel.clear();IDX.coda.clear();IDX.rime.clear();
  SPELL=null;
  const lines=DICT_TEXT.split("\n");
  for(let n=0;n<lines.length;n++){
    const line=lines[n];const tab=line.indexOf("\t");if(tab<0)continue;
    indexDecomp(line.slice(0,tab),decompose(line.slice(tab+1).split(" ")));
  }
}

// ---- your own words (mirrors Rhymer.teach / data/custom_words.txt) --------
function loadCustom(){
  let raw=null;try{raw=localStorage.getItem(CUSTOM_KEY);}catch(e){}
  if(!raw)return;
  try{const o=JSON.parse(raw);for(const k of Object.keys(o))CUSTOM[k]=String(o[k]);}catch(e){}
}
function saveCustom(){try{localStorage.setItem(CUSTOM_KEY,JSON.stringify(CUSTOM));}catch(e){}}

function phonesForRecipe(recipe){
  recipe=(recipe||"").trim();
  if(recipe.length>1&&recipe[0]==="/"&&recipe[recipe.length-1]==="/"){
    const ph=recipe.slice(1,-1).toUpperCase().split(/\s+/).filter(Boolean);
    return ph.length?ph:null;                       // raw ARPABET escape hatch
  }
  const out=[];
  for(const piece of recipe.split(/\s+/)){
    if(!piece)continue;
    const quiet=piece[0]==="-";                     // "-ing" = not a beat
    const resolved=resolveToken(piece.replace(/^-+/,"").toLowerCase());
    if(!resolved.length)return null;
    for(const tok of resolved){
      const ds=WORDS.get(tok);if(!ds)return null;
      for(let ph of ds[0].phones)out.push(quiet&&isVowel(ph)?stripStress(ph)+"0":ph);
    }
  }
  return out.length?out:null;
}
function applyCustom(){
  MYWORDS.clear();
  for(const w of Object.keys(CUSTOM)){
    const ph=phonesForRecipe(CUSTOM[w]);
    if(!ph){delete CUSTOM[w];continue;}
    indexDecomp(w,decompose(ph));MYWORDS.add(w);
  }
}
function teachWord(word,recipe){
  const toks=tokenize(word);if(toks.length!==1)return false;
  const w=toks[0];
  if(!phonesForRecipe(recipe))return false;
  const replacing=Object.prototype.hasOwnProperty.call(CUSTOM,w);
  CUSTOM[w]=recipe;saveCustom();
  // A brand-new word slots straight in; changing one means the old
  // pronunciation is still wired into the indices, so rebuild from scratch.
  if(replacing){buildIndices();applyCustom();}
  else{indexDecomp(w,decompose(phonesForRecipe(recipe)));MYWORDS.add(w);}
  return true;
}
function forgetWord(w){
  if(!Object.prototype.hasOwnProperty.call(CUSTOM,w))return;
  delete CUSTOM[w];saveCustom();buildIndices();applyCustom();
}

// ---- token resolution + 'did you mean' (mirrors engine.py) ---------------
function resolveToken(tok){
  if(WORDS.has(tok))return [tok];                   // u.s., rock'n'roll, eau-claire
  const bare=stripEdges(tok);
  if(bare&&WORDS.has(bare))return [bare];           // fire, -> fire
  const base=bare||tok;
  if(hasCompound(base)){
    const parts=splitParts(base);
    if(parts.length){
      const glued=parts.join("");
      if(WORDS.has(glued))return [glued];           // heart-break -> heartbreak
      return parts;                                 // else read it as a phrase
    }
  }
  return base?[base]:[];
}
function tokenize(text){
  const out=[];
  for(const raw of basicClean(text).split(/\s+/))if(raw)out.push(...resolveToken(raw));
  return out;
}
function spellingBuckets(){
  if(!SPELL){
    const bf=new Map(),bl=new Map();
    for(const w of WORDS.keys()){
      if(!w)continue;
      let a=bf.get(w[0]);if(!a){a=[];bf.set(w[0],a);}a.push(w);
      const lc=w[w.length-1];let b=bl.get(lc);if(!b){b=[];bl.set(lc,b);}b.push(w);
    }
    SPELL={bf,bl};
  }
  return SPELL;
}
function suggest(word,limit){
  word=stripEdges(String(word||"").toLowerCase());
  if(!word)return [];
  limit=limit||6;
  const maxd=word.length<=7?2:3;
  const first=word[0];
  const last=word.length<=6?word[word.length-1]:null;  // wide net only for short words
  const minLen=word.length>=3?3:1;
  const {bf,bl}=spellingBuckets();
  const pool=(bf.get(first)||[]).concat(
    last===null?[]:(bl.get(last)||[]).filter(w=>w[0]!==first));
  const hits=[];
  for(const w of pool){
    if(w===word||w.length<minLen)continue;
    if(Math.abs(w.length-word.length)>maxd)continue;
    const d=editDistance(word,w,maxd);
    if(d>maxd)continue;
    const rank=RANK.has(w)?RANK.get(w):1e9;
    let score=d+(rank>=1e9?RARE_PENALTY:0);
    if(w[0]!==first)score+=SAME_START_BONUS;
    hits.push([score,rank,Math.abs(w.length-word.length),w]);
  }
  hits.sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2]-b[2]||(a[3]<b[3]?-1:1));
  return hits.slice(0,limit).map(h=>h[3]);
}
function topRhymes(d,n){
  const pool=IDX.perfect.get(d.pk)||[];
  const uniq=[...new Set(pool)];
  uniq.sort((a,b)=>(RANK.has(a)?RANK.get(a):1e9)-(RANK.has(b)?RANK.get(b):1e9));
  return uniq.slice(0,n);
}

async function gunzipB64(b64){
  const bin=atob(b64);const bytes=new Uint8Array(bin.length);
  for(let i=0;i<bin.length;i++)bytes[i]=bin.charCodeAt(i);
  const ds=new DecompressionStream("gzip");
  const stream=new Blob([bytes]).stream().pipeThrough(ds);
  return new TextDecoder().decode(await new Response(stream).arrayBuffer());
}

async function boot(){
  const status=document.getElementById("status");
  try{
    status.textContent="Decompressing dictionary…";
    const [dictText,freqText]=await Promise.all([gunzipB64(DICT_B64),gunzipB64(FREQ_B64)]);
    status.textContent="Building rhyme index…";
    await new Promise(r=>setTimeout(r,16));
    const fw=freqText.split("\n");
    for(let i=0;i<fw.length;i++)RANK.set(fw[i],i);
    DICT_TEXT=dictText;
    buildIndices();
    loadCustom();applyCustom();renderMine();
    const inp=document.getElementById("word");
    inp.disabled=false;document.getElementById("go").disabled=false;
    inp.placeholder="e.g. songwriter — or a phrase: buy a car";inp.focus();
    status.textContent="Ready — "+WORDS.size.toLocaleString()+" words loaded.";
    const q=new URLSearchParams(location.search);
    const s=q.get("syl");
    if(s&&["1","2","3","4"].indexOf(s)>=0){SYL=s;
      document.querySelectorAll(".chip[data-syl]").forEach(x=>x.classList.toggle("on",x.dataset.syl===s));}
    if(q.get("strict")==="1"){STRICT=true;document.getElementById("strict").classList.add("on");}
    const w=q.get("word");if(w)go(w);
  }catch(e){
    status.textContent="Could not load the dictionary in this browser ("+e.message+"). Try a recent Chrome, Edge, Firefox or Safari.";
  }
}

function addAll(set,arr){if(arr)for(const w of arr)set.add(w);}

function targetDecomps(toks){
  // single word: stored decomps; phrase: concatenated pronunciations (capped
  // cartesian product, mirrors MAX_PHRASE_COMBOS=8 in engine.py).
  if(toks.length===1)return WORDS.get(toks[0])||null;
  let combos=[[]];
  for(const t of toks){
    const ds=WORDS.get(t);if(!ds)return null;
    const nxt=[];
    for(const base of combos){for(const d of ds){nxt.push(base.concat(d.phones));if(nxt.length>=8)break;}if(nxt.length>=8)break;}
    combos=nxt;
  }
  return combos.map(decompose);
}
function search(word){
  const toks=tokenize(word);if(!toks.length)return null;
  const trs=targetDecomps(toks);if(!trs)return null;
  const cand=new Set();
  for(const tr of trs){addAll(cand,IDX.perfect.get(tr.pk));addAll(cand,IDX.vowel.get(tr.sv));
    addAll(cand,IDX.coda.get(tr.fc));addAll(cand,IDX.rime.get(tr.fr));}
  for(const t of toks)cand.delete(t);  // never offer the query's own words back
  const tkeys=new Set();for(const tr of trs)tkeys.add(tr.phones.map(stripStress).join(" "));
  const best=new Map();
  for(const cw of cand){
    const cds=WORDS.get(cw);let top=null,homo=false;
    for(const c of cds)if(tkeys.has(c.phones.map(stripStress).join(" ")))homo=true;
    for(const t of trs)for(const c of cds){const r=scorePair(t,c);
      if(!r)continue;if(!top||r[1]>top.score)top={cat:r[0],score:r[1],syll:c.syll,t:t,c:c};}
    if(top){top.homo=homo;best.set(cw,top);}
  }
  const targetSyll=Math.min(...trs.map(r=>r.syll));
  const groups={};for(const k of CATS)groups[k]=[];
  for(const [w,t] of best)groups[t.cat].push({word:w,score:t.score,syll:t.syll,homo:t.homo,
    mine:MYWORDS.has(w),why:whyText(t.cat,t.t,t.c),rank:RANK.has(w)?RANK.get(w):1e9});
  for(const k of CATS)groups[k].sort((a,b)=>b.score-a.score||a.rank-b.rank||
    Math.abs(a.syll-targetSyll)-Math.abs(b.syll-targetSyll)||(a.word<b.word?-1:1));
  return {groups,targetSyll,prons:trs,tokens:toks};
}

// ---- UI -------------------------------------------------------------------
let CURRENT=null, SYL="any", STRICT=false, LASTWORD="";
const expanded={};

function updateURL(){
  if(!history.replaceState)return;
  const p=new URLSearchParams();
  if(LASTWORD)p.set("word",LASTWORD);
  if(SYL!=="any")p.set("syl",SYL);
  if(STRICT)p.set("strict","1");
  const q=p.toString();
  history.replaceState(null,"",q?"?"+q:location.pathname);
}
function dots(n){return "•".repeat(Math.min(n,6));}

function render(){
  const box=document.getElementById("results");
  if(!CURRENT){box.innerHTML="";return;}
  box.innerHTML="";
  for(const cat of CATS){
    let items=CURRENT.groups[cat];
    if(STRICT)items=items.filter(it=>!it.homo);
    if(SYL!=="any")items=items.filter(it=> SYL==="4" ? it.syll>=4 : it.syll===+SYL);
    const sec=document.createElement("div");sec.className="cat";
    const lim=expanded[cat]?items.length:30;
    sec.innerHTML=
      '<h2 data-c="'+cat+'"><span class="dot" style="background:var(--'+cat+')"></span>'+
      CAT_LABEL[cat]+' <span class="desc">'+CAT_DESC[cat]+'</span>'+
      '<span class="count">'+items.length+'</span></h2>';
    if(items.length===0){
      const e=document.createElement("div");e.className="empty";e.textContent="— none —";sec.appendChild(e);
    }else{
      const g=document.createElement("div");g.className="grid";
      for(const it of items.slice(0,lim)){
        const r=document.createElement("span");r.className="r";
        r.innerHTML='<b>'+esc(it.word)+'</b>'+
          (it.mine?'<span class="mark" title="a word you taught it">★</span>':'')+
          '<span class="s">'+dots(it.syll)+'</span>';
        r.title=it.syll+" syllable"+(it.syll>1?"s":"")+" · "+it.why+
          (it.homo?" · homophone of your word":"")+(it.mine?" · your word":"");
        r.onclick=()=>{go(it.word);};
        g.appendChild(r);
      }
      sec.appendChild(g);
      if(items.length>lim){
        const m=document.createElement("span");m.className="more";
        m.textContent="show all "+items.length+" →";
        m.onclick=()=>{expanded[cat]=true;render();};
        sec.appendChild(m);
      }
    }
    box.appendChild(sec);
  }
}

function go(word){
  const inp=document.getElementById("word");
  word=(word||inp.value).trim();
  if(!word)return;
  document.getElementById("hint").style.display="none";
  const res=search(word);
  const meta=document.getElementById("meta");
  if(!res){
    CURRENT=null;render();
    inp.value=word;LASTWORD=word;updateURL();
    const toks=tokenize(word);
    const miss=toks.filter(t=>!WORDS.has(t));
    const target=miss.length?miss[0]:basicClean(word).trim();
    const msg=(toks.length>1&&miss.length)
      ?'the dictionary doesn’t know: <b>'+miss.map(esc).join("</b>, <b>")+'</b>.'
      :'not in the dictionary yet.';
    const near=suggest(target,6);
    const didyou=near.length
      ?'<div class="didyou">Did you mean '+near.map(w=>'<b>'+esc(w)+'</b>').join(", ")+'?</div>'
      :'';
    meta.innerHTML='<div class="w">'+esc(word)+'</div><div class="syl">'+msg+'</div>'+didyou;
    document.getElementById("filters").style.display="none";
    showTeach(target);
    return;
  }
  hideTeach();
  for(const k of CATS)expanded[k]=false;
  CURRENT=res;
  // Show what it actually searched for — "Café," becomes cafe.
  const shown=res.tokens.join(" ");
  inp.value=shown;LASTWORD=shown;updateURL();
  const prons=res.prons.map(p=>p.phones.join(" ")).join("  |  ");
  meta.innerHTML='<div class="w">'+esc(shown)+
    (res.tokens.some(t=>MYWORDS.has(t))?' <span class="mark">★</span>':'')+'</div>'+
    '<div class="pron">'+esc(prons)+'</div>'+
    '<div class="syl">'+res.targetSyll+' syllable'+(res.targetSyll>1?"s":"")+'</div>';
  document.getElementById("filters").style.display="flex";
  render();
  window.scrollTo({top:0,behavior:"smooth"});
}

// ---- teach-it-a-word panel ------------------------------------------------
function showTeach(w){
  const box=document.getElementById("teach");
  box.dataset.word=w;
  document.getElementById("teachword").textContent=w;
  document.getElementById("teachrecipe").value="";
  updateTeachPreview();
  box.style.display="block";
}
function hideTeach(){document.getElementById("teach").style.display="none";}

function updateTeachPreview(){
  const el=document.getElementById("teachprev");
  const btn=document.getElementById("teachgo");
  const recipe=document.getElementById("teachrecipe").value.trim();
  if(!recipe){el.className="prev bad";el.innerHTML="&nbsp;";btn.disabled=true;return;}
  const ph=phonesForRecipe(recipe);
  if(!ph){el.className="prev bad";
    el.textContent="hmm — I don’t know one of those words";
    btn.disabled=true;return;}
  const d=decompose(ph);
  const near=topRhymes(d,3);
  el.className="prev ok";
  el.textContent=ph.join(" ")+"  ·  "+d.syll+" syllable"+(d.syll>1?"s":"")+
    (near.length?"  ·  rhymes with "+near.join(", "):"");
  btn.disabled=false;
}
function doTeach(){
  const w=document.getElementById("teach").dataset.word||"";
  const recipe=document.getElementById("teachrecipe").value.trim();
  if(!w||!recipe)return;
  if(!teachWord(w,recipe)){updateTeachPreview();return;}
  hideTeach();renderMine();go(w);
}
function renderMine(){
  const box=document.getElementById("mine");
  const ws=Object.keys(CUSTOM).sort();
  if(!ws.length){box.style.display="none";box.innerHTML="";return;}
  box.innerHTML='<span class="lab">Words you taught it:</span>';
  for(const w of ws){
    const c=document.createElement("span");c.className="chip";
    const t=document.createElement("span");t.textContent=w;t.style.cursor="pointer";
    t.title=CUSTOM[w];t.onclick=()=>go(w);
    const x=document.createElement("span");x.className="x";x.textContent="×";
    x.title="forget "+w;
    x.onclick=()=>{forgetWord(w);renderMine();if(LASTWORD)go(LASTWORD);};
    c.appendChild(t);c.appendChild(x);box.appendChild(c);
  }
  box.style.display="flex";
}

document.getElementById("go").onclick=()=>go();
document.getElementById("word").addEventListener("keydown",e=>{if(e.key==="Enter")go();});
document.getElementById("filters").addEventListener("click",e=>{
  const c=e.target.closest(".chip");if(!c)return;
  if(c.id==="strict"){STRICT=!STRICT;c.classList.toggle("on",STRICT);render();updateURL();return;}
  document.querySelectorAll(".chip[data-syl]").forEach(x=>x.classList.remove("on"));
  c.classList.add("on");SYL=c.dataset.syl;render();updateURL();
});
document.getElementById("hint").addEventListener("click",e=>{
  const b=e.target.closest("b");if(b)go(b.textContent);});
document.getElementById("meta").addEventListener("click",e=>{
  const b=e.target.closest(".didyou b");if(b)go(b.textContent);});
document.getElementById("teachrecipe").addEventListener("input",updateTeachPreview);
document.getElementById("teachrecipe").addEventListener("keydown",e=>{
  if(e.key==="Enter")doTeach();});
document.getElementById("teachgo").onclick=doTeach;

// ---- theme ----------------------------------------------------------------
const THEME_KEY="rhyme-theme";
function setTheme(t){
  document.documentElement.dataset.theme=t;
  try{localStorage.setItem(THEME_KEY,t);}catch(e){}
  document.getElementById("theme").textContent=(t==="light")?"☾":"☀";
}
let savedTheme=null;try{savedTheme=localStorage.getItem(THEME_KEY);}catch(e){}
setTheme(savedTheme||(window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark"));
document.getElementById("theme").onclick=
  ()=>setTheme(document.documentElement.dataset.theme==="light"?"dark":"light");

boot();
</script>
</body>
</html>"""

if __name__ == "__main__":
    main()
