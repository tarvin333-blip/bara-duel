// Full-run balance sim for the card loop: N runs x F consecutive fights per area (no healing between fights). usage: node tools/card_run_sim.js 6 4  (about 6 min)
const { chromium } = require('playwright');
(async () => {
  const N = +process.argv[2] || 6, F = +process.argv[3] || 4;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  await p.addInitScript(() => { try { localStorage.setItem('bd_tutOff','1'); localStorage.removeItem('baraDepths1'); } catch(e){} });
  const errs=[]; p.on('pageerror',e=>errs.push(e.message));
  await p.goto('file:///home/user/bara-duel/web/depths/index.html');
  const out = await p.evaluate(async ([N,F]) => {
    const ids=['ben','tiger','jay','dave','ming','singh'], res={};
    newGame(); S.cards=true; S.roster=ids.map(id=>mkHero(BYID[id])); window.SPEED=0; window.AUTO=true; window.CTR_AT=.3;
    for (const a of AREAS) {
      const lv = a.lv===1?1:a.lv===2?2:a.lv===3?4:5; let full=0, fights=0, won=0, hpEnd=[], rounds=[];
      for (let g=0; g<N; g++) {
        const party=ids.slice().sort(()=>Math.random()-.5).slice(0,3).map(id=>S.roster.find(h=>h.id===id));
        party.forEach(h=>{h.lvl=lv;h.hp=hStats(h).hpMax;h.dd=false;h.cloth=h.clothMax;h.fade=0;});
        RUN={area:a.id,len:'short',afx:artFxTable(),party:party.map(h=>h.uid),items:{},light:100,gold:0,steps:0,lost:[],battles:0,safe:true,freedHunks:[],xp:0};
        let ok=true;
        for (let f=0; f<F; f++) { fights++; const r=await Promise.race([battle(f===F-1),new Promise(r=>setTimeout(()=>r('timeout'),40000))]); rounds.push(B.round); if (r!=='win'&&r!==true&&r!=='victory') { ok=false; break; } won++; if(S.dead.length)S.dead.length=0; party.forEach(h=>{h.cloth=h.clothMax;}); }
        hpEnd.push(Math.round(party.reduce((s,h)=>s+(h.hp||0)/hStats(h).hpMax,0)/3*100)); if (ok) full++;
      }
      res[a.id]={lv,runsCleared:full+'/'+N,fightsWon:won+'/'+fights,avgHpEnd:Math.round(hpEnd.reduce((x,y)=>x+y,0)/hpEnd.length),avgRounds:+(rounds.reduce((x,y)=>x+y,0)/rounds.length).toFixed(1)};
    }
    return res;
  }, [N,F]);
  console.log(JSON.stringify(out,null,1)); console.log('errs',errs.length,errs.slice(0,3)); await b.close();
})();
