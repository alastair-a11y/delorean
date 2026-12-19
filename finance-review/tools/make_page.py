import re,sys
s=open('pf_shell.html').read()
def rep(old,new,count=1):
    global s
    assert s.count(old)>=1, old[:80]
    s=s.replace(old,new,count)

rep('<html lang="en">','<html lang="en" data-theme="dark">')
rep('<title>The Refinery Group &middot; FY27 Group Review &middot; November 2','<title>The Refinery &middot; FY27 money check &middot; November 2')
GOLD='''<style>
/* ---- The Refinery: black and gold (layout by Performance Factory) ---- */
:root,:root[data-theme="dark"]{
  --brand:#D4AF37;--brand-ink:#E9C95A;--grey:#1A1A1D;
  --surface:#0B0B0C;--surface-2:#141416;--surface-3:#1F1F23;
  --ink:#F4EFE3;--ink-2:#C9C2B0;--ink-3:#958E7C;
  --s1:#D4AF37;--s2:#E8954A;--s3:#62C49E;--s4:#B99CE0;--s5:#8FA6C0;--s6:#E07CA0;
  --grid:#26262A;--axis:#3A3A40;--warn:#E8954A;--bad:#F07C6E;--good:#62C49E;--rule:#2A2A2F;
  --pri:#6B6250;--fc:#D4AF37;--bud:#62C49E;
  --tbl-item:#0F0F11;--tbl-sub:#161618;--tbl-band:#1F1F23;--tbl-rule:#2A2A2F;
  --tbl-navy:#E9C95A;--tbl-ink:#F4EFE3;--tbl-grey:#958E7C;--tbl-neg:#F07C6E;
  --arpaid:#62C49E;--arout:#F07C6E;--arline:#E8954A;--arred:#F07C6E;--artot:#1F1F23;--arplate:#0B0B0C;--arplateb:#3A3A40;
  color-scheme:dark}
header,:root[data-theme="dark"] header{background:#000;border-bottom:2px solid #D4AF37}
th,:root[data-theme="dark"] th,.srct th,:root[data-theme="dark"] .srct th{background:#1F1F23;color:#E9C95A}
.snum,:root[data-theme="dark"] .snum{color:#0B0B0C}
.chip.on,:root[data-theme="dark"] .chip.on{color:#0B0B0C}
.toggle{display:none}
.eyebrow{color:#D4AF37}.sub{color:#C9C2B0}.meta{color:#958E7C}
h1{color:#F4EFE3}
.logo{display:block;height:54px;width:auto;margin:0 0 22px}
.hbtns{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.hbtn{display:inline-flex;align-items:center;gap:8px;background:#D4AF37;color:#0B0B0C;font-weight:800;font-size:14px;
  text-decoration:none;padding:10px 16px;border-radius:8px}
.hbtn.ghost{background:transparent;color:#E9C95A;border:1px solid #6B5A22}
.hbtn:hover{filter:brightness(1.08)}
.sim{display:grid;grid-template-columns:1.1fr 1fr;gap:22px;align-items:start}
.sim label{display:block;font-size:13px;font-weight:700;color:var(--ink-2);margin:14px 0 6px}
.sim label b{float:right;color:var(--brand-ink);font-size:15px}
.sim input[type=range]{width:100%;accent-color:#D4AF37;height:28px}
.sim .pres{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}
.sim .out{background:var(--surface-3);border-radius:10px;padding:18px 20px}
.sim .big{font-size:36px;font-weight:800;letter-spacing:-.02em;line-height:1.1}
.sim .ln{display:flex;justify-content:space-between;gap:10px;font-size:13.5px;color:var(--ink-2);padding:6px 0;border-bottom:1px solid var(--rule)}
.sim .ln b{color:var(--ink);font-variant-numeric:tabular-nums}
.plain{font-size:14px;color:var(--ink);margin:12px 0 0}
@media(max-width:900px){.sim{grid-template-columns:1fr}.logo{height:42px}}
</style></head>'''
rep('</style></head>','</style>'+GOLD)

