// Refinery money check. Reads data.json (Xero) and jobs.json (budget sheet).
// To refresh: replace those two files; nothing in here needs to change.
{
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const R=(v,dp)=>{const a=Math.abs(v),s=v<0?'-':'';if(a>=1e6)return s+'R'+(a/1e6).toFixed(dp??(a>=1e7?1:2))+'m';if(a>=1e3)return s+'R'+Math.round(a/1e3)+'k';return s+'R'+Math.round(a)};
const P=(a,b)=>b?Math.round((a-b)/Math.abs(b)*100):0;
const MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const MF=['January','February','March','April','May','June','July','August','September','October','November','December'];
const KS=['inc','cos','exp','oi','np'];
const sum=(a,k)=>a.reduce((s,x)=>s+(k?x[k]:x),0);
const out=m=>m.cos+m.exp;
const pd=s=>{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d)};
const dm=d=>d.getDate()+' '+MN[d.getMonth()];
const addD=(d,n)=>new Date(d.getFullYear(),d.getMonth(),d.getDate()+n);
const mkey=(y,m)=>`${y}-${String(m).padStart(2,'0')}`;
const addM=(k,n)=>{const [y,m]=k.split('-').map(Number);const t=y*12+m-1+n;return mkey(Math.floor(t/12),t%12+1)};
const mlab=k=>{const [y,m]=k.split('-').map(Number);return MN[m-1]+" '"+String(y).slice(2)};
const store={get(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};

let RAW,JOBS,asof,days,C,J,G,ENT;
let E,ek='group',view='dash',fy27,fy26,n,ly,Y,L,F26,rest,lastC,marC,late,lateT,debT,icY,icL;
const T=a=>{const o={};KS.forEach(k=>o[k]=sum(a,k));return o};
const fyM=['Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec','Jan','Feb','Mar'];
let mv='in',msel=7,hv='in',flt='late',wsel=-1;

function build(){
 asof=pd(RAW.asof);days=i=>Math.round((asof-pd(i.due))/864e5);
 C=RAW.E.cpt;J=RAW.E.jhb;
 const mergeN=(a,b)=>{const o={};[...a,...b].forEach(r=>{o[r.n]=o[r.n]||{n:r.n,y:0,p:0};o[r.n].y+=r.y;o[r.n].p+=r.p});return Object.values(o)};
 const dsv=(a,b)=>{const o={};[...a,...b].forEach(([n,y,p])=>{o[n]=o[n]||[n,0,0];o[n][1]+=y;o[n][2]+=p});return Object.values(o)};
 const dec={};KS.forEach(k=>dec[k]=C.dec[k]+J.dec[k]);dec.ly={};KS.forEach(k=>dec.ly[k]=C.dec.ly[k]+J.dec.ly[k]);
 dec.inc-=RAW.decIC.ty;dec.exp-=RAW.decIC.ty;dec.ly.inc-=RAW.decIC.ly;dec.ly.exp-=RAW.decIC.ly;dec.svc=dsv(C.dec.svc,J.dec.svc);
 G={name:'The group',long:'The Refinery group (Cape Town and Johannesburg together)',
  M:C.M.map((m,i)=>{const j=J.M[i],ic=RAW.icm[m.m]||0,o={m:m.m};KS.forEach(k=>o[k]=m[k]+j[k]);o.inc-=ic;o.exp-=ic;return o}),
  Q:C.Q.map((q,i)=>{const j=J.Q[i],o={q:q.q};KS.forEach(k=>o[k]=q[k]+j[k]);return o}),
  C:C.C.map((c,i)=>({d:c.d,cash:c.cash+J.C[i].cash,ar:c.ar+J.C[i].ar,ap:c.ap+J.C[i].ap})),
  svc:mergeN(C.svc,J.svc),oiRows:mergeN(C.oiRows,J.oiRows),cost:mergeN(C.cost,J.cost),oiRun:C.oiRun+J.oiRun,
  inv:[...C.inv,...J.inv],top:[...C.top,...J.top].sort((a,b)=>b.v-a.v),topNote:'Outside clients only, both companies. Cape Town billing Johannesburg work isn\'t counted.',
  ap:{total:C.ap.total+J.ap.total,late:C.ap.late+J.ap.late,who:'Cape Town owes The Foundry R538k (not due until October 2027). Johannesburg owes MediaCloud R25k, which is late'},
  dec,wk:{cash:C.wk.cash.map((v,i)=>v+J.wk.cash[i]),notes:RAW.groupWkNotes}};
 const icq={...RAW.icq};C.M.forEach(m=>{const y=+m.m.slice(0,4),mo=+m.m.slice(5);const fy=(mo>=4?y+1:y)-2000,q=mo>=4?Math.floor((mo-4)/3)+1:4;const key=`FY${fy} Q${q}`;icq[key]=(icq[key]||0)+(RAW.icm[m.m]||0)});
 G.Q.forEach(q=>{const ic=icq[q.q.replace('*','')]||0;q.inc-=ic;q.exp-=ic});
 ENT={group:G,cpt:C,jhb:J};
 jobsInit();
}

function setEnt(k){
 ek=ENT[k]?k:'group';E=ENT[ek];
 ['group','cpt','jhb'].forEach(j=>$('e-'+j).setAttribute('aria-pressed',j===ek));
 fy27=E.M.filter(m=>m.m>='2026-04');fy26=E.M.filter(m=>m.m<'2026-04');n=fy27.length;ly=fy26.slice(0,n);
 Y=T(fy27);L=T(ly);F26=T(fy26);rest=T(fy26.slice(n));
 lastC=E.C[E.C.length-1];marC=E.C.find(c=>c.d==='2026-03-31');
 late=E.inv.filter(i=>days(i)>0);lateT=sum(late,'amt');debT=sum(E.inv,'amt');
 icY=fy27.reduce((s,m)=>s+(RAW.icm[m.m]||0),0);icL=ly.reduce((s,m)=>s+(RAW.icm[m.m]||0),0);
 msel=n-1;wsel=-1;
 render();
}
function route(){
 const h=location.hash.slice(1);
 if(h.startsWith('jobs')){view='jobs';setEnt(h.split('-')[1]||'group')}
 else if(ENT[h]){view='dash';setEnt(h)}
 else if(!E){view='dash';setEnt('group')}
}
function render(){
 $('dash').hidden=view!=='dash';$('jobsv').hidden=view!=='jobs';
 $('brandsub').textContent=view==='jobs'?'Incoming jobs':'Money check';
 $('tojobs').href='#jobs'+(ek==='group'?'':'-'+ek);$('backdash').href='#'+ek;
 if(view==='jobs'){jobsHeader();jobsAll();return}
 renderAll();
}

function renderAll(){
 const nm=E.name, who=ek==='group'?'Cape Town and Johannesburg together':E.long;
 $('pulled').textContent=dm(pd(RAW.pulled))+' '+RAW.pulled.slice(0,4);
 $('who').textContent=`${who} · FY27 runs April 2026 to March 2027 · Xero to ${dm(asof)}`;
 $('verdict').textContent=Y.np<0?`${nm} is ${R(-Y.np)} in the red after ${n} months of FY27.`:`${nm} is ${R(Y.np)} in profit after ${n} months of FY27.`;
 const oneOff=(E.oiRows.find(r=>r.n==='Insurance payout')||{y:0}).y;
 const f=forecast();
 $('verdictsub').textContent=`Same point last year it was ${L.np<0?R(-L.np)+' down':R(L.np)+' up'}. Money in is down ${-P(Y.inc,L.inc)}% on last year.${oneOff>2e5?` And that's after a ${R(oneOff)} insurance payout.`:''} Cash is ${R(lastC.cash)} today; the forecast's lowest point is ${R(f.low.bal)} in the week to ${dm(f.low.end)}.`;
 const tiles=[
  ['Money in, Apr to Nov',R(Y.inc),`<b>${P(Y.inc,L.inc)}%</b> on last year (${R(L.inc)})`],
  ['Profit or loss, Apr to Nov',R(Y.np),`Last year at this point: <b>${R(L.np)}</b>`],
  ['Cash in the bank today',R(lastC.cash),`Lowest in next 13 weeks: <b>${R(f.low.bal)}</b>`],
  ['Clients owe us',R(debT),`<b>${R(lateT)}</b> of it is late (${Math.round(lateT/debT*100)}%)`]];
 $('tiles').innerHTML=tiles.map(t=>`<div class="tile"><p class="k">${t[0]}</p><div class="v">${t[1]}</div><p class="c">${t[2]}</p></div>`).join('');
 checks();decDraw();fcDraw();wtDraw();mdraw();hdraw();incomeCost();pset();cash();idraw();clients();
}

// ---- quick check
const cosr=()=>Y.cos/Y.inc, opx=()=>Y.exp/n, left=()=>12-n;
const need=cut=>(-Y.np/left()+opx()*(1-cut/100)-E.oiRun)/(1-cosr());
function checks(){
 const svcS=E.svc.filter(s=>s.p>300000&&!/unsplit|Interest/.test(s.n));
 const worst=[...svcS].sort((a,b)=>(b.p-b.y)-(a.p-a.y))[0];
 const best=[...svcS].sort((a,b)=>P(b.y,b.p)-P(a.y,a.p))[0];
 const byC={};E.inv.forEach(i=>{byC[i.c]=(byC[i.c]||0)+i.amt});
 const bigC=Object.entries(byC).sort((a,b)=>b[1]-a[1])[0];
 const lossM=fy27.filter(m=>m.np<0).length;
 const people=E.cost.find(c=>c.n.startsWith('Staff'));
 const ins=(E.oiRows.find(r=>r.n==='Insurance payout')||{y:0}).y;
 const f=forecast();
 const c=[];
 c.push([f.low.bal<0?'r':(f.low.bal<f.run*.5||f.lowX.bal<0)?'a':'g',f.low.bal<0?`Cash runs out by ${dm(f.low.end)}`:'Cash over the next 13 weeks',`Lowest point ${R(f.low.bal)} in the week to ${dm(f.low.end)}, counting invoices due and the expected jobs you've set. Without the jobs it would be ${R(f.lowX.bal)}.`]);
 const dd=E.dec;c.push([P(dd.inc,dd.ly.inc)<-40?'r':P(dd.inc,dd.ly.inc)<0?'a':'g','December is slow so far',`${R(dd.inc)} invoiced in the first 19 days against ${R(dd.ly.inc)} in the same days last year (${P(dd.inc,dd.ly.inc)}%).`]);
 c.push([P(Y.inc,L.inc)<-15?'r':P(Y.inc,L.inc)<0?'a':'g',P(Y.inc,L.inc)<0?'Money in is down':'Money in is up',`${R(Y.inc)} so far against ${R(L.inc)} last year.${worst&&worst.p>worst.y?` ${worst.n} is the biggest drop: ${R(worst.y)}, down from ${R(worst.p)}.`:''}`]);
 c.push([lossM>n/2?'r':lossM?'a':'g',`${lossM} of ${n} months lost money`,`Running costs are about ${R(opx())} a month before job costs. ${n-lossM===1?'Only one month':'Only '+(n-lossM)+' months'} covered them.`]);
 if(ek!=='cpt')c.push(['g','Johannesburg\'s December cash drop is explained',`Of the ${R(J.C[9].cash-J.C[10].cash)} that left Johannesburg's bank, R1.5m paid down its loan from Cape Town. That money stayed in the group. Details under "Where the cash went".`]);
 c.push([lateT>debT*.5?'r':'a','Late payers',`${R(lateT)} is past due. ${bigC[0]} owes the most: ${R(bigC[1])}, ${Math.round(bigC[1]/debT*100)}% of everything owed.`]);
 if(ins>2e5)c.push(['a','One-off money is flattering this',`${R(ins)} of insurance payouts came in this year. Without them the loss would be ${R(-(Y.np-ins))}.`]);
 if(ek==='jhb')c.push(['a',`${Math.round(icY/Y.inc*100)}% of JHB's sales come from Cape Town`,`${R(icY)} of Johannesburg's ${R(Y.inc)} was billed to Cape Town. Outside clients brought in just ${R(Y.inc-icY)}.`]);
 if(ek==='group')c.push(['r','Both companies are losing money',`Cape Town: ${R(sum(C.M.filter(m=>m.m>='2026-04'),'np'))}. Johannesburg: ${R(sum(J.M.filter(m=>m.m>='2026-04'),'np'))}. Johannesburg is losing more, on far smaller sales.`]);
 if(out(L)>out(Y))c.push(['g','Costs have come down',`Spending is ${R(out(L)-out(Y))} lower than last year${people&&people.y<people.p?`, mostly people (down ${-P(people.y,people.p)}%)`:''}.`]);
 else c.push(['r','Costs have gone up',`Spending is ${R(out(Y)-out(L))} higher than last year while money in fell.`]);
 if(best&&best.y>best.p)c.push(['g',`${best.n} is growing`,`${R(best.y)} this year against ${R(best.p)} last year, up ${P(best.y,best.p)}%.`]);
 c.push(['a','What break-even needs',`To finish FY27 at break-even, ${ek==='group'?'the group':E.name} needs about ${R(need(0))} a month from December to March. Your incoming jobs, as set, give ${R(jobsFY()/left())} a month.`]);
 $('checks').innerHTML=c.map(c=>`<li><span class="dot ${c[0]}" role="img" aria-label="${{g:'Good',a:'Watch',r:'Act'}[c[0]]}"></span><div><b>${esc(c[1])}</b><span>${esc(c[2])}</span></div></li>`).join('');
}

// ---- generic bar chart
function nice(x){const p=10**Math.floor(Math.log10(x||1)),f=x/p;return(f<=1?1:f<=2?2:f<=2.5?2.5:f<=5?5:10)*p}
function bars(svg,{labels,series,fmt=R,sel=-1,onPick,ticks=4}){
 const W=svg.clientWidth||600,H=+svg.getAttribute('height'),pl=50,pr=4,pt=18,pb=34;
 const all=series.flatMap(s=>s.vals).filter(v=>v!=null);
 let mx=Math.max(0,...all),mn=Math.min(0,...all);
 const step=nice((mx-mn)/ticks||1);mx=Math.ceil(mx/step)*step;mn=Math.floor(mn/step)*step;if(mx===mn)mx=mn+step;
 const y=v=>pt+(mx-v)/(mx-mn)*(H-pt-pb);
 const gw=(W-pl-pr)/labels.length,bw=Math.min(34,(gw*.78)/series.length);
 let s='';
 for(let v=mn;v<=mx+1;v+=step)s+=`<line x1="${pl}" x2="${W-pr}" y1="${y(v)}" y2="${y(v)}" stroke="${v===0?'var(--ink3)':'var(--grid)'}"/><text x="${pl-6}" y="${y(v)+4}" text-anchor="end">${fmt(v,0)}</text>`;
 const showL=gw*.78/series.length>28, every=Math.ceil(40/gw);
 labels.forEach((l,i)=>{
  const gx=pl+i*gw+(gw-bw*series.length)/2;
  let g=`<g class="hit${i===sel?' sel':''}" data-i="${i}"><rect x="${pl+i*gw}" y="${pt}" width="${gw}" height="${H-pt-pb}" fill="${i===sel?'var(--bg3)':'transparent'}"/>`;
  series.forEach((se,k)=>{const v=se.vals[i];if(v==null)return;const c=typeof se.color==='function'?se.color(v,i):se.color;
   const y0=y(Math.max(v,0)),h=Math.max(1,Math.abs(y(v)-y(0)));
   g+=`<rect x="${gx+k*bw+1}" y="${y0}" width="${bw-2}" height="${h}" rx="2" fill="${c}"/>`;
   if(showL&&se.lab!==false)g+=`<text class="lab" x="${gx+k*bw+bw/2}" y="${v<0?y(v)+13:y0-5}" text-anchor="middle">${fmt(v,1).replace('R','')}</text>`});
  if(i%every===0)g+=`<text x="${pl+i*gw+gw/2}" y="${H-pb+18}" text-anchor="middle">${esc(l)}</text>`;
  s+=g+'</g>'});
 svg.innerHTML=s;
 svg.querySelectorAll('.hit').forEach(g=>g.onclick=()=>onPick&&onPick(+g.dataset.i));
}
function rows(el,list,simple){
 const mx=Math.max(1,...list.flatMap(r=>[r.y,r.p]));
 el.innerHTML=list.map(r=>{const c=r.p>0&&r.p>=r.y*.05?P(r.y,r.p):null;const cls=c==null?'flat':c>2?'up':c<-2?'down':'flat';
  return`<div class="row"><div class="n">${esc(r.n)}</div><div class="bars"><div class="bar" style="width:${Math.max(0,r.y)/mx*100}%"></div>${simple?'':`<div class="bar p" style="width:${Math.max(0,r.p)/mx*100}%"></div>`}<div class="v"><b>${R(r.y)}</b>${simple?'':` this year · ${R(r.p)} last year`}</div></div><div class="ch ${cls}">${simple?'':c==null?(r.y?'new':'n/a'):(c>0?'+':'')+c+'%'}</div></div>`}).join('');
}

// ---- December so far
function decDraw(){
 const d=E.dec,lyDec=E.M.find(m=>m.m==='2025-12'),dl=asof.getDate();
 const gap=lyDec.inc-d.inc,dleft=31-dl;
 $('dech').textContent=`December so far: ${R(d.inc)} invoiced, ${P(d.inc,d.ly.inc)}% on last year`;
 $('declede').innerHTML=`The first ${dl} days of December, straight from Xero. <b>Look at money in, not profit:</b> salaries, rent and management fees are only booked at month end, so December's profit looks far better than it will.`;
 $('decstats').innerHTML=[
  ['Invoiced 1 to '+dl+' December',R(d.inc),`Same days last year: <b>${R(d.ly.inc)}</b>`],
  ['All of last December',R(lyDec.inc),`To match it, ${R(Math.max(0,gap))} more in the last ${dleft} days`],
  ['Run rate this month',R(d.inc/dl*31),`If the pace holds. This year's monthly average is ${R(Y.inc/n)}`]
 ].map(s=>`<div class="stat"><p class="k">${s[0]}</p><div class="v">${s[1]}</div><p class="c">${s[2]}</p></div>`).join('');
 rows($('decsvc'),d.svc.map(([n,y,p])=>({n,y,p})).filter(r=>r.y||r.p).sort((a,b)=>b.y-a.y));
 $('decnote').textContent=ek==='jhb'?'No invoices to Cape Town yet this December; the monthly machine rental goes out on the 25th.':ek==='group'?`Last year's figure has the R931k Johannesburg billed Cape Town on 8 December 2025 taken out. Nothing has been billed between the companies yet this December.`:'';
}

// ---- 13-week forecast
function costBase(){
 const nonCash=E.cost.filter(c=>/Depreciation|Currency/.test(c.n)).reduce((s,c)=>s+c.y,0);
 const run=(Y.cos+Y.exp-nonCash)/n;
 const staff=(E.cost.find(c=>c.n.startsWith('Staff'))||{y:0}).y;
 const cashCosts=E.cost.filter(c=>!/Depreciation|Currency/.test(c.n)).reduce((s,c)=>s+c.y,0);
 return{run,staff:Math.min(.9,staff/cashCosts)};
}
function forecast(opts={}){
 const lateOn=opts.late??$('fc-late').checked,jobsOn=opts.jobs??$('fc-jobs').checked,cut=opts.cut??+$('fc-cut').value;
 const st=pd(RAW.fc.start),N=RAW.fc.weeks,b=costBase(),run=b.run*(1-cut/100);
 const W=[...Array(N)].map((_,i)=>({start:addD(st,7*i),end:addD(st,7*i+6),inX:0,inJ:0,out:0}));
 const wi=d=>{const i=Math.floor((d-st)/(7*864e5));return i>=0&&i<N?i:-1};
 E.inv.forEach(v=>{const d=pd(v.due);if(days(v)>0){if(lateOn)for(let k=0;k<4;k++)W[k].inX+=v.amt/4}else{const i=wi(d);if(i>=0)W[i].inX+=v.amt}});
 RAW.fc.recurring.filter(r=>ek==='group'?!r.ic:r.e===ek).forEach(r=>r.d.forEach(x=>{const i=wi(pd(x));if(i>=0)W[i].inX+=r.amt}));
 const jm=jobsMonthly(ek);
 // a month's job money is spread evenly over the days left in that month
 Object.entries(jm).forEach(([k,a])=>{const [y,m]=k.split('-').map(Number);let d0=new Date(y,m-1,1);const d1=new Date(y,m,0);if(d0<st)d0=st;const nd=Math.round((d1-d0)/864e5)+1;if(nd<1)return;for(let d=d0;d<=d1;d=addD(d,1)){const i=wi(d);if(i>=0)W[i].inJ+=a/nd}});
 W.forEach(w=>{w.out=run*(1-b.staff)*12/52;for(let d=w.start;d<=w.end;d=addD(d,1))if(d.getDate()===25)w.out+=run*b.staff});
 let bx=lastC.cash,bj=lastC.cash;
 W.forEach(w=>{bx+=w.inX-w.out;bj+=w.inX+(jobsOn?w.inJ:0)-w.out;w.balX=bx;w.bal=bj});
 const low=W.reduce((a,w)=>w.bal<a.bal?w:a),lowXw=W.reduce((a,w)=>w.balX<a.balX?w:a);
 return{W,low,lowX:{bal:lowXw.balX,end:lowXw.end},run,b,jobsOn};
}
function fcDraw(){
 const f=forecast(),W=f.W,cut=+$('fc-cut').value;
 $('fc-cutv').textContent=cut+'%'+(cut?` (saves ${R(f.b.run*cut/100)} a month)`:'');
 $('fcrun').textContent=R(f.b.run)+' a month for '+(ek==='group'?'the group':E.name)+', '+Math.round(f.b.staff*100)+'% of it salaries';
 bars($('fcchart'),{labels:W.map(w=>dm(w.end)),series:[{vals:W.map(w=>w.balX),color:v=>v<0?'var(--bad)':'var(--last)',lab:false},...(f.jobsOn?[{vals:W.map(w=>w.bal),color:v=>v<0?'var(--bad)':'var(--gold)'}]:[])]});
 const end=W[W.length-1];
 $('fch').textContent=f.low.bal<0?`The next 13 weeks: cash runs out around ${dm(f.low.end)}`:`The next 13 weeks: cash bottoms out at ${R(f.low.bal)}`;
 $('fclede').innerHTML=`Starting from <b>${R(lastC.cash)}</b> today. Money in is every unpaid Xero invoice on its due date${$('fc-late').checked?' (late ones spread over the next four weeks)':''}, plus the jobs you've set on the <a href="#jobs${ek==='group'?'':'-'+ek}">incoming jobs page</a>, spread across each month. Money out is what ${ek==='group'?'the group':E.name} has been spending each month, with salaries on the 25th.`;
 $('fcnote').innerHTML=`<b>Lowest point: ${R(f.low.bal)} in the week to ${dm(f.low.end)}.</b> By ${dm(end.end)} cash would be ${R(f.jobsOn?end.bal:end.balX)}. Salaries of about ${R(f.run*f.b.staff)} go out in the weeks to ${W.filter(w=>{for(let d=w.start;d<=w.end;d=addD(d,1))if(d.getDate()===25)return 1}).map(w=>dm(w.end)).join(', ')}.${f.jobsOn?` Without the expected jobs the low would be ${R(f.lowX.bal)}.`:''}`;
 $('fctab').tBodies[0].innerHTML=W.map(w=>`<tr><td>${dm(w.end)}</td><td class="num">${R(w.inX)}</td><td class="num">${f.jobsOn?R(w.inJ):'off'}</td><td class="num">${R(w.out)}</td><td class="num"><b>${R(f.jobsOn?w.bal:w.balX)}</b></td></tr>`).join('');
 $('fchint').textContent=ek==='group'?'':'Only jobs you have tagged to this studio on the jobs page count here. Untagged jobs count in the whole-group view.';
}
['fc-late','fc-jobs'].forEach(id=>$(id).onchange=()=>renderAll());
$('fc-cut').oninput=()=>fcDraw();

// ---- where the cash went
function wtDraw(){
 const d=RAW.wkd.map(pd),c=E.wk.cash,ch=c.slice(1).map((v,i)=>v-c[i]);
 if(wsel<0)wsel=ch.reduce((b,v,i)=>Math.abs(v)>Math.abs(ch[b])?i:b,0);
 bars($('wtchart'),{labels:d.slice(1).map(dm),series:[{vals:ch,color:v=>v<0?'var(--bad)':'var(--good)'}],sel:wsel,onPick:i=>{wsel=i;wtDraw()}});
 const i=wsel,v=ch[i],note=E.wk.notes[i+1];
 $('wth').textContent=`Where the cash went: ${R(c[0])} at the end of October, ${R(c[c.length-1])} now`;
 $('wtnote').innerHTML=`<b>Week to ${dm(d[i+1])}: cash ${v<0?'down':'up'} ${R(Math.abs(v))}</b>, from ${R(c[i])} to ${R(c[i+1])}. ${note?esc(note):'Xero gives the balance but not the detail for this week; nothing unusual stands out in the bills or invoices.'}`;
}

// ---- monthly
function mdraw(){
 const t=fyM.map((_,i)=>fy27[i]||null);
 let series,key;
 if(mv==='in'){series=[{vals:fy26.map(m=>m.inc),color:'var(--last)',lab:false},{vals:t.map(m=>m&&m.inc),color:'var(--gold)'}];key=[['var(--last)','Last year (FY26)'],['var(--gold)','This year (FY27)']]}
 else if(mv==='pl'){series=[{vals:t.map(m=>m&&m.np),color:v=>v<0?'var(--bad)':'var(--good)'}];key=[['var(--good)','Profit'],['var(--bad)','Loss']]}
 else{series=[{vals:t.map(m=>m&&m.inc),color:'var(--gold)'},{vals:t.map(m=>m&&out(m)),color:'var(--out)'}];key=[['var(--gold)','Money in'],['var(--out)','Money out']]}
 $('mkey').innerHTML=key.map(k=>`<span><i style="background:${k[0]}"></i>${k[1]}</span>`).join('');
 bars($('mchart'),{labels:fyM,series,sel:msel,onPick:i=>{msel=i;mdraw()}});
 const m=fy27[msel],p=fy26[msel],mo=+(p.m.slice(5))-1;
 const oi=x=>x.oi>50000?` Plus ${R(x.oi)} of other income (rent${x.oi>100000?' and insurance':''}).`:'';
 if(!m){$('mnote').innerHTML=`<b>${MF[mo]} hasn't closed yet this year.</b> Last ${MF[mo]}: ${R(p.inc)} came in, ${R(out(p))} went out, so a ${p.np<0?'loss':'profit'} of <b>${R(Math.abs(p.np))}</b>.${mo===11?' For December so far, see the section above.':''}`}
 else $('mnote').innerHTML=`<b>${MF[mo]} 2026:</b> ${R(m.inc)} came in and ${R(out(m))} went out.${oi(m)} That's a ${m.np<0?'<b class="down">loss of '+R(-m.np)+'</b>':'<b class="up">profit of '+R(m.np)+'</b>'}. Last ${MF[mo]} brought in ${R(p.inc)} (${P(m.inc,p.inc)>0?'+':''}${P(m.inc,p.inc)}%) and made a ${p.np<0?'loss':'profit'} of ${R(Math.abs(p.np))}.`;
 $('mh').textContent=`Month by month: ${fy27.filter((m,i)=>m.inc<fy26[i].inc).length} of ${n} months brought in less than last year`;
}
['in','pl','io'].forEach(k=>$('mv-'+k).onclick=()=>{mv=k;['in','pl','io'].forEach(j=>$('mv-'+j).setAttribute('aria-pressed',j===k));mdraw()});

// ---- history
const fyc=q=>q.startsWith('FY27')?'var(--gold)':q.startsWith('FY26')?'var(--ink3)':'var(--last)';
function hdraw(){
 const qs=E.Q, ql=qs.map(q=>q.q.replace('FY','').replace(' Q','·Q'));
 const ft={};qs.forEach(q=>{const f=q.q.slice(0,4);ft[f]=ft[f]||{inc:0,np:0};ft[f].inc+=q.inc;ft[f].np+=q.np});
 $('hlede').innerHTML=`Full-year money in: FY24 <b>${R(ft.FY24.inc)}</b>, FY25 <b>${R(ft.FY25.inc)}</b>, FY26 <b>${R(ft.FY26.inc)}</b>. FY27 has <b>${R(ft.FY27.inc)}</b> with four months to go.`;
 bars($('hchart'),{labels:ql,series:[{vals:qs.map(q=>hv==='in'?q.inc:q.np),color:hv==='in'?(v,i)=>fyc(qs[i].q):(v,i)=>v<0?'var(--bad)':fyc(qs[i].q)}],onPick:i=>{const q=qs[i];$('hnote').innerHTML=`<b>${esc(q.q.replace('*',' (October and November only)'))}:</b> ${R(q.inc)} came in, ${R(out(q))} went out, ${q.np<0?'a loss of <b class="down">'+R(-q.np)+'</b>':'a profit of <b class="up">'+R(q.np)+'</b>'}.`}});
 const best=qs.slice(0,-1).reduce((a,b)=>b.inc>a.inc?b:a);
 $('hnote').innerHTML=hv==='in'?`The best quarter in this run was ${esc(best.q)} at ${R(best.inc)}. <span class="sm">* FY27 Q3 only has October and November so far. Tap a bar for detail.</span>`:`Profit: FY24 <b>${R(ft.FY24.np)}</b>, FY25 <b>${R(ft.FY25.np)}</b>, FY26 <b>${R(ft.FY26.np)}</b>, FY27 so far <b>${R(ft.FY27.np)}</b>. <span class="sm">Tap a bar for detail.</span>`;
}
['in','pl'].forEach(k=>$('hv-'+k).onclick=()=>{hv=k;['in','pl'].forEach(j=>$('hv-'+j).setAttribute('aria-pressed',j===k));hdraw()});

function incomeCost(){
 const sv=E.svc.filter(s=>s.y||s.p).sort((a,b)=>b.y-a.y);
 rows($('svc'),sv);
 const oi=E.oiRows.filter(r=>r.y||r.p);
 $('oiw').innerHTML=oi.length?`<h3 style="margin:22px 0 10px;font-size:17px">Other money in (not from work)</h3><div class="rows" id="oir"></div>`:'';
 if(oi.length)rows($('oir'),oi);
 const sS=sv.filter(s=>s.p>300000&&!/unsplit|Interest/.test(s.n));
 const w=[...sS].sort((a,b)=>(b.p-b.y)-(a.p-a.y))[0];
 $('ih').textContent=w&&w.p>w.y?`Where the money comes from: ${w.n} is down ${R(w.p-w.y)}`:'Where the money comes from';
 $('icnote').textContent=ek==='cpt'?'':ek==='jhb'?`Includes ${R(icY)} billed to Cape Town this year (${R(icL)} by this point last year).`:`These lines still include ${R(icY)} Johannesburg billed Cape Town. The totals at the top of the page take it out.`;
 rows($('cost'),[...E.cost].sort((a,b)=>b.y-a.y));
 const pe=E.cost.find(c=>c.n.startsWith('Staff'));
 $('ch').textContent=`Where the money goes: ${Math.round(pe.y/E.cost.reduce((s,c)=>s+c.y,0)*100)}% is people`;
}

// ---- predictor
let preset={};
const snap=v=>Math.round(v/25000)*25000;
function pset(){
 const r=$('rev');const mxr=Math.max(need(25),rest.inc/left(),Y.inc/n,jobsFY()/left())*1.6;
 r.min=0;r.max=snap(mxr);r.step=25000;
 preset={jobs:jobsFY()/left(),ly:rest.inc/left(),ty:Y.inc/n,be:need(0),bad:Math.min(...fy27.map(m=>m.inc))};
 r.value=snap(preset.jobs);$('cut').value=0;
 $('cosr').textContent=Math.round(cosr()*100)+'%';$('opx').textContent=R(opx())+' a month';
 pdraw();
}
function pdraw(){
 const r=+$('rev').value,cut=+$('cut').value,o=opx()*(1-cut/100),lf=left();
 const fInc=Y.inc+r*lf, fNp=Y.np+lf*(r*(1-cosr())-o+E.oiRun);
 $('revv').textContent=R(r);$('cutv').textContent=cut+'%'+(cut?` (saves ${R(opx()*cut/100)} a month)`:'');
 $('pnp').textContent=(fNp<0?'loss of ':'profit of ')+R(Math.abs(fNp));$('pnp').className='big '+(fNp<0?'down':'up');
 $('psent').textContent=fNp<F26.np?`That's ${R(F26.np-fNp)} worse than FY26, which ${F26.np<0?'lost '+R(-F26.np):'made '+R(F26.np)}.`:`That beats FY26 (${R(F26.np)}) by ${R(fNp-F26.np)}.`;
 $('plines').innerHTML=[['Money in for the year',R(fInc),`FY26: ${R(F26.inc)}`],['Money out for the year',R(fInc-fNp+Y.oi+lf*E.oiRun),`FY26: ${R(out(F26))}`],['Break-even needs',R(Math.max(0,need(cut)))+' a month',`from December to March, with a ${cut}% cost cut`]].map(l=>`<div class="line"><span>${l[0]}<br><span class="sm">${l[2]}</span></span><b>${l[1]}</b></div>`).join('');
 $('pass').textContent=`Your incoming jobs give ${R(jobsFY()/lf)} a month. So far this year has averaged ${R(Y.inc/n)}; last December to March averaged ${R(rest.inc/lf)}.`;
 Object.keys(preset).forEach(k=>$('p-'+k).setAttribute('aria-pressed',Math.abs(snap(preset[k])-r)<1&&!cut));
}
['jobs','ly','ty','be','bad'].forEach(k=>$('p-'+k).onclick=()=>{$('rev').value=snap(preset[k]);$('cut').value=0;pdraw()});
$('rev').oninput=pdraw;$('cut').oninput=pdraw;

// ---- cash
function cash(){
 const cl=E.C.map(c=>{if(c.d===RAW.asof)return'Today';const d=pd(c.d);return MN[d.getMonth()]+(d.getMonth()===11||d.getMonth()===2?" '"+String(d.getFullYear()).slice(2):'')});
 bars($('cchart'),{labels:cl,series:[{vals:E.C.map(c=>c.cash),color:(v,i)=>i===E.C.length-1?'var(--gold)':'var(--last)'}]});
 bars($('achart'),{labels:cl,series:[{vals:E.C.map(c=>c.ar),color:'var(--good)',lab:false},{vals:E.C.map(c=>c.ap),color:'var(--out)',lab:false}]});
 const d=marC.cash-lastC.cash;
 $('cah').textContent=d>0?`Cash in the bank: down ${R(d)} since March`:`Cash in the bank: up ${R(-d)} since March`;
 $('calede').innerHTML=`<b>${R(lastC.cash)}</b> today, about ${(lastC.cash/opx()).toFixed(1)} months of running costs. A year ago December closed at ${R(E.C[0].cash)}.`;
 $('canote').innerHTML=`<b>If the ${R(lateT)} that's late came in tomorrow, cash would be ${R(lastC.cash+lateT)}.</b> Chasing debtors is the quickest cash you'll find. The list is below.`;
}

// ---- debtors
function idraw(){
 const list=E.inv.filter(i=>flt==='all'||(flt==='late'?days(i)>0:days(i)>30));
 const g={};list.forEach(i=>{(g[i.c]=g[i.c]||[]).push(i)});
 const cs=Object.entries(g).sort((a,b)=>sum(b[1],'amt')-sum(a[1],'amt'));
 $('fsum').textContent=`${list.length} invoices, ${cs.length} clients, ${R(sum(list,'amt'))} in total.`;
 $('inv').tBodies[0].innerHTML=cs.map(([c,is])=>is.sort((a,b)=>days(b)-days(a)).map((i,k)=>{const d=days(i),ch=d>60?'r':d>0?'a':'g',dd=pd(i.due);
  return`<tr><td class="client">${k?'':esc(c)+(ek==='group'?`<div class="sm">${i.e==='cpt'?'Cape Town':'Johannesburg'}${is.length>1?`, ${is.length} invoices, ${R(sum(is,'amt'))}`:''}</div>`:is.length>1?`<div class="sm">${is.length} invoices, ${R(sum(is,'amt'))}</div>`:'')}</td><td>${esc(i.no)}</td><td>${esc(i.ref)}</td><td class="num">${dm(dd)}</td><td><span class="chip ${ch}">${d>0?d+' days late':d===0?'Due today':'Due in '+(-d)+' days'}</span></td><td class="num">${R(i.amt)}</td></tr>`}).join('')).join('');
 $('oh').textContent=`Who owes us money: ${R(lateT)} is late`;
 return cs;
}
['all','late','60'].forEach(k=>$('f-'+k).onclick=()=>{flt=k;['all','late','60'].forEach(j=>$('f-'+j).setAttribute('aria-pressed',j===k));idraw()});
const copyBtn=(btn,label,text)=>{navigator.clipboard.writeText(text).then(()=>btn.textContent='Copied',()=>btn.textContent='Copy blocked here').finally(()=>setTimeout(()=>btn.textContent=label,2000))};
$('copy').onclick=()=>{const cs=idraw();copyBtn($('copy'),'Copy chase list',cs.map(([c,is])=>`${c}: ${R(sum(is,'amt'))}\n`+is.map(i=>`  ${i.no} ${i.ref}, ${R(i.amt)}, ${days(i)>0?days(i)+' days late':'not yet due'}`).join('\n')).join('\n\n'))};
function clients(){
 rows($('top'),E.top.map(t=>({n:t.n,y:t.v,p:0})),true);
 $('topnote').textContent='Revenue April to November 2026, from Xero. '+E.topNote;
 $('apline').innerHTML=`<b>${R(E.ap.total)}</b>. ${esc(E.ap.who)}.`;
}

// ================= incoming jobs =================
const JM=[...Array(10)].map((_,i)=>addM('2026-12',i)); // Dec '26 to Sep '27
const FYEND='2027-03';
const KEY='refinery-jobs-v1';
let jobs=[],js={};
const studioName={'':'Not set',cpt:'Cape Town',jhb:'Johannesburg'};
function defChance(kind,note){
 if(kind==='sched')return 100;
 if(kind==='won')return /soft confirm/i.test(note)?60:90;
 return /unlikely/i.test(note)?5:/early/i.test(note)?10:/followed/i.test(note)?30:25;
}
function jobsInit(){
 jobs=[];
 JOBS.sched.forEach(j=>{const m={};Object.entries(j.m).forEach(([k,a])=>{if(k>='2026-12')m[k]=a});if(Object.keys(m).length)jobs.push({id:'s:'+j.n,kind:'sched',n:j.n,m,v:sum(Object.values(m)),note:'',e:j.e||''})});
 JOBS.won.forEach(j=>jobs.push({id:'w:'+j.n,kind:'won',n:j.n,v:j.v,note:j.note,e:j.e||''}));
 JOBS.bid.forEach(j=>jobs.push({id:'b:'+j.n,kind:'bid',n:j.n,v:j.v,note:j.note,e:j.e||''}));
 const saved=store.get(KEY)||{};
 js={};jobs.forEach(j=>{js[j.id]=Object.assign(jDef(j),saved[j.id]||{})});
}
function jDef(j){return{c:defChance(j.kind,j.note),d:0,s:j.kind==='won'?1:4,k:j.kind==='won'?3:4,e:j.e}}
const save=()=>store.set(KEY,js);
function jobMonths(j){
 const s=js[j.id],o={};
 if(j.kind==='sched')Object.entries(j.m).forEach(([k,a])=>{const m=addM(k,s.d);o[m]=(o[m]||0)+a*s.c/100});
 else for(let i=0;i<s.k;i++){const m=addM(JM[0],s.s+i);o[m]=(o[m]||0)+j.v/s.k*s.c/100}
 return o;
}
const inEnt=(j,e)=>e==='group'||js[j.id].e===e;
function jobsMonthly(e,kind){
 const o={};jobs.filter(j=>inEnt(j,e)&&(!kind||j.kind===kind)).forEach(j=>Object.entries(jobMonths(j)).forEach(([k,a])=>o[k]=(o[k]||0)+a));return o;
}
const jobsFY=()=>{const m=jobsMonthly(ek);return JM.filter(k=>k<=FYEND).reduce((s,k)=>s+(m[k]||0),0)};

function jobsHeader(){
 const f=forecast({jobs:true});
 const all=jobs.filter(j=>inEnt(j,ek)),pipe=sum(all.map(j=>j.v));
 $('who').textContent=`${ek==='group'?'Cape Town and Johannesburg together':E.long+' (jobs tagged to this studio)'} · from your budget sheet, pulled ${dm(pd(JOBS.pulled))}`;
 $('verdict').textContent=`${R(jobsFY())} of incoming work expected by the end of March.`;
 $('verdictsub').textContent=`Break-even for FY27 needs about ${R(need(0)*left())} from December to March. That's out of ${R(pipe)} of work on the sheet if every job landed in full.`;
 $('tiles').innerHTML='';
 $('s-fy').textContent=R(jobsFY());
 const m=jobsMonthly(ek);$('s-28').textContent=R(JM.filter(k=>k>FYEND).reduce((s,k)=>s+(m[k]||0),0));
 $('s-cash').textContent=R(f.low.bal);$('s-cash').style.color=f.low.bal<0?'var(--bad)':'';
}
function jobsAll(){jobsTotals();['sched','won','bid'].forEach(jobsList)}
function jobsTotals(){
 const lf=left(),fy=jobsFY(),lyr=rest.inc;
 const fNp=Y.np+fy*(1-cosr())-lf*opx()+lf*E.oiRun;
 const f=forecast({jobs:true});
 $('jstats').innerHTML=[
  ['Expected Dec to Mar',R(fy),`${R(fy/lf)} a month. Break-even needs ${R(need(0))}`],
  ['FY27 would end with a',(fNp<0?'loss of ':'profit of ')+R(Math.abs(fNp)),`If these jobs were the only work from December to March`],
  ['Lowest cash, next 13 weeks',R(f.low.bal),`In the week to ${dm(f.low.end)}. Last Dec to Mar brought in ${R(lyr)}`]
 ].map(s=>`<div class="stat"><p class="k">${s[0]}</p><div class="v">${s[1]}</div><p class="c">${s[2]}</p></div>`).join('');
 const parts=['sched','won','bid'].map(k=>jobsMonthly(ek,k)),col=['var(--gold)','var(--job)','var(--bidc)'];
 const later={};parts.forEach((p,i)=>Object.entries(p).forEach(([k,a])=>{if(k>JM[JM.length-1])later[i]=(later[i]||0)+a}));
 const rowsM=[...JM.map(k=>({l:mlab(k),v:parts.map(p=>p[k]||0)})),{l:'Later',v:parts.map((_,i)=>later[i]||0)}].filter(r=>r.l!=='Later'||sum(r.v)>0);
 const mx=Math.max(1,...rowsM.map(r=>sum(r.v)));
 $('jmon').innerHTML=rowsM.map(r=>`<div class="mrow"><span class="m">${r.l}</span><span class="t">${r.v.map((v,i)=>`<i style="width:${v/mx*100}%;background:${col[i]}"></i>`).join('')}</span><span class="x">${R(sum(r.v))}</span></div>`).join('');
 const bigBid=jobs.filter(j=>j.kind==='bid'&&inEnt(j,ek)).sort((a,b)=>b.v-a.v)[0];
 $('jnote').innerHTML=`<b>${fy>=need(0)*lf?'On these settings FY27 gets to break-even.':`On these settings FY27 is ${R(need(0)*lf-fy)} short of break-even.`}</b>${bigBid?` The biggest quote out is ${esc(bigBid.n)} at ${R(bigBid.v)}; at ${js[bigBid.id].c}% it counts as ${R(bigBid.v*js[bigBid.id].c/100)}.`:''}`;
}
function jobCard(j){
 const s=js[j.id],ex=sum(Object.values(jobMonths(j))),i=j.id.replace(/[^a-z0-9]/gi,'_');
 const col={sched:'var(--gold)',won:'var(--job)',bid:'var(--bidc)'}[j.kind];
 const plan=j.kind==='sched'?Object.entries(j.m).map(([k,a])=>`${mlab(addM(k,s.d))} ${R(a)}`).join(', '):'';
 const sel=`<label for="e_${i}">Studio<select id="e_${i}" data-id="${esc(j.id)}" data-f="e">${Object.entries(studioName).map(([k,v])=>`<option value="${k}"${s.e===k?' selected':''}>${v}</option>`).join('')}</select></label>`;
 const sl=(f,lab,val,min,max,txt)=>`<label for="${f}_${i}">${lab} <span id="${f}v_${i}">${txt}</span><input type="range" id="${f}_${i}" data-id="${esc(j.id)}" data-f="${f}" min="${min}" max="${max}" step="${f==='c'?5:1}" value="${val}"></label>`;
 const ctr=j.kind==='sched'
  ?sl('c','Chance',s.c,0,100,s.c+'%')+sl('d','Push back',s.d,0,6,s.d?s.d+' month'+(s.d>1?'s':''):'on plan')+'<span></span>'
  :sl('c','Chance',s.c,0,100,s.c+'%')+sl('s','Money starts',s.s,0,JM.length-1,mlab(JM[s.s]))+sl('k','Spread over',s.k,1,8,s.k+' month'+(s.k>1?'s':''));
 return`<div class="job${s.c?'':' off'}" style="--c:${col}" id="j_${i}"><div class="jh"><span class="nm">${esc(j.n)}</span><span class="ex" id="x_${i}">${R(ex)} expected</span><span class="meta">${R(j.v)} ${j.kind==='sched'?'still to come':'in total'}${j.note?' · '+esc(j.note):''}${plan?' · '+esc(plan):''}</span></div><div class="js">${ctr}${sel}</div></div>`;
}
function jobsList(kind){
 const list=jobs.filter(j=>j.kind===kind&&inEnt(j,ek)).sort((a,b)=>b.v-a.v);
 $('jl-'+kind).innerHTML=list.length?list.map(jobCard).join(''):'<p class="hint">No jobs here for this studio. Tag jobs to it from the whole-group view.</p>';
 if(kind==='won')$('wonlede').textContent=`Marked "In" on your job list with no cash plan. Pick when the money starts and how many months it's spread over. ${JOBS.dup.length?`Left out because they already have a schedule row: ${JOBS.dup.join(', ')}.`:''}`;
}
// one listener for every job control
$('jobsv').addEventListener('input',e=>{
 const t=e.target,id=t.dataset.id,f=t.dataset.f;if(!id||!f)return;
 const s=js[id],i=id.replace(/[^a-z0-9]/gi,'_'),j=jobs.find(x=>x.id===id);
 s[f]=f==='e'?t.value:+t.value;save();
 if(f==='c')$('cv_'+i).textContent=s.c+'%';
 if(f==='d')$('dv_'+i).textContent=s.d?s.d+' month'+(s.d>1?'s':''):'on plan';
 if(f==='s')$('sv_'+i).textContent=mlab(JM[s.s]);
 if(f==='k')$('kv_'+i).textContent=s.k+' month'+(s.k>1?'s':'');
 $('x_'+i).textContent=R(sum(Object.values(jobMonths(j))))+' expected';
 $('j_'+i).classList.toggle('off',!s.c);
 if(f==='e'&&ek!=='group')jobsList(j.kind);
 jobsHeader();jobsTotals();
});
const scaleAll=x=>{jobs.forEach(j=>{js[j.id].c=Math.min(100,Math.round(defChance(j.kind,j.note)*x/5)*5)});save();jobsHeader();jobsAll()};
$('pr-low').onclick=()=>scaleAll(.6);$('pr-def').onclick=()=>scaleAll(1);$('pr-high').onclick=()=>scaleAll(1.3);
$('pr-reset').onclick=()=>{jobs.forEach(j=>js[j.id]=jDef(j));save();jobsHeader();jobsAll()};
$('pr-copy').onclick=()=>copyBtn($('pr-copy'),'Copy job list',jobs.filter(j=>inEnt(j,ek)).map(j=>{const s=js[j.id];return`${j.n} (${{sched:'scheduled',won:'won',bid:'bidding'}[j.kind]}, ${studioName[s.e]}): ${R(j.v)} at ${s.c}% = ${R(sum(Object.values(jobMonths(j))))}`}).join('\n')+`\n\nExpected Dec to Mar: ${R(jobsFY())}`);

addEventListener('claude:export',e=>{
 if(view==='jobs')e.detail.setRows('#jl-bid',jobs.filter(j=>inEnt(j,ek)).map(j=>{const s=js[j.id];return{Job:j.n,Type:{sched:'Scheduled',won:'Won',bid:'Bidding'}[j.kind],Studio:studioName[s.e],'Full value':Math.round(j.v),'Chance %':s.c,Expected:Math.round(sum(Object.values(jobMonths(j))))}}));
 else e.detail.setRows('#inv',E.inv.map(i=>({Company:i.e==='cpt'?'Cape Town':'Johannesburg',Client:i.c,Invoice:i.no,'What for':i.ref,Due:i.due,'Days late':Math.max(0,days(i)),Amount:Math.round(i.amt)})));
});
['group','cpt','jhb'].forEach(k=>$('e-'+k).onclick=()=>{location.hash=view==='jobs'?'jobs'+(k==='group'?'':'-'+k):k});
addEventListener('hashchange',()=>{const h=location.hash.slice(1);const was=view;route();if(view!==was&&(h==='jobs'||ENT[h]||h.startsWith('jobs-')))scrollTo(0,0)});
const ro=new ResizeObserver(()=>{if(E&&view==='dash'){mdraw();hdraw();cash();fcDraw();wtDraw()}});ro.observe($('mchart'));

Promise.all(['data.json','jobs.json'].map(f=>fetch(f).then(r=>{if(!r.ok)throw new Error(f);return r.json()})))
 .then(([d,j])=>{RAW=d;JOBS=j;build();route()})
 .catch(err=>{$('verdict').textContent='The numbers didn\'t load.';$('verdictsub').textContent='Reload the page. If it keeps happening, the data files need publishing again ('+err.message+').'});
}
