// Frontend logic integration with two isolated VM contexts and the real HTTP API.
// Minimal DOM doubles; this is not a browser rendering or click test.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const base = process.argv[2];
const source = fs.readFileSync('demo/app.js', 'utf8');
function page(hash='', storage=new Map()) {
  const elements=new Map(), intervals=[], requests=[];
  const element=id=>{
    if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',value:'',dataset:{},
      classList:{add(){},remove(){}},querySelector(){return null;},focus(){},select(){}});
    return elements.get(id);
  };
  const listeners={};
  const context=vm.createContext({console, URLSearchParams,
    location:{protocol:'http:',origin:base,pathname:'/',hash},
    document:{getElementById:element,querySelector(){return null;},activeElement:null,
      addEventListener(name,fn){listeners[name]=fn;}},
    localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
    setTimeout(){return 0;},clearTimeout(){},setInterval(fn){intervals.push(fn);},
    navigator:{},window:{},
    fetch:(path,options)=>{const p=fetch(base+path,options);requests.push(p);return p;},
  });
  vm.runInContext(source,context);
  return {app:context.window.HandoffDemo,elements,intervals,listeners,storage};
}
async function until(check) {
  const limit=Date.now()+10000;
  while(!check()){if(Date.now()>limit)throw new Error('Frontend startup timed out');await new Promise(r=>setTimeout(r,10));}
}
(async()=>{
  const a=page();await until(()=>a.intervals.length);
  assert.equal(await a.app.dispatch('login-as',{member:'bonginn'}),true);
  assert.equal(await a.app.dispatch('scan'),true);
  const ids=a.app.getState().items.map(i=>i.id);
  for(const id of ids){await a.app.dispatch('select',{value:id});await a.app.dispatch('review');}
  assert(a.app.getState().items.every(i=>i.reviewed));
  assert.equal(await a.app.dispatch('set-recipient',{member:'Cactex'}),true);
  assert.equal(await a.app.dispatch('share'),true);
  const c=page();await until(()=>c.intervals.length);
  assert.equal(await c.app.dispatch('login-as',{member:'Cactex'}),true);
  const inbox=c.app.getNotifications();
  assert.equal(inbox.length,1);
  assert.equal(inbox[0].recipient,'Cactex');
  assert.equal(await c.app.dispatch('open-notification',{value:inbox[0].id}),true);
  assert.equal(c.app.getState().backendAccess,'receiver');
  assert.equal(c.app.getState().backendSession,a.app.getState().backendSession);
  const html=a.elements.get('overlay').innerHTML;
  const match=html.match(/value="([^\"]*#handoff=[^\"]*)"/);
  assert(match,'Share dialog must contain receiver URL');
  const hash=match[1].replaceAll('&amp;','&').split('#')[1];
  await a.app.dispatch('close');
  const b=page('#'+hash);await until(()=>b.intervals.length);
  assert.equal(b.app.getState().receiverMember,'Cactex');
  assert.equal(b.app.getState().backendAccess,'receiver');
  assert.equal(b.app.getState().role,'receiver');
  assert.equal(b.app.getState().items.length,ids.length);
  assert.equal(await b.app.dispatch('role',{value:'author'}),false);
  assert.equal(await b.app.dispatch('edit'),false);
  assert.equal(await b.app.dispatch('share'),false);
  await b.app.dispatch('select',{value:ids[0]});
  assert.equal((await b.app.dispatch('save-evidence',{status:'mismatch',evidenceType:'run_check',evidence:'Two-browser local integration evidence.'})).ok,true);
  await a.app.dispatch('refresh-shared');
  assert.equal(a.app.getState().items[0].status,'mismatch');
  assert(a.app.getMarkdown().includes('Two-browser local integration evidence.'));
  // Stale evidence is refused rather than overwriting a newer receiver result.
  const b2=page('#'+hash);await until(()=>b2.intervals.length);
  await b.app.dispatch('select',{value:ids[1]});
  await b.app.dispatch('save-evidence',{status:'uncertain',evidenceType:'ask_owner',evidence:'Need owner confirmation.'});
  const stale=await b2.app.dispatch('save-evidence',{status:'verified',evidenceType:'run_check',evidence:'Stale browser change.'});
  assert(stale.error);
  await b2.app.dispatch('discard-refresh');
  await b2.app.dispatch('confirm-discard-refresh');
  assert.equal(b2.app.getState().items[1].evidence,'Need owner confirmation.');
  assert.equal(b2.app.getState().items[1].evidenceType,'ask_owner');
  assert(b2.app.getMarkdown().includes('[ask_owner] Need owner confirmation.'));
  // Browser restore keeps author identity and fetches the shared evidence.
  const restored=page('',a.storage);await until(()=>restored.intervals.length);
  assert.equal(restored.app.getState().backendAccess,'author');
  assert.equal(restored.app.getState().items[0].status,'mismatch');
  // Unsaved receiver input must not disappear during polling or navigation.
  b.listeners.input({target:{closest:()=>({})}});
  assert.equal(await b.app.dispatch('select',{value:ids[0]}),false);
  assert.equal(await b.app.dispatch('refresh-shared'),false);
  await b.app.dispatch('discard-refresh');
  await b.app.dispatch('confirm-discard-refresh');
  // A pre-upgrade/missing author session should recover to a usable scan page.
  const legacyState={...a.app.getState(),backendSession:'b'.repeat(32)};
  delete legacyState.backendToken;
  const legacy=page('',new Map([['handoff-interactive-demo-v1',JSON.stringify(legacyState)]]));
  await until(()=>legacy.intervals.length);
  assert.equal(legacy.app.getState().generated,false);
  assert(!legacy.app.getState().backendSession);
  assert.equal(await legacy.app.dispatch('login-as',{member:'bonginn'}),true);
  assert.equal(await legacy.app.dispatch('scan'),true);
  // An invalid receiver link must show an error, never a fabricated checklist.
  const invalid=page('#handoff='+a.app.getState().backendSession+'&token=invalid');
  await until(()=>invalid.elements.get('app').textContent);
  assert.equal(invalid.app.getState().generated,false);
  console.log('Two frontend contexts: share, join, permission limits, evidence sync, conflict recovery and author restore passed.');
})().catch(error=>{console.error(error);process.exitCode=1;});