# header
old=s[s.index('<header>'):s.index('</header>')]
new='''<header>
 <div class="hin">
  <img class="logo" src="logo.png" alt="The Refinery">
  <p class="eyebrow">Confidential &nbsp;·&nbsp; The Refinery Group, Cape Town and Johannesburg</p>
  <h1>FY27 money check</h1>
  <p class="sub">Where the group has come from, what was budgeted, and where FY27 lands. Play with the sliders in section 4 to see how the year ends.</p>
  <div class="meta">
   <span>Group: CPT and JHB consolidated</span>
   <span>Year end 31 March</span>
   <span>Actuals to 30 November 2026</span>
   <span id="m-bank">Bank from Xero</span>
   <span>Debtors at 9 December 2026</span>
   <span>ZAR</span>
  </div>
  <div class="hbtns">
   <a class="hbtn" href="jobs.html">Incoming jobs &rarr;</a>
   <a class="hbtn ghost" href="#sim">Year-end sliders</a>
   <a class="hbtn ghost" href="#projects">Potential projects</a>
   <a class="hbtn ghost" href="#people">Salaries and headcount</a>
  </div>
 </div>
'''
s=s.replace(old,new)

# sliders at the top of section 4
rep(''' <h2 class="stog"><span class="snum">4</span>Where FY27 ends<span class="scar">&#9662;</span></h2>
 <div class="sbody">''',''' <h2 class="stog"><span class="snum">4</span>Where FY27 ends<span class="scar">&#9662;</span></h2>
 <div class="sbody">
  <figure id="sim" style="margin-bottom:26px">
   <p class="fig-t">Try it yourself: December to March</p>
   <p class="fig-s">Move the sliders. Costs start from the budget for those four months, R<span id="s-costm"></span> a month.</p>
   <div class="sim">
    <div>
     <label>Money in each month <b id="s-revv"></b></label>
     <input type="range" id="s-rev" min="0" max="8000000" step="50000">
     <div class="pres" id="s-pres"></div>
     <label>Costs <b id="s-cutv"></b></label>
     <input type="range" id="s-cut" min="-30" max="20" step="1" value="0">
     <div class="pres">
      <button class="chip" data-cut="0">Budget costs</button>
      <button class="chip" data-cut="-10">Cut 10%</button>
      <button class="chip" data-cut="-20">Cut 20%</button>
     </div>
    </div>
    <div class="out">
     <div style="font-size:12px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--ink-3)">FY27 ends at</div>
     <div class="big" id="s-np"></div>
     <div style="margin-top:12px">
      <div class="ln"><span>Already lost, April to November</span><b id="s-ytd"></b></div>
      <div class="ln"><span>December to March, money in</span><b id="s-in"></b></div>
      <div class="ln"><span>December to March, costs</span><b id="s-out"></b></div>
      <div class="ln"><span>Against the budget of <span id="s-bud"></span></span><b id="s-vb"></b></div>
     </div>
     <p class="plain" id="s-say"></p>
    </div>
   </div>
  </figure>''')

