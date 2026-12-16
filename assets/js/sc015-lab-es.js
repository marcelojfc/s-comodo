(function () {
"use strict";
const root=document.getElementById("sc015-lab");
if(!root)return;
const quizData=[
  {
    "q": "Un amigo te envía una noticia sensacional. ¿Qué haces?",
    "choices": [
      "La comparto enseguida. Es demasiado importante.",
      "Busco la fuente original y verifico el contenido.",
      "Espero antes de compartirla, aunque me parezca creíble."
    ],
    "points": [
      0,
      2,
      1
    ]
  },
  {
    "q": "Alguien demuestra que una afirmación tuya es incorrecta.",
    "choices": [
      "Examino la demostración y, si es convincente, me corrijo.",
      "Intento salvar al menos una parte de mi argumento.",
      "Prefiero no continuar la discusión."
    ],
    "points": [
      2,
      0,
      1
    ]
  },
  {
    "q": "Durante una cena se habla de un tema que desconoces.",
    "choices": [
      "Repito algo que le oí decir a un experto.",
      "Escucho, sin necesidad de intervenir.",
      "Admito que no conozco el tema y hago preguntas."
    ],
    "points": [
      0,
      1,
      2
    ]
  },
  {
    "q": "Habías pronosticado un resultado con seguridad. Ocurrió lo contrario.",
    "choices": [
      "Reconozco el error e intento entender por qué falló mi predicción.",
      "Sostengo que, en el fondo, tenía razón de todos modos.",
      "Evito hablar de mi predicción anterior."
    ],
    "points": [
      2,
      0,
      1
    ]
  },
  {
    "q": "Encuentras un estudio que confirma perfectamente tus ideas.",
    "choices": [
      "Lo comparto: ¡la ciencia me da la razón!",
      "Lo guardo y me propongo leerlo con más atención.",
      "Compruebo cómo se realizó, sus limitaciones y si existen otros estudios."
    ],
    "points": [
      0,
      1,
      2
    ]
  },
  {
    "q": "Te piden que expliques en detalle algo que crees conocer. Descubres que no sabes hacerlo.",
    "choices": [
      "Improviso una explicación plausible.",
      "Admito que no lo conozco lo suficiente e intento aprender más.",
      "Pregunto si alguien puede explicarlo mejor."
    ],
    "points": [
      0,
      2,
      1
    ]
  },
  {
    "q": "Una persona con la que sueles discrepar presenta un argumento convincente.",
    "choices": [
      "Lo reconozco y considero si debo cambiar mi postura.",
      "Recuerdo inmediatamente las demás ocasiones en que se equivocó.",
      "Admito que el argumento es interesante, pero mantengo la cautela."
    ],
    "points": [
      2,
      0,
      1
    ]
  },
  {
    "q": "Has obtenido una puntuación alta en este juego. ¿Cuál es tu primer pensamiento?",
    "choices": [
      "Lo sabía. Estoy por encima de la media.",
      "Es un juego divertido, pero no demuestra lo inteligente que soy.",
      "Lo comparto para bromear con mis amigos."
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
    "La sirena de las certezas",
    "La respuesta llega antes que la pregunta. Intenta verificar una creencia antes de defenderla."
  ],
  [
    "El sabelotodo en mantenimiento",
    "Algunas dudas útiles, pero a veces la necesidad de tener razón toma el volante. Deja que las pruebas también conduzcan."
  ],
  [
    "Cerebro con revisión activa",
    "Muestras disposición a escuchar y verificar. No conviertas eso en otro motivo para sentirte superior."
  ],
  [
    "El sabio provisional",
    "Has elegido a menudo las respuestas más reflexivas. Pero solo son ocho preguntas editoriales, no un doctorado en sabiduría."
  ]
];
 const b=score<=4?0:score<=9?1:score<=13?2:3;
 results.replaceChildren();
 const heading=document.createElement("strong");heading.textContent=labels[b][0]+" — "+score+"/16";
 const p=document.createElement("p");p.textContent=labels[b][1]+" La puntuación es puramente lúdica, no una medida psicológica.";
 results.append(heading,p);results.hidden=false;results.focus();
});
root.querySelector("#sc015-quiz-reset").addEventListener("click",()=>{form.reset();results.hidden=true;results.replaceChildren()});
const words=[
  {
    "n": 1,
    "word": "ESCUCHA",
    "r": 2,
    "c": 0,
    "dir": "h",
    "clue": "Resulta útil antes de responder a quien piensa de otro modo (7)"
  },
  {
    "n": 2,
    "word": "CERTEZA",
    "r": 2,
    "c": 2,
    "dir": "v",
    "clue": "Cuando es absoluta e injustificada, puede cegarnos (7)"
  },
  {
    "n": 3,
    "word": "HUMILDAD",
    "r": 2,
    "c": 9,
    "dir": "v",
    "clue": "Nos ayuda a admitir que podemos equivocarnos (8)"
  },
  {
    "n": 4,
    "word": "ERROR",
    "r": 4,
    "c": 1,
    "dir": "h",
    "clue": "Admitirlo parece un deporte extremo para ciertos sabelotodos (5)"
  },
  {
    "n": 5,
    "word": "FUENTE",
    "r": 6,
    "c": 0,
    "dir": "h",
    "clue": "Conviene comprobarla antes de compartir una noticia (6)"
  },
  {
    "n": 6,
    "word": "DUDA",
    "r": 7,
    "c": 6,
    "dir": "v",
    "clue": "Abre espacio a las preguntas antes de emitir juicios (4)"
  },
  {
    "n": 7,
    "word": "SABIDURIA",
    "r": 8,
    "c": 1,
    "dir": "h",
    "clue": "No es sinónimo de cociente intelectual ni una medalla permanente (9)"
  },
  {
    "n": 8,
    "word": "PRUEBA",
    "r": 10,
    "c": 1,
    "dir": "h",
    "clue": "Sustenta una afirmación mejor que el volumen de la voz (6)"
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
 if(entries.has(k)&&entries.get(k)!==letter)throw Error("Conflicto en la cuadrícula "+k);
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
 input.setAttribute("aria-label","Casilla fila "+(r+1)+", columna "+(c+1)+(num?", palabra "+num:""));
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
 live.textContent=correct===nodes.size?"¡Enhorabuena! Crucigrama completado correctamente.":correct+" letras correctas de "+nodes.size+". Casillas rellenadas: "+filled+". Las letras incorrectas están resaltadas.";
});
root.querySelector("#sc015-clear-crossword").addEventListener("click",()=>{root.querySelector("#sc015-check-crossword").disabled=false;for(const n of nodes.values()){n.input.value="";n.cell.classList.remove("error")}live.textContent="Cuadrícula reiniciada.";if(active)nodes.get(active.cells[0]).input.focus()});
root.querySelector("#sc015-reveal-crossword").addEventListener("click",()=>{root.querySelector("#sc015-check-crossword").disabled=true;for(const [k,n]of nodes){n.input.value=entries.get(k);n.cell.classList.remove("error")}live.textContent="Soluciones mostradas. Para comprobar otro intento propio, reinicia la cuadrícula."});
})();