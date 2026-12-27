/* =====================================================================
   THE DATA. Every project card comes from this one list.
     status  : public | private | dev
                public  = you can open the code or a live link
                private = the work is real, the code and details are not shown
                dev     = being built
     lens    : "security", "products", or both
     img     : file in img/ ; fit:"contain" keeps the whole picture
     full    : true = nothing about the project is shown (title, text and image all withheld)
     related : project numbers shown as links in the details panel
   ===================================================================== */
const DATA=JSON.parse(document.getElementById("data").textContent);
const EX=DATA.projects, TL=DATA.timeline;

const STATUS = {
  public:{t:"Public",what:"You can open the code or a live link."},
  private:{t:"Private",what:"The work is real, but the code and details are private."},
  dev:{t:"Building",what:"Being built, so it may change."},
};
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const pad = n => String(n).padStart(2,"0");
const esc = s => String(s).replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;");
const name = e => e.full ? "Withheld project" : e.title;

function art(e){
  if(e.full) return `<span class="art withheld empty">Withheld</span>`;
  const cls = e.fit==="contain" ? "contain" : "";
  const bg = e.fit==="contain" ? " on-black" : "";
  const dims = (e.w && e.h) ? ` width="${e.w}" height="${e.h}"` : "";
  return `<span class="art${bg}"><img class="${cls}" src="/img/${esc(e.img)}.jpg" alt="Screenshot of ${esc(e.title)}"${dims} loading="lazy"></span>`;
}

/* ---- the cards ---- */
const grid = document.getElementById("grid");
/* ---- filters ---- */
let lens="all"; const on=new Set();
const countEl=document.getElementById("count");
function apply(){
  let shown=0;
  grid.querySelectorAll(".fig").forEach(c=>{
    const ok=(lens==="all"||c.dataset.lens.split(" ").includes(lens)) && (!on.size||on.has(c.dataset.status));
    c.hidden=!ok; if(ok) shown++;
  });
  countEl.textContent=`Showing ${shown} of ${EX.length}`;
}
document.getElementById("lens").addEventListener("click",ev=>{
  const b=ev.target.closest("button"); if(!b) return;
  lens=b.dataset.v;
  document.querySelectorAll("#lens button").forEach(x=>x.setAttribute("aria-pressed",x===b));
  apply();
});
document.getElementById("stat").addEventListener("click",ev=>{
  const b=ev.target.closest("button"); if(!b) return;
  on.has(b.dataset.v)?on.delete(b.dataset.v):on.add(b.dataset.v);
  b.setAttribute("aria-pressed",on.has(b.dataset.v));
  apply();
});
apply();

/* ---- the details panel ---- */
const dlg=document.getElementById("sheet"), body=document.getElementById("sheet-body"), pos=document.getElementById("sheet-pos"), sheetClose=document.getElementById("sheet-close");
let cur=null;
const cardEl = no => grid.querySelector(`.fig-btn[data-no="${no}"]`) || grid.querySelector(`.fig[data-no="${no}"]`);
const visible=()=>[...grid.querySelectorAll(".fig:not([hidden])")].map(c=>+c.dataset.no);