# salaries section after section 7
rep('''

<footer>''','''
<hr>
<section class="sec" data-open="true" id="projects">
 <h2 class="stog"><span class="snum">8</span>Potential projects<span class="scar">&#9662;</span></h2>
 <div class="sbody">
  <p class="lede" id="pp-lede"></p>
  <div class="kpi4" id="pp-tiles" style="margin-top:0;margin-bottom:22px"></div>
  <figure>
   <p class="fig-t">Every job on the lead list, biggest first</p>
   <p class="fig-s">Gold is marked In, grey is still being bid. To play with how likely each one is, open the <a href="jobs.html" style="color:var(--brand-ink)">incoming jobs page</a>.</p>
   <div class="chips" id="pp-f" style="margin-bottom:14px">
    <button class="chip on" data-v="all">All</button><button class="chip" data-v="In">In</button><button class="chip" data-v="Bidding">Bidding</button>
   </div>
   <div id="pp-list"></div>
  </figure>
 </div>
</section>
<hr>
<section class="sec" data-open="true" id="people">
 <h2 class="stog"><span class="snum">9</span>Salaries and headcount<span class="scar">&#9662;</span></h2>
 <div class="sbody">
  <p class="lede" id="p-lede"></p>
  <figure>
   <p class="fig-t">Salary budget each month, FY27</p>
   <p class="fig-s">From the Salaries Budget tab. Team totals only, no names.</p>
   <div id="c-sal"></div>
  </figure>
  <figure style="margin-top:26px">
   <p class="fig-t">People by team</p>
   <div id="t-heads"></div>
  </figure>
 </div>
</section>

<footer>''')
rep('Prepared by Performance Factory, 9 December 2026. Draft for internal review.','Layout by Performance Factory. Numbers from Xero and the budget sheet; refreshed <span id="f-ref"></span>.')

# theme: always dark
rep("let explicit=false;","let explicit=true;")
rep("if(mq.matches) document.documentElement.setAttribute('data-theme','dark');","document.documentElement.setAttribute('data-theme','dark');")

JS=r'''
/* ================= sliders: Dec to Mar ================= */
(function(){
  const sc=YE.sc, costM=YE.costM, rem=YE.nrem, oiRem=sc[0].rem.oi;
  const rev=document.getElementById('s-rev'), cut=document.getElementById('s-cut');
  const set=(id,v)=>{const e=document.getElementById(id); if(e) e.innerHTML=v;};
  set('s-costm',grp(costM));
  let jobsM=null;
  try{const j=JSON.parse(localStorage.getItem('refinery-jobs-total')||'null'); if(j&&j.decMar!=null) jobsM=j.decMar/rem;}catch(e){}
  const pres=[...sc.map(x=>({lab:x.labS,v:x.revm}))];
  if(jobsM!==null) pres.push({lab:'My jobs page',v:jobsM});
  pres.push({lab:'Break even',v:YE.needFYm});
  const ph=document.getElementById('s-pres');
  ph.innerHTML=pres.map((p,i)=>'<button class="chip" data-i="'+i+'">'+p.lab+'</button>').join('');
  ph.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{rev.value=Math.round(pres[+b.dataset.i].v/50000)*50000;draw();}));
  document.querySelectorAll('[data-cut]').forEach(b=>b.addEventListener('click',()=>{cut.value=b.dataset.cut;draw();}));
  rev.value=Math.round(YE.sc.find(x=>x.k==='budget').revm/50000)*50000;
  function draw(){
    const r=+rev.value, c=+cut.value;
    const inn=r*rem+oiRem, out=YE.sc[0].rem.texp*(1+c/100), np=YE.ytdNp+inn-out;
    set('s-revv',fmtM2(r));
    set('s-cutv',c===0?'as budgeted':(c<0?'cut ':'up ')+Math.abs(c)+'%');
    const e=document.getElementById('s-np'); e.textContent=(np<0?'a loss of ':'a profit of ')+fmtM2(Math.abs(np)); e.style.color=np<0?'var(--bad)':'var(--good)';
    set('s-ytd',fmtM2(YE.ytdNp)); set('s-in',fmtM2(inn)); set('s-out',fmtM2(-out));
    set('s-bud',fmtM2(YE.budFY.np)); set('s-vb',(np-YE.budFY.np<0?'worse by ':'better by ')+fmtM2(Math.abs(np-YE.budFY.np)));
    const need=(out-oiRem-YE.ytdNp)/rem;
    set('s-say',np>=0?'At these settings the year ends in the black.':
      'To break even with these costs you need about <b>'+fmtM2(need)+'</b> coming in every month from December to March.');
    document.querySelectorAll('#s-pres .chip').forEach((b,i)=>b.classList.toggle('on',Math.abs(pres[i].v-r)<25001));
    document.querySelectorAll('[data-cut]').forEach(b=>b.classList.toggle('on',+b.dataset.cut===c));
  }
  rev.addEventListener('input',draw); cut.addEventListener('input',draw); draw();
})();


/* ================= 8. potential projects ================= */
(function(){
  const P=D.pipe||{}, J=(P.jobs||[]).filter(j=>j.v>0), by=P.byStatus||{};
  const set=(id,v)=>{const e=document.getElementById(id); if(e) e.innerHTML=v;};
  const sm=n=>((P.summary||[]).find(x=>x.n===n)||{}).v||0;
  const inv=(P.invoiced||[]).filter(x=>/invoice/i.test(x.n)).reduce((a,x)=>a+x.v,0);
  set('pp-lede','From the top of the Incoming Revenue tab'+(P.pulled?', read '+P.pulled:'')+'. <b>'+fmtM2(by.In||0)+'</b> of jobs are marked In and <b>'+fmtM2(by.Bidding||0)+'</b> is still being bid. '
    +'Breaking even this year needs about <b>'+fmtM2(YE.needFY)+'</b> from December to March, so the jobs marked In cover '+Math.round((by.In||0)/YE.needFY*100)+'% of that if they all land by March.');
  const tile=(k,v,c)=>'<div class="tile"><p class="k">'+k+'</p><div class="v">'+v+'</div><p class="c">'+c+'</p></div>';
  set('pp-tiles',tile('Marked In',fmtM2(by.In||0),J.filter(j=>j.st==='In').length+' jobs on the list')
    +tile('Being bid',fmtM2(by.Bidding||0),J.filter(j=>j.st==='Bidding').length+' jobs on the list')
    +tile('Lead list In',fmtM2(sm('In')),'the sheet\'s own total, wider than the job list')
    +tile('Invoices out',fmtM2(inv),'JHB, CT, approved and draft, per the sheet'));
  const mx=Math.max(...J.map(j=>j.v),1), ent={cpt:'CT',jhb:'JHB'};
  let F='all';
  function draw(){
    const grpd=['In','Bidding'].filter(s=>F==='all'||F===s);
    set('pp-list',grpd.map(st=>{const rows=J.filter(j=>j.st===st).sort((a,b)=>b.v-a.v);
      return '<div class="pp-t"><span>'+(st==='In'?'Marked In':'Being bid')+'</span><span>'+fmtM2(rows.reduce((a,j)=>a+j.v,0))+'</span></div>'+
        rows.map(j=>'<div class="pp"><div class="nm">'+j.job.replace(/[&<>]/g,'')+(j.e?'<small>'+ent[j.e]+'</small>':'')+'</div>'+
          '<div class="tr"><i style="width:'+(j.v/mx*100).toFixed(1)+'%;background:'+(st==='In'?'var(--brand)':'var(--pri)')+'"></i></div>'+
          '<div class="am">'+fmtR(j.v)+'</div></div>').join('');}).join(''));
    document.querySelectorAll('#pp-f .chip').forEach(b=>b.classList.toggle('on',b.dataset.v===F));
  }
  document.querySelectorAll('#pp-f .chip').forEach(b=>b.addEventListener('click',()=>{F=b.dataset.v;draw();}));
  draw();
})();

/* ================= 9. salaries ================= */
CHARTS.push(function(){
  const S=D.sal; if(!S) return;
  const host=document.getElementById('c-sal'); if(!host) return;
  const ms=['2026-04','2026-05','2026-06','2026-07','2026-08','2026-09','2026-10','2026-11','2026-12','2027-01','2027-02','2027-03'];
  const lab=m=>['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][+m.slice(5)-1]+" '"+m.slice(2,4);
  const teams=Object.keys(S.teams);
  const tot=ms.map(m=>teams.reduce((a,t)=>a+(S.teams[t][m]||0),0));
  const fee=ms.map(m=>(S.fee||{})[m]||0);
  const W=760,H=260,PL=56,PR=10,PT=24,PB=34;
  const s=svg(host,W,H); s.classList.add('hoverable');
  const mx=Math.max(...tot.map((v,i)=>v+fee[i]))*1.12;
  const bt=ticks(0,mx,4);
  const Y=v=>PT+(H-PT-PB)*(1-v/bt.hi);
  bt.vals.forEach(v=>{s.appendChild(E('line',{x1:PL,y1:Y(v),x2:W-PR,y2:Y(v),class:'gl'}));txt(s,PL-8,Y(v)+4,fmtM(v),'tl','end');});
  const gw=(W-PL-PR)/ms.length, bw=gw*.62;
  ms.forEach((m,i)=>{
    const x=PL+i*gw+(gw-bw)/2, past=m<='2026-11';
    const r1=E('rect',{x:x,y:Y(tot[i]),width:bw,height:Y(0)-Y(tot[i]),rx:2,fill:col(past?'--s1':'--pri'),class:'bar'}); s.appendChild(r1);
    if(fee[i]){const r2=E('rect',{x:x,y:Y(tot[i]+fee[i]),width:bw,height:Y(0)-Y(fee[i]),rx:2,fill:col('--s5'),class:'bar'}); s.appendChild(r2);
      hook(r2,'<b>'+lab(m)+'</b><br>A/Game management fee '+fmtR(fee[i]));}
    hook(r1,'<b>'+lab(m)+'</b><br>Salaries budget '+fmtR(tot[i])+(fee[i]?'<br>plus management fee '+fmtR(fee[i]):''));
    txt(s,PL+i*gw+gw/2,H-14,lab(m),'tl','middle');
  });
  const heads=S.heads, hT=m=>Object.values(heads).reduce((a,h)=>a+(h[m]||0),0);
  const apr=tot[0], dec=tot[8], nov=S.nov||{};
  const set=(id,v)=>{const e=document.getElementById(id); if(e) e.innerHTML=v;};
  set('p-lede','The salary bill was budgeted at <b>'+fmtM2(apr)+'</b> a month in April and <b>'+fmtM2(dec)+'</b> by December, down '+Math.round((1-dec/apr)*100)+'%. '
    +'Headcount went from <b>'+hT('2026-04')+'</b> to <b>'+hT('2026-12')+'</b>. '
    +(nov['Total Ctc']?'November actually cost <b>'+fmtM2(nov['Total Ctc'])+'</b>. ':'')
    +'On top of that the A/Game management fee is <b>'+fmtM2(fee[0])+'</b> a month (the blue-grey top of each bar).');
  table(document.getElementById('t-heads'),['Team','People in April','People in December','Change','November cost'],
    Object.keys(heads).map(t=>{const a=heads[t]['2026-04']||0,d=heads[t]['2026-12']||0;
      return [t,a,d,(d-a>0?'+':'')+(d-a||'–'),nov[t]!=null?fmtT(nov[t]):'—'];})
    .concat([['<b>Total</b>','<b>'+hT('2026-04')+'</b>','<b>'+hT('2026-12')+'</b>','<b>'+(hT('2026-12')-hT('2026-04'))+'</b>','<b>'+(nov['Total Ctc']?fmtT(nov['Total Ctc']):'—')+'</b>']]));
});
(function(){const e=document.getElementById('m-bank'); if(e) e.textContent='Bank at '+D.cash.closeD+' (Xero)';
  const f=document.getElementById('f-ref'); if(f) f.textContent=D.refreshed||'';})();
'''
rep("/* ================= render + theme ================= */", JS+"\n/* ================= render + theme ================= */")
open('/home/user/delorean/finance-review/index.html','w').write(s)
print('ok',len(s))
