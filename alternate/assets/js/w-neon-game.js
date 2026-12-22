/* Channel Run: the small game behind the open berth on the work schedule.
   Turn the channel markers until the signal runs from the pilot station, through all three keys, to the manifest.
   Every board is built around one hidden route, so it can always be solved. Mouse, touch or keyboard; the clock starts on the first turn and
   can be switched off. window.ncChannelRun(returnFocusTo, linkedinUrl) opens it. */
(function(){
"use strict";
const COLS=6,ROWS=5,TIME=60,REDUCE=matchMedia("(prefers-reduced-motion: reduce)").matches;
// directions: 0 up, 1 right, 2 down, 3 left. A piece is the list of its open sides before turning.
const DX=[0,1,0,-1],DY=[-1,0,1,0],SIDE=["up","right","down","left"],PIECE={straight:[0,2],bend:[0,1],tee:[0,1,3]};
const LINES=["Term: Summer 2027","Status: open","Wanted: robotics or autonomy"];
const rnd=n=>Math.floor(Math.random()*n),id=(c,r)=>r*COLS+c;
let box,grid,msg,clock,bar,lines,cells=[],inRow=0,outRow=0,keys=[],lit=new Set(),left=TIME,started=false,done=true,timed=true,raf=0,last=0,back=null,url="",cursor=0,opened=0;

/* a winding route from the left edge to the right edge, found by a random walk that never crosses itself */
function route(){
  for(;;){
    const seen=new Set(),path=[];let c=0,r=rnd(ROWS);
    for(;;){
      seen.add(id(c,r));path.push([c,r]);
      if(c===COLS-1&&path.length>=11&&Math.random()<.6)return path;
      const go=[0,1,1,2,3].filter(d=>{const x=c+DX[d],y=r+DY[d];return x>=0&&y>=0&&x<COLS&&y<ROWS&&!seen.has(id(x,y))});
      if(!go.length||path.length>17)break;const d=go[rnd(go.length)];c+=DX[d];r+=DY[d];
    }
  }
}
const open=(cell)=>PIECE[cell.kind].map(s=>(s+cell.turn)%4);
function deal(){
  const p=route();inRow=p[0][1];outRow=p[p.length-1][1];
  cells=Array.from({length:COLS*ROWS},()=>({kind:["straight","bend","bend","tee"][rnd(4)],turn:rnd(4),spin:0,key:-1}));
  p.forEach(([c,r],i)=>{
    const from=i?dir(p[i],p[i-1]):3,to=i<p.length-1?dir(p[i],p[i+1]):1;cells[id(c,r)].kind=(from+2)%4===to?"straight":"bend";
  });
  const n=p.length;keys=[Math.round(n*.25),Math.round(n*.52),Math.round(n*.8)].map(i=>id(...p[i]));keys.forEach((k,i)=>cells[k].key=i);
  do cells.forEach(c=>{c.turn=rnd(4);c.spin=c.turn});while(flow().won||lit.size>3);
  left=TIME;started=false;done=false;opened=0;cursor=id(0,inRow);cancelAnimationFrame(raf);
}
const dir=(a,b)=>DX.findIndex((_,d)=>a[0]+DX[d]===b[0]&&a[1]+DY[d]===b[1]);
/* which markers carry the signal right now */
function flow(){
  lit=new Set();const first=id(0,inRow);
  if(open(cells[first]).includes(3)){const q=[first];lit.add(first);
    while(q.length){const k=q.pop(),c=k%COLS,r=(k-c)/COLS;for(const d of open(cells[k])){const x=c+DX[d],y=r+DY[d];if(x<0||y<0||x>=COLS||y>=ROWS)continue;const j=id(x,y);if(!lit.has(j)&&open(cells[j]).includes((d+2)%4)){lit.add(j);q.push(j)}}}}
  const end=id(COLS-1,outRow),arrives=lit.has(end)&&open(cells[end]).includes(1),n=keys.filter(k=>lit.has(k)).length;
  return{arrives,keys:n,won:arrives&&n===3};
}

/* ---------- drawing ---------- */
const PATHS={straight:"M50 0V100",bend:"M50 0V28Q50 50 72 50H100",tee:"M0 50H100M50 0V50"};
function build(){
  box=document.createElement("div");box.className="chr";box.id="channelRun";
  box.innerHTML=`<div class="chr-box" role="dialog" aria-modal="true" aria-labelledby="chrT" aria-describedby="chrR">
    <div class="chr-head"><h2 id="chrT">Channel Run</h2><span class="chr-time"><b id="chrC">60</b> <i>seconds</i> left</span><button type="button" class="chr-x" aria-label="Close the game">Close</button></div>
    <div class="chr-bar" aria-hidden="true"><i></i></div>
    <div class="chr-body">
      <div class="chr-sea"><span class="chr-in" aria-hidden="true">Pilot station</span><div class="chr-grid" role="group" aria-label="Channel markers, ${ROWS} rows of ${COLS}"></div><span class="chr-out" aria-hidden="true">Manifest</span></div>
      <div class="chr-side">
        <p id="chrR">The Summer 2027 manifest is sealed. Turn the markers so the signal runs from the pilot station to the manifest and passes through all three keys. The clock starts with your first turn.</p>
        <p class="chr-how">Tap or click a marker to turn it. On a keyboard, move with the arrow keys and turn with Enter or Space.</p>
        <ol class="chr-lines" aria-label="Manifest"></ol>
        <label class="chr-opt"><input type="checkbox" id="chrN"> Play without the clock</label>
        <div class="chr-msg" role="status" aria-live="polite"></div>
      </div>
    </div></div>`;
  document.body.appendChild(box);
  const q=s=>box.querySelector(s);grid=q(".chr-grid");msg=q(".chr-msg");clock=q("#chrC");bar=q(".chr-bar i");lines=q(".chr-lines");
  for(let k=0;k<COLS*ROWS;k++){const b=document.createElement("button");b.type="button";b.dataset.k=k;grid.appendChild(b)}
  grid.addEventListener("click",e=>{const b=e.target.closest("button");if(b){cursor=+b.dataset.k;turn(cursor)}});
  grid.addEventListener("focusin",e=>{const b=e.target.closest("button");if(b){cursor=+b.dataset.k;tab()}});
  grid.addEventListener("keydown",e=>{
    const d={ArrowUp:0,ArrowRight:1,ArrowDown:2,ArrowLeft:3}[e.key];if(d===undefined)return;e.preventDefault();
    const c=Math.max(0,Math.min(COLS-1,cursor%COLS+DX[d])),r=Math.max(0,Math.min(ROWS-1,Math.floor(cursor/COLS)+DY[d]));cursor=id(c,r);tab();grid.children[cursor].focus();
  });
  q("#chrN").addEventListener("change",e=>{timed=!e.target.checked;box.classList.toggle("calm",!timed);if(timed&&started&&!done){last=performance.now();tick(last)}else cancelAnimationFrame(raf);time()});
  box.addEventListener("click",e=>{if(e.target===box||e.target.closest(".chr-x,[data-close]"))close();else if(e.target.closest("[data-again]"))again()});
  box.addEventListener("keydown",e=>{
    if(e.key==="Escape"){e.preventDefault();e.stopPropagation();close();return}
    if(e.key!=="Tab")return;const f=[...box.querySelectorAll('button:not([tabindex="-1"]):not(:disabled),a[href],input')].filter(n=>n.offsetParent),a=f[0],z=f[f.length-1];
    if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}
  });
}
const tab=()=>[...grid.children].forEach((b,k)=>b.tabIndex=k===cursor?0:-1);
function draw(){
  const f=flow();
  [...grid.children].forEach((b,k)=>{
    const c=cells[k],on=lit.has(k),col=k%COLS,row=(k-col)/COLS;
    if(!b.firstChild||b.dataset.kind!==c.kind+c.key){b.dataset.kind=c.kind+c.key;b.innerHTML=`<svg viewBox="0 0 100 100" aria-hidden="true"><g><path class="bed" d="${PATHS[c.kind]}"/><path class="sig" d="${PATHS[c.kind]}"/></g>${c.key>=0?'<circle class="key" cx="50" cy="50" r="19"/><circle class="pip" cx="50" cy="50" r="7"/>':""}</svg>`}
    b.querySelector("g").style.transform=`rotate(${c.spin*90}deg)`;b.classList.toggle("on",on);b.classList.toggle("start",col===0&&row===inRow);b.classList.toggle("end",col===COLS-1&&row===outRow);
    b.setAttribute("aria-disabled",done);
    b.setAttribute("aria-label",`Row ${row+1}, column ${col+1}${k===id(0,inRow)?", next to the pilot station on the left":""}${k===id(COLS-1,outRow)?", next to the manifest on the right":""}. ${c.key>=0?"Key marker, ":""}open ${open(c).sort().map(d=>SIDE[d]).join(" and ")}${on?", carrying the signal":""}`);
  });
  grid.parentNode.style.setProperty("--in",(inRow+.5)/ROWS);grid.parentNode.style.setProperty("--out",(outRow+.5)/ROWS);
  grid.parentNode.classList.toggle("won",f.won);
  lines.innerHTML=LINES.map((l,i)=>`<li class="${i<f.keys||f.won?"read":""}">${i<f.keys||f.won?l:`<span role="img" aria-label="Sealed line" style="width:${[9,7,13][i]}rem"></span>`}</li>`).join("");
  return f;
}
function time(){clock.textContent=Math.ceil(left);bar.style.transform=`scaleX(${timed?left/TIME:1})`;box.classList.toggle("late",timed&&left<=10&&!done)}
function tick(now){if(done||!timed)return;left=Math.max(0,left-(now-last)/1000);last=now;time();if(left<=0){finish(false);return}raf=requestAnimationFrame(tick)}
function turn(k){
  if(done)return;const c=cells[k];c.turn=(c.turn+1)%4;c.spin++;
  if(!started){started=true;if(timed){last=performance.now();raf=requestAnimationFrame(tick)}}
  const f=draw();if(f.won){finish(true);return}
  if(f.keys!==opened){opened=f.keys;msg.className="chr-msg";msg.textContent=opened?`${opened} of 3 keys reached.`:""}
}
function finish(win){
  done=true;cancelAnimationFrame(raf);draw();time();msg.className="chr-msg "+(win?"win":"lose");
  msg.innerHTML=win?`<b>Manifest open</b><p>Summer 2027 is an open slot. Nathan is looking for a robotics or autonomy internship, and LinkedIn is the fastest way to reach him.</p><div class="row"><a class="wd-btn on" href="${url}" target="_blank" rel="noopener">Message on LinkedIn</a><button type="button" class="wd-btn" data-again>Play again</button></div>`
    :`<b>Time’s up</b><p>The signal didn’t reach the manifest. A new channel is ready when you are.</p><div class="row"><button type="button" class="wd-btn on" data-again>Try again</button><button type="button" class="wd-btn" data-close>Close</button></div>`;
  const f=msg.querySelector("a,button");if(f){f.focus({preventScroll:true});msg.scrollIntoView({block:"nearest",behavior:REDUCE?"auto":"smooth"})}
}
function again(){deal();msg.className="chr-msg";msg.textContent="";grid.querySelectorAll("button").forEach(b=>{b.dataset.kind="";b.innerHTML=""});draw();tab();time();grid.children[cursor].focus({preventScroll:true});box.querySelector(".chr-box").scrollTop=0}
function close(){done=true;cancelAnimationFrame(raf);box.classList.remove("show");document.documentElement.style.overflow="";if(back&&back.focus)back.focus({preventScroll:true})}
window.ncChannelRun=function(from,link){if(!box)build();back=from||document.activeElement;url=link||"";box.classList.add("show");document.documentElement.style.overflow="hidden";again()};
document.addEventListener("visibilitychange",()=>{if(!document.hidden)last=performance.now()});
document.addEventListener("skinchange",()=>{if(box&&box.classList.contains("show"))close()});
})();