function neighbour(n,dir){
  if(!n) return `<span></span>`;
  const x=EX.find(q=>q.no===n);
  if(!x) return `<span></span>`;
  const dims=(x.w && x.h) ? ` width="${x.w}" height="${x.h}"` : "";
  const im=x.full?`<span class="nb-img withheld"></span>`:`<span class="nb-img"><img src="/img/${esc(x.img)}.jpg" alt=""${dims} loading="lazy"></span>`;
  return `<button type="button" class="nb ${dir==="Next"?"next":""}" data-go="${n}"><span><span class="nb-d">${dir} project</span><span class="nb-t">${esc(name(x))}</span></span>${im}</button>`;
}
function decode(el){
  if(reduce||!el) return;
  const txt=el.dataset.text, pool="01#%@*+=<>/", t0=performance.now();
  (function tick(now){
    const p=Math.min(1,(now-t0)/750); let out="";
    for(let k=0;k<txt.length;k++) out+=(txt[k]===" "||k<txt.length*p)?txt[k]:pool[(Math.random()*pool.length)|0];
    el.textContent=out; if(p<1) requestAnimationFrame(tick); else el.textContent=txt;
  })(t0);
}
function render(no){
  const e=EX.find(x=>x.no===no);
  // Hinglish: unknown #project-<no> hash pe TypeError se bachne ke liye early return
  if(!e) return false;
  cur=no;
  const v=visible(), i=v.indexOf(no), prev=v[i-1], next=v[i+1];
  pos.textContent = i>=0 ? `Project ${pad(no)}, ${i+1} of ${v.length} shown` : `Project ${pad(no)}`;
  const rel = e.related.map(n=>EX.find(x=>x.no===n)).filter(r=>r && !r.full);
  const nbs=`<div class="nbs">${neighbour(prev,"Previous")}${neighbour(next,"Next")}</div>`;
  const st = STATUS[e.status] || {t: e.status, what: ""};
  body.innerHTML = e.full ? `
    <span class="sh-num" aria-hidden="true">${pad(e.no)}</span>
    <div class="sh-media">${art(e)}</div>
    <div class="sh-text">
      <div class="sh-h"><span class="no">${pad(e.no)}</span><h2>Withheld project</h2></div>
      <div class="stline"><span class="st private">Private</span><p>${esc(e.statusNote)}</p></div>
    </div>${nbs}` : `
    <span class="sh-num" aria-hidden="true">${pad(e.no)}</span>
    <div class="sh-media">${art(e)}${e.cap?`<p class="cap">${esc(e.cap)}</p>`:""}</div>
    <div class="sh-text">
      <div class="sh-h"><span class="no">${pad(e.no)}</span><h2 data-text="${esc(e.title)}">${esc(e.title)}</h2></div>
      <div class="stline"><span class="st ${esc(e.status)}">${esc(st.t)}</span><p>${esc(st.what)} ${esc(e.statusNote)}</p></div>
      ${e.get?`<div class="get">${e.get.map(([n,u],k)=>`<a class="btn ${k?"alt":""}" href="${esc(u)}" target="_blank" rel="noopener">${esc(n)}</a>`).join("")}</div>`:""}
      <div class="get"><a class="btn alt" href="/projects/${esc(e.slug)}/">${e.shots?`Full page with ${e.shots} screenshots`:"Open the full page"}</a></div>
      <h3>What it does</h3><p>${esc(e.long).replace(/\{secret(-lines)?\}/g,'<span class="secret$1"><span>Confidential</span></span>').replace("secret-lines","secret lines")}</p>${e.credit?`<p>${esc(e.credit)}</p>`:""}
      ${e.withheld?`<h3>What’s withheld</h3><p><span class="redact rw-11" data-why="${esc(e.withheld)}">withheld</span> ${esc(e.withheld)}</p>`:""}
      <h3>Check it yourself</h3>
      <div class="links">${e.links.length?e.links.map(([n,u])=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)}</a>`).join(""):`<span>Nothing public to link.</span>`}</div>
      <h3>Built with</h3><div class="chips">${e.tags.map(t=>`<span>${esc(t)}</span>`).join("")}</div>
      ${rel.length?`<h3>Related projects</h3><div class="links">${rel.map(r=>`<button type="button" data-go="${r.no}">${pad(r.no)} ${esc(r.title)}</button>`).join("")}</div>`:""}
    </div>${nbs}`;
  [...body.querySelectorAll(".sh-text > *")].forEach((el,k)=>el.style.setProperty("--i",k));
  decode(body.querySelector(".sh-h h2[data-text]"));
  dlg.scrollTop=0;
  return true;
}
function openSheet(no){
  const wasOpen=dlg.open;
  if(!render(no)) return;
  if(!wasOpen) dlg.showModal();
  else sheetClose.focus();
  history.replaceState(null,"","#project-"+pad(no));
}
grid.addEventListener("click",ev=>{ const c=ev.target.closest(".fig-btn, .fig"); if(c) openSheet(+c.dataset.no); });
body.addEventListener("click",ev=>{ const b=ev.target.closest("[data-go]"); if(b) openSheet(+b.dataset.go); });
sheetClose.addEventListener("click",()=>dlg.close());
dlg.addEventListener("click",ev=>{ if(ev.target===dlg) dlg.close(); });
dlg.addEventListener("close",()=>{ history.replaceState(null,"","#projects"); const b=cardEl(cur); b&&b.focus(); });
dlg.addEventListener("keydown",ev=>{
  if(ev.key!=="ArrowLeft"&&ev.key!=="ArrowRight") return;
  const v=visible(), i=v.indexOf(cur), n=v[i+(ev.key==="ArrowRight"?1:-1)];
  if(n){ev.preventDefault();openSheet(n)}
});
dlg.addEventListener("pointermove",ev=>{
  const art=body.querySelector(".sh-media .art"); if(!art||reduce) return;
  const r=art.getBoundingClientRect();
  const nx=Math.max(-1,Math.min(1,(ev.clientX-(r.left+r.width/2))/(r.width)));
  const ny=Math.max(-1,Math.min(1,(ev.clientY-(r.top+r.height/2))/(r.height)));
  art.style.setProperty("--ry",(nx*5)+"deg"); art.style.setProperty("--rx",(-ny*4)+"deg");
});
const m=location.hash.match(/^#project-(\d+)$/);
if(m) openSheet(+m[1]);

/* ---- motion: one idea, drafting. Everything respects reduced motion. ---- */


/* the hero grid lights up around the cursor, and the ruler reads out the position */
const hero=document.getElementById("subject"), ruler=hero.querySelector(".ruler"), mark=ruler.querySelector(".mark"), readout=mark.querySelector("span");
if(!reduce){
  hero.addEventListener("pointermove",ev=>{
    const r=hero.getBoundingClientRect();
    hero.style.setProperty("--mx",(ev.clientX-r.left)+"px"); hero.style.setProperty("--my",(ev.clientY-r.top)+"px");
    const rr=ruler.getBoundingClientRect();
    const x=Math.max(0,Math.min(rr.width,ev.clientX-rr.left));
    mark.style.left=x+"px"; readout.textContent=(x/80).toFixed(1)+" cm"; hero.classList.add("live");
  });
  hero.addEventListener("pointerleave",()=>{ hero.style.setProperty("--mx","-999px"); hero.classList.remove("live"); });
}

/* ---- the portrait: bits fly in and settle into characters ---- */
const ART=DATA.art.rows, ASCII_COLS=DATA.art.cols, ASCII_RAMP=DATA.art.ramp;
(function(){
  const cv=document.getElementById("ascii"); if(!cv||!cv.getContext) return;
  const darkTheme=document.documentElement.dataset.theme==="dark";
  window.INK=darkTheme?"126,162,255":"29,68,181"; window.INK2=darkTheme?"233,239,255":"15,26,58"; const ctx=cv.getContext("2d"), COLS=ASCII_COLS, ROWS=ART.length, RAMP=ASCII_RAMP;
  let cw=0,ch=0,parts=[],t0=0,vis=true,mx=-999,my=-999,raf=0;
  function layout(){
    const w=cv.clientWidth; if(!w) return;
    const dpr=Math.min(2,window.devicePixelRatio||1);
    cw=w/COLS; ch=cw/0.55; const h=ch*ROWS;
    cv.width=Math.round(w*dpr); cv.height=Math.round(h*dpr); cv.style.height=h+"px"; ctx.setTransform(dpr,0,0,dpr,0,0);
    parts=[];
    for(let r=0;r<ROWS;r++) for(let c=0;c<ART[r].length;c++){
      const k=ART[r][c]; if(k===" ") continue;
      const tx=c*cw+cw/2, ty=r*ch+ch/2;
      parts.push({k,r,c,tx,ty,dens:RAMP.indexOf(k),
        sx:tx+(Math.random()-.5)*w*2.4, sy:ty+(Math.random()-.5)*h*1.8,
        d:Math.random()*1.3+(c/COLS)*.5, bit:Math.random()<.5?"0":"1", ox:0, oy:0});
    }
    t0=performance.now();
  }
  function draw(now){
    const t=(now-t0)/1000, w=cv.clientWidth, h=ch*ROWS;
    ctx.clearRect(0,0,w,h); ctx.font=Math.round(ch*.92)+"px ui-monospace,Consolas,monospace"; ctx.textAlign="center"; ctx.textBaseline="middle";
    const beam=((now/45)%(ROWS+30))-15;
    for(const q of parts){
      let p=Math.max(0,Math.min(1,(t-q.d)/1.3)), e=1-Math.pow(1-p,3);
      let x=q.sx+(q.tx-q.sx)*e, y=q.sy+(q.ty-q.sy)*e, glyph=p>.92?q.k:q.bit;
      let a=p>.92 ? .4+q.dens*.04 : .2+p*.4;
      if(p>=1){                                   // settled: shimmer, a scan beam, and push-away from the cursor
        a*=.88+.12*Math.sin(now/520+q.c*.45+q.r*.3);
        const dx=x-mx, dy=y-my, dist=Math.hypot(dx,dy), R=cw*7;
        const gx=dist<R&&dist>0?dx/dist*(R-dist)*.5:0, gy=dist<R&&dist>0?dy/dist*(R-dist)*.5:0;
        q.ox+=(gx-q.ox)*.14; q.oy+=(gy-q.oy)*.14; x+=q.ox; y+=q.oy;
        if(Math.abs(q.r-beam)<2){ ctx.fillStyle="rgba(240,180,41,"+Math.min(1,a+.5)+")"; ctx.fillText(glyph,x,y); continue; }
      }
      ctx.fillStyle="rgba("+(q.dens>=10?INK2:INK)+","+Math.min(1,a)+")"; ctx.fillText(glyph,x,y);
    }
  }
  function loop(now){ if(vis) draw(now); raf=requestAnimationFrame(loop); }
  layout();
  if(reduce){ parts.forEach(q=>{q.d=-9}); t0=performance.now()-5000; draw(t0+5000); window.addEventListener("resize",()=>{layout();t0=performance.now()-5000;draw(t0+5000)}); }
  else{
    raf=requestAnimationFrame(loop);
    let rz; window.addEventListener("resize",()=>{clearTimeout(rz);rz=setTimeout(layout,150)});
    new IntersectionObserver(en=>{vis=en[0].isIntersecting}).observe(cv);
    hero.addEventListener("pointermove",ev=>{const r=cv.getBoundingClientRect();mx=ev.clientX-r.left;my=ev.clientY-r.top});
    hero.addEventListener("pointerleave",()=>{mx=my=-999});
    cv.addEventListener("click",layout);
    // Hinglish: keyboard users ke liye Enter ya Space se ASCII portrait replay karo
    cv.addEventListener("keydown",ev=>{ if(ev.key==="Enter"||ev.key===" "){ ev.preventDefault(); layout(); } });
  }
})();

/* ---- scroll progress along the top bar ---- */
const prog=document.querySelector(".progress i");
addEventListener("scroll",()=>{const d=document.documentElement, max=d.scrollHeight-d.clientHeight; prog.style.width=(max>0?(scrollY/max)*100:0)+"%"},{passive:true});

/* each card is drawn in once as it scrolls into view; each timeline step fills in */
const io = new IntersectionObserver((entries)=>{
  entries.forEach(en=>{
    if(!en.isIntersecting) return;
    const el=en.target; el.classList.add("in"); io.unobserve(el);
    if(el.classList.contains("fig")) setTimeout(()=>el.classList.add("done"),1100);
  });
},{threshold:0,rootMargin:"0px 0px -4% 0px"});
document.querySelectorAll(".fig").forEach(el=>io.observe(el));
/* ---- the timeline: one list, filtered by kind ---- */
let tlKind="all", tlAll=false; const TL_SHOW=9;
const chain=document.getElementById("chain"), tlMore=document.getElementById("tl-more");
const tlItems=[...chain.querySelectorAll("li")];
function drawTL(){
  tlItems.forEach((li,i)=>{
    const match=tlKind==="all"||li.dataset.k===tlKind;
    const within=!(tlKind==="all"&&!tlAll)||i<TL_SHOW;
    li.hidden=!(match&&within);
    if(!li.hidden){ if(reduce) li.classList.add("in"); else io.observe(li); }
  });
  tlMore.hidden=!(tlKind==="all"&&!tlAll&&tlItems.length>TL_SHOW);
}
document.getElementById("tl-filters").addEventListener("click",ev=>{
  const b=ev.target.closest("button"); if(!b) return;
  tlKind=b.dataset.v; document.querySelectorAll("#tl-filters button").forEach(x=>x.setAttribute("aria-pressed",x===b)); drawTL();
});
tlMore.addEventListener("click",()=>{tlAll=true;drawTL()});

// Hinglish: touch devices pe .redact bars click/tap se .is-open toggle karein
document.addEventListener("click",ev=>{
  const r=ev.target.closest(".redact");
  document.querySelectorAll(".redact.is-open").forEach(el=>{ if(el!==r) el.classList.remove("is-open"); });
  if(r) r.classList.toggle("is-open");
});

/* ---- command palette: Ctrl+K, Cmd+K or / ---- */
const themeBtn=document.getElementById("theme");
const pal=document.getElementById("palette"), palIn=document.getElementById("pal-input"), palList=document.getElementById("pal-list");
const goTo=h=>{location.hash=h};
const ITEMS=[
  {t:"About",s:"Section",run:()=>goTo("#subject")},
  {t:"Projects",s:"Section",run:()=>goTo("#projects")},
  {t:"Timeline",s:"Section",run:()=>goTo("#timeline")},
  {t:"Toolkit and more",s:"Section",run:()=>goTo("#toolkit")},
  {t:"Contact",s:"Section",run:()=>goTo("#contact")},
  ...EX.filter(e=>!e.full).map(e=>({t:`${pad(e.no)} ${e.title}`,s:STATUS[e.status].t,run:()=>openSheet(e.no),k:`${e.short} ${e.tags.join(" ")}`})),
  ...EX.filter(e=>!e.full&&Array.isArray(e.get)).flatMap(e=>e.get.map(([label,url])=>({t:`${e.title}: ${label}`,s:"Link",run:()=>window.open(url,"_blank","noopener"),k:`${e.short} ${e.tags.join(" ")}`}))),
  {t:"Open LinkedIn",s:"Link",run:()=>window.open("https://www.linkedin.com/in/chandransh-gupta","_blank","noopener")},
  {t:"Open GitHub",s:"Link",run:()=>window.open("https://github.com/chandranshgupta","_blank","noopener")},
  {t:"Switch between day and night blueprint",s:"Action",run:()=>themeBtn&&themeBtn.click()},
];
let palSel=0, palShown=[];
function drawPal(){
  const q=palIn.value.trim().toLowerCase();
  palShown=ITEMS.filter(i=>!q||(i.t+" "+(i.k||"")+" "+i.s).toLowerCase().includes(q));
  palSel=Math.min(palSel,Math.max(0,palShown.length-1));
  palList.innerHTML=palShown.length?palShown.map((i,n)=>`<li id="pal-opt-${n}" role="option" data-n="${n}" aria-selected="${n===palSel}"><span>${esc(i.t)}</span><small>${esc(i.s)}</small></li>`).join(""):`<li id="pal-opt-empty" role="option" aria-selected="false"><span>Nothing matches. Try a project name or a skill.</span><small></small></li>`;
  if(palShown.length) palIn.setAttribute("aria-activedescendant","pal-opt-"+palSel);
  else palIn.removeAttribute("aria-activedescendant");
}
function openPal(){ palIn.value=""; palSel=0; palIn.setAttribute("aria-expanded","true"); drawPal(); if(!pal.open) pal.showModal(); palIn.focus(); }
function runPal(n){ const it=palShown[n]; if(!it) return; pal.close(); setTimeout(it.run,30); }
pal.addEventListener("close",()=>{ palIn.setAttribute("aria-expanded","false"); palIn.removeAttribute("aria-activedescendant"); });
document.getElementById("open-pal").addEventListener("click",openPal);
palIn.addEventListener("input",()=>{palSel=0;drawPal()});
palIn.addEventListener("keydown",ev=>{
  if(ev.key==="ArrowDown"){ev.preventDefault();palSel=Math.min(palShown.length-1,palSel+1);drawPal()}
  else if(ev.key==="ArrowUp"){ev.preventDefault();palSel=Math.max(0,palSel-1);drawPal()}
  else if(ev.key==="Enter"){ev.preventDefault();runPal(palSel)}
});
palList.addEventListener("click",ev=>{const li=ev.target.closest("li[data-n]"); if(li) runPal(+li.dataset.n)});
pal.addEventListener("click",ev=>{ if(ev.target===pal) pal.close(); });
addEventListener("keydown",ev=>{
  const typing=/^(input|textarea|select)$/i.test(document.activeElement?.tagName||"");
  if((ev.ctrlKey||ev.metaKey)&&ev.key.toLowerCase()==="k"){ev.preventDefault();openPal()}
  else if(ev.key==="/"&&!typing&&!pal.open&&!dlg.open){ev.preventDefault();openPal()}
});

drawTL();

/* the tally counts up once */
const tio = new IntersectionObserver((entries)=>{
  entries.forEach(en=>{
    if(!en.isIntersecting) return; tio.unobserve(en.target);
    const n=+en.target.dataset.n;
    if(reduce){ en.target.textContent=n; return; }
    const t0=performance.now(), dur=1100;
    const step=t=>{ const p=Math.min(1,(t-t0)/dur), e=1-Math.pow(1-p,3); en.target.textContent=Math.round(n*e); if(p<1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  });
},{threshold:.6});
document.querySelectorAll(".tally b").forEach(b=>tio.observe(b));

// Hinglish: offline fallback ke liye same-origin service worker register karo
if ("serviceWorker" in navigator && !window.__swReg) { window.__swReg = navigator.serviceWorker.register("/sw.js"); }

/* Hinglish: email address click se pehle JS me judta hai, taaki scraper ko HTML me na mile */
(function(){
  const m=document.getElementById("mail");
  if(!m)return;
  m.href="mailto:"+m.dataset.u+String.fromCharCode(64)+m.dataset.d;
  m.hidden=false;
})();
