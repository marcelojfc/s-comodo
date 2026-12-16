(function () {
"use strict";
const root=document.getElementById("sc015-lab");
if(!root)return;
const quizData=[
  {
    "q": "A friend sends you a sensational news story. What do you do?",
    "choices": [
      "I share it immediately. It's too important.",
      "I look for the original source and verify the content.",
      "I wait before sharing it, even if it seems credible."
    ],
    "points": [
      0,
      2,
      1
    ]
  },
  {
    "q": "Someone demonstrates that a claim you made is wrong.",
    "choices": [
      "I examine the evidence and correct myself if it is convincing.",
      "I try to salvage at least part of my argument.",
      "I prefer not to continue the discussion."
    ],
    "points": [
      2,
      0,
      1
    ]
  },
  {
    "q": "At dinner, people discuss a subject you know nothing about.",
    "choices": [
      "I repeat something I heard an expert say.",
      "I listen without necessarily joining in.",
      "I admit I don't know the subject and ask questions."
    ],
    "points": [
      0,
      1,
      2
    ]
  },
  {
    "q": "You confidently predicted an outcome. The opposite happened.",
    "choices": [
      "I acknowledge the mistake and try to understand why the prediction failed.",
      "I insist that, deep down, I was right anyway.",
      "I avoid discussing my previous prediction."
    ],
    "points": [
      2,
      0,
      1
    ]
  },
  {
    "q": "You find a study that perfectly confirms your beliefs.",
    "choices": [
      "I share it: science agrees with me!",
      "I save it and intend to read more about it.",
      "I check its methods, limitations and whether other research exists."
    ],
    "points": [
      0,
      1,
      2
    ]
  },
  {
    "q": "Someone asks you to explain in detail something you think you understand. You realise you cannot.",
    "choices": [
      "I improvise a plausible explanation.",
      "I admit I don't know enough and try to learn more.",
      "I ask whether someone else can explain it better."
    ],
    "points": [
      0,
      2,
      1
    ]
  },
  {
    "q": "Someone you often disagree with makes a convincing argument.",
    "choices": [
      "I acknowledge it and consider changing my position.",
      "I immediately recall other occasions when they were wrong.",
      "I admit the argument is interesting, but remain cautious."
    ],
    "points": [
      2,
      0,
      1
    ]
  },
  {
    "q": "You get a high score on this quiz. What is your first thought?",
    "choices": [
      "I knew it. I'm above average.",
      "It's a fun game, but it doesn't prove how intelligent I am.",
      "I share it as a joke with friends."
    ],
    "points": [
      0,
      2,
      1
    ]
  }
];
const form=root.querySelector("#sc015-quiz-form");
const results=root.querySelector("#sc015-quiz-results");
quizData.forEach((item,i)=>{
 const set=document.createElement("fieldset");set.className="lab-question";
 const leg=document.createElement("legend");leg.textContent=(i+1)+". "+item.q;set.appendChild(leg);
 item.choices.forEach((choice,j)=>{
 const label=document.createElement("label");label.className="lab-option";
 const input=document.createElement("input");input.type="radio";input.name="sc015-q"+i;input.value=String(j);input.required=true;
 const span=document.createElement("span");span.textContent=String.fromCharCode(65+j)+". "+choice;
 label.append(input,span);set.appendChild(label);
 });
 form.insertBefore(set,form.querySelector('.lab-buttons'));
});
form.addEventListener("submit",function(e){
 e.preventDefault();
 if(!form.reportValidity())return;
 let score=0;quizData.forEach((item,i)=>{const a=form.querySelector('input[name="sc015-q'+i+'"]:checked');score+=item.points[Number(a.value)];});
 const labels=[
  [
    "The siren of certainty",
    "The answer arrives before the question. Try checking a belief before defending it."
  ],
  [
    "The know-it-all under maintenance",
    "Some useful doubts, but sometimes the need to be right takes the wheel. Let the evidence drive too."
  ],
  [
    "A brain with active review",
    "You show a willingness to listen and verify. Don't turn that into another reason to feel superior."
  ],
  [
    "The provisional sage",
    "You often chose the more reflective answers. But these are eight editorial questions, not a doctorate in wisdom."
  ]
];
 const b=score<=4?0:score<=9?1:score<=13?2:3;
 results.replaceChildren();
 const heading=document.createElement("strong");heading.textContent=labels[b][0]+" — "+score+"/16";
 const p=document.createElement("p");p.textContent=labels[b][1]+" The score is purely for fun, not a psychological measure.";
 results.append(heading,p);results.hidden=false;results.focus();
});
root.querySelector("#sc015-quiz-reset").addEventListener("click",()=>{form.reset();results.hidden=true;results.replaceChildren()});
const words=[
  {
    "n": 1,
    "word": "CERTAINTY",
    "r": 0,
    "c": 7,
    "dir": "v",
    "clue": "When absolute and unjustified, it can blind us (9)"
  },
  {
    "n": 2,
    "word": "WISDOM",
    "r": 1,
    "c": 0,
    "dir": "h",
    "clue": "Neither synonymous with IQ nor a permanent medal (6)"
  },
  {
    "n": 3,
    "word": "SOURCE",
    "r": 1,
    "c": 2,
    "dir": "v",
    "clue": "Check it before sharing a news story (6)"
  },
  {
    "n": 4,
    "word": "HUMILITY",
    "r": 3,
    "c": 1,
    "dir": "h",
    "clue": "Helps us admit that we may be wrong (8)"
  },
  {
    "n": 5,
    "word": "EVIDENCE",
    "r": 6,
    "c": 2,
    "dir": "h",
    "clue": "Supports a claim better than a loud voice (8)"
  },
  {
    "n": 6,
    "word": "DOUBT",
    "r": 6,
    "c": 5,
    "dir": "v",
    "clue": "Makes room for questions before handing down verdicts (5)"
  },
  {
    "n": 7,
    "word": "ERROR",
    "r": 6,
    "c": 9,
    "dir": "v",
    "clue": "Admitting one can seem like an extreme sport for know-it-alls (5)"
  },
  {
    "n": 8,
    "word": "LISTEN",
    "r": 10,
    "c": 2,
    "dir": "h",
    "clue": "Do this before replying to someone who thinks differently (6)"
  }
];
const grid=root.querySelector("#sc015-crossword-grid");
const clueH=root.querySelector("#sc015-clues-h");
const clueV=root.querySelector("#sc015-clues-v");
const live=root.querySelector("#sc015-crossword-status");
const entries=new Map(), membership=new Map(), starts=new Map();let active=null;
const key=(r,c)=>r+","+c;
words.forEach(w=>{
 w.cells=[];
 [...w.word].forEach((letter,i)=>{const r=w.r+(w.dir==="v"?i:0),c=w.c+(w.dir==="h"?i:0),k=key(r,c);
 if(entries.has(k)&&entries.get(k)!==letter)throw Error("Grid conflict "+k);
 entries.set(k,letter);w.cells.push(k);
 const m=membership.get(k)||[];m.push(w);membership.set(k,m);
 });
 starts.set(key(w.r,w.c),w.n);
});
const nodes=new Map();
for(let r=0;r<11;r++)for(let c=0;c<10;c++){
 const k=key(r,c),cell=document.createElement("div");cell.className="crossword-cell";
 if(!entries.has(k)){cell.classList.add("block");cell.setAttribute("aria-hidden","true");grid.appendChild(cell);continue}
 const num=starts.get(k);
 if(num){const badge=document.createElement("span");badge.className="crossword-number";badge.textContent=String(num);cell.appendChild(badge)}
 const input=document.createElement("input");input.type="text";input.maxLength=1;input.autocomplete="off";input.spellcheck=false;input.autocapitalize="characters";input.inputMode="text";
 input.setAttribute("aria-label","Cell row "+(r+1)+", column "+(c+1)+(num?", word "+num:""));
 input.dataset.cell=k;
 cell.appendChild(input);grid.appendChild(cell);nodes.set(k,{cell,input,r,c});
 input.addEventListener("focus",()=>{const members=membership.get(k);if(!active||!members.includes(active))setActive(members[0])});
 input.addEventListener("click",()=>{const members=membership.get(k);if(members.length>1&&active&&members.includes(active)){setActive(members[(members.indexOf(active)+1)%members.length]);}});
 input.addEventListener("input",()=>{
  const clean=input.value.toUpperCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[^A-Z]/g,"").slice(-1);
  input.value=clean;cell.classList.remove("error");live.textContent="";
  if(clean&&active){const i=active.cells.indexOf(k);const next=active.cells[i+1];if(next)nodes.get(next).input.focus()}
 });
 input.addEventListener("keydown",e=>{
  if(e.key==="Backspace"&&!input.value&&active){const p=active.cells[active.cells.indexOf(k)-1];if(p){nodes.get(p).input.value="";nodes.get(p).input.focus();e.preventDefault()}}
  const moves={ArrowLeft:[r,c-1],ArrowRight:[r,c+1],ArrowUp:[r-1,c],ArrowDown:[r+1,c]};
  if(moves[e.key]){const target=nodes.get(key(...moves[e.key]));if(target){target.input.focus();e.preventDefault()}}
 });
}
function setActive(w){
 active=w;for(const [k,n]of nodes)n.cell.classList.toggle("active",w.cells.includes(k));
 root.querySelectorAll(".clue-button").forEach(b=>b.setAttribute("aria-pressed",String(Number(b.dataset.word)===w.n)));
}
words.forEach(w=>{
 const li=document.createElement("li"),btn=document.createElement("button");btn.type="button";btn.className="clue-button";btn.dataset.word=String(w.n);btn.setAttribute("aria-pressed","false");btn.textContent=w.n+". "+w.clue;
 btn.addEventListener("click",()=>{setActive(w);nodes.get(w.cells[0]).input.focus()});li.appendChild(btn);
 (w.dir==="h"?clueH:clueV).appendChild(li);
});
root.querySelector("#sc015-check-crossword").addEventListener("click",()=>{
 let correct=0,filled=0;
 for(const [k,n]of nodes){const value=n.input.value.toUpperCase();if(value)filled++;if(value===entries.get(k))correct++;n.cell.classList.toggle("error",Boolean(value&&value!==entries.get(k)))}
 live.textContent=correct===nodes.size?"Well done! Crossword completed correctly.":correct+" correct letters out of "+nodes.size+". Filled cells: "+filled+". Incorrect letters are highlighted.";
});
root.querySelector("#sc015-clear-crossword").addEventListener("click",()=>{root.querySelector("#sc015-check-crossword").disabled=false;for(const n of nodes.values()){n.input.value="";n.cell.classList.remove("error")}live.textContent="Grid reset.";if(active)nodes.get(active.cells[0]).input.focus()});
root.querySelector("#sc015-reveal-crossword").addEventListener("click",()=>{root.querySelector("#sc015-check-crossword").disabled=true;for(const [k,n]of nodes){n.input.value=entries.get(k);n.cell.classList.remove("error")}live.textContent="Solutions displayed. To check your own attempt again, reset the grid."});
})();