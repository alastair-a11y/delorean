/* Keeps your dashboard choices in your Claude account, so they follow you between devices.
   The pages still read and write the browser's storage; this copies it up and down. */
(function(){
  let embedded=false; try{embedded=!!(window.frameElement&&window.frameElement.id==='mainpg')}catch(e){}
  if(embedded) return;
  const KEYS=['refinery-jobs-v3','refinery-jobs-mode','refinery-job-plan-v1','refinery-jobs-pool','refinery-cal-v2','refinery-runway-v1','refinery-pp-off-v1','refinery-ye-link'];
  const STAMP='refinery-sync-at';
  let ls; try{ls=window.localStorage; ls.getItem(STAMP)}catch(e){return}
  const rawSet=Storage.prototype.setItem, sleep=ms=>new Promise(r=>setTimeout(r,ms));
  let ready=false, timer=null, doc=null, busy=false, tries=0, pill=null;
  const put=(k,v)=>{try{rawSet.call(ls,k,v)}catch(e){}};
  try{Storage.prototype.setItem=function(k,v){
    const mine=this===ls&&KEYS.indexOf(k)>=0; let old=null; if(mine){try{old=this.getItem(k)}catch(e){}}
    rawSet.call(this,k,v);
    if(mine&&ready&&old!==String(v)){put(STAMP,String(Date.now())); queue();}
  };}catch(e){}
  const local=()=>{const o={}; KEYS.forEach(k=>{const v=ls.getItem(k); if(v!=null)o[k]=v}); return o};
  const same=(a,b)=>KEYS.every(k=>(a[k]==null?null:a[k])===(b[k]==null?null:b[k]));
  function say(t){
    if(!pill){pill=document.createElement('div'); pill.setAttribute('aria-live','polite');
      pill.style.cssText='position:fixed;right:10px;top:8px;z-index:40;font:600 11px/1.2 system-ui,sans-serif;color:#958E7C;background:rgba(11,11,12,.85);border:1px solid #2A2A2F;border-radius:999px;padding:4px 9px;pointer-events:none';
      (document.body||document.documentElement).appendChild(pill);}
    pill.textContent=t;}
  function queue(){say('Saving…'); clearTimeout(timer); timer=setTimeout(push,1500);}
  async function push(){ if(!doc)return;
    try{await doc.set({at:+ls.getItem(STAMP)||Date.now(), v:local()}); say('Saved to your account');}
    catch(e){say('Saved in this browser only');}}
  async function pull(){ if(!doc||busy)return; busy=true;
    try{
      const snap=await doc.get(), cached=!!(snap.metadata&&snap.metadata.fromCache);
      if(!snap.exists){
        if(cached){ if(tries++<5) setTimeout(pull,4000); say('Saved in this browser only'); return; }
        ready=true; if(!+ls.getItem(STAMP)) put(STAMP,String(Date.now())); await push(); return; }
      const r=snap.data()||{}, rv=r.v||{}, mine=+ls.getItem(STAMP)||0;
      if(r.at>mine&&!same(rv,local())){
        KEYS.forEach(k=>{try{ if(rv[k]!=null) rawSet.call(ls,k,String(rv[k])); else ls.removeItem(k); }catch(e){}});
        put(STAMP,String(r.at)); location.reload(); return; }
      ready=true;
      if(r.at>mine) put(STAMP,String(r.at));
      if(!same(rv,local())){ if(!(+ls.getItem(STAMP)>r.at)) put(STAMP,String(Date.now())); await push(); }
      else say('Saved to your account');
    }catch(e){ if(tries++<5) setTimeout(pull,4000); say('Saved in this browser only'); }
    finally{busy=false;}
  }
  (async()=>{
    let n=0; while(!(window.claude&&window.claude.use)&&n++<60) await sleep(250);
    if(!(window.claude&&window.claude.use)){ if(document.body) say('Saved in this browser only'); return; }
    let db=null,user=null; try{[db,user]=await Promise.all([window.claude.use('db'),window.claude.use('user')]);}catch(e){}
    if(!db||!user){say('Saved in this browser only'); return;}
    let id=null; try{id=await user.id()}catch(e){}
    if(!id){say('Saved in this browser only'); return;}
    doc=db.doc('data/users/'+id+'/settings');
    await pull();
    document.addEventListener('visibilitychange',()=>{if(!document.hidden)pull();});
  })();
})();
