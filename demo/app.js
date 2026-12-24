'use strict';
    (() => {
      const icons = {
        arrow:'<path d="M5 12h14m-5-5 5 5-5 5"/>',chevron:'<path d="m9 6 6 6-6 6"/>',
        logo:'<path d="M4 8h13m-4-4 4 4-4 4M20 16H7m4-4-4 4 4 4"/>',
        grid:'<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
        file:'<path d="M14 3H6a1 1 0 0 0-1 1v16h14V8l-5-5Z"/><path d="M14 3v5h5M8 12h8m-8 4h6"/>',
        code:'<path d="m8 7-5 5 5 5m8-10 5 5-5 5m-5-13-2 16"/>',
        check:'<path d="m5 12 4 4L19 6"/>',plus:'<path d="M12 5v14M5 12h14"/>',
        download:'<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',
        user:'<circle cx="12" cy="8" r="3"/><path d="M5 21v-3a7 7 0 0 1 14 0v3"/>',
        users:'<circle cx="9" cy="7" r="3"/><path d="M3 20v-3a6 6 0 0 1 12 0v3M17 4a3 3 0 0 1 0 6m1 4a5 5 0 0 1 3 5"/>',
        clock:'<circle cx="12" cy="12" r="8"/><path d="M12 7v5l3 2"/>',
        shield:'<path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6l8-3Z"/><path d="m8 12 3 3 5-6"/>',
        lock:'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
        branch:'<circle cx="6" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M6 7v10m12-10c0 5-12 5-12 8"/>',
        spark:'<path d="m12 3 2.6 6.4L21 12l-6.4 2.6L12 21l-2.6-6.4L3 12l6.4-2.6L12 3Z"/>',
        flag:'<path d="M5 21V4m0 0c5-5 9 5 15 0v10c-6 5-10-5-15 0"/>',
        play:'<path d="m9 5 11 7-11 7V5Z"/>',close:'<path d="m6 6 12 12M6 18 18 6"/>',
        trash:'<path d="M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7"/>',
        edit:'<path d="m16 3 5 5L8 21H3v-5L16 3Zm-3 3 5 5"/>',
        info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v.1"/>',
        alert:'<path d="m12 3 10 18H2L12 3Zm0 6v5m0 3v.1"/>',
        reset:'<path d="M4 10a8 8 0 1 1 1 8M4 4v6h6"/>',
        copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V3H3v13h5"/>',
        activity:'<path d="M2 12h5l3-8 4 16 3-8h5"/>',
        folder:'<path d="M3 6h7l2 2h9v12H3V6Z"/>',book:'<path d="M12 6c-3-3-6-3-10-2v15c4-1 7-1 10 2 3-3 6-3 10-2V4c-4-1-7-1-10 2Zm0 0v15"/>'
      };
      const icon = name => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${icons[name] || icons.file}</svg>`;
      const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
      const clone = value => JSON.parse(JSON.stringify(value));
      const sourceLines = [
        'from datetime import datetime', '', 'STATUS_COLOR = "green"', '',
        'def consume(payload):', '    """Read one sensor observation."""',
        '    device = payload["device_id"]', '    value = float(payload["value"])',
        '    measured_at = datetime.fromisoformat(payload["timestamp"])',
        '    return device, value, measured_at'
      ];
      const single = {device_id:'sensor-07',value:23.6,timestamp:'2026-12-12T08:00:00+00:00'};
      const batch = Array.from({length:120}, (_,i) => ({
        device_id:'sensor-07',value:i===16?null:Math.round((23.6+(i%9)*.1)*10)/10,
        timestamp:new Date(Date.UTC(2026,11,12,8,i,0)).toISOString().replace('.000Z','+00:00')
      }));
      const defaults = [
        {id:'A-01',title:'每次只會收到一筆資料',category:'timing_batching',label:'批次與時序',line:7,
         assumption:'直接以欄位名稱讀取 payload，預期輸入是一個物件，沒有處理陣列。',
         question:'真實環境每次傳來一筆，還是可能一次補送一整批？如果是批次，一次最多幾筆？',
         impact:'批次陣列無法用字串索引讀取，整批資料會在處理第一個欄位時失敗。',
         verify:'檢查一次斷線恢復後的 payload，確認頂層型別與筆數。',
         sampleEvidence:'來源：合成樣本 samples/batch_payload.json。頂層是含 120 筆觀測的陣列；consumer.py:7 以 payload["device_id"] 讀取單筆物件，不適用此格式。'},
        {id:'A-02',title:'數值欄位不會是 null',category:'null',label:'缺值處理',line:8,
         assumption:'value 被直接轉成 float，沒有針對 null 的分支或預設處理。',
         question:'感測器斷線或缺值時，value 可能是 null 嗎？接收方應略過、保留缺值，還是報錯？',
         impact:'遇到 null 時，float(None) 會失敗；即使拆開批次，仍可能在單筆資料中斷。',
         verify:'檢查合成批次第 17 筆，對照數值轉換對缺值的處理。',
         sampleEvidence:'來源：合成樣本 samples/batch_payload.json，第 17 筆 value 為 null。Python 的 float(None) 會拋出 TypeError；目前 consumer.py:8 沒有缺值處理。'},
        {id:'A-03',title:'時間欄位可用 ISO 格式解析',category:'format',label:'資料格式',line:9,
         assumption:'timestamp 必須是 datetime.fromisoformat 可接受的字串。',
         question:'時間字串是否使用 ISO 8601 格式並帶時區？請提供一段接收端的樣本。',
         impact:'無法解析的字串會中斷處理；缺少時區也可能造成後續時間比較誤解。',
         verify:'查看合成樣本的 timestamp 格式，並在實際 Python 環境另外執行解析測試。',
         sampleEvidence:'來源：本頁合成資料。120 筆 timestamp 皆為 ISO 8601 字串，帶 +00:00 時區。此處僅檢視樣本格式，尚未在 Python 環境執行解析測試。'},
        {id:'A-04',title:'裝置狀態只會是 green',category:'format',label:'資料格式',line:3,
         assumption:'草稿將本地顏色常數 STATUS_COLOR 誤判為外部裝置的狀態限制。',
         question:'真實裝置會有 green 以外的狀態嗎？',
         impact:'此項是預設的示範誤報；STATUS_COLOR 只是本地顯示設定，沒有參與輸入處理。',
         verify:'由作者檢查常數的用途，決定是否將此誤報從交接清單移除。',
         sampleEvidence:'來源：consumer.py:3。STATUS_COLOR 僅為本地顯示設定，沒有出現在 consume 的資料讀取中。'}
      ].map(item => ({...item,file:'consumer.py',status:'uncertain',evidence:'',evidenceType:'inspect_sample',reviewed:false,addedBy:'ai'}));
      let backendReady=false, backendMarkdown='', backendFiles=[], backendDefaultFiles=[], modelMode='fixture', uploads=[];
      const joinParams = typeof location!=='undefined' && typeof URLSearchParams!=='undefined'
        ? new URLSearchParams((location.hash||'').slice(1)) : null;
      const joiningSession = joinParams?.get('handoff');
      const joiningToken = joinParams?.get('token');
      let STORAGE_KEY = 'handoff-interactive-demo-v1'+(joiningSession?'-receiver-'+joiningSession:'');
      let createKey='', createKeyRequired=false, evidenceDirty=false;
      const IDENTITY_KEY='handoff-demo-identity-v1';
      let identityToken='', currentMember='', members=[];
      let inboxNotifications=[];
      // Keep side-by-side tabs independent, including after a reload.
      const tabStore=typeof sessionStorage==='undefined'?localStorage:sessionStorage;
      if(tabStore!==localStorage) {
        for(const key of [IDENTITY_KEY,STORAGE_KEY]) {
          const old=localStorage.getItem(key);
          if(old&&!tabStore.getItem(key)){tabStore.setItem(key,old);localStorage.removeItem(key);}
        }
      }
      try { const savedIdentity=JSON.parse(tabStore.getItem(IDENTITY_KEY)||'null'); identityToken=savedIdentity?.token||'';currentMember=savedIdentity?.member||''; } catch (_) {}

      const initialState = () => ({version:1,stage:1,role:'author',view:'workspace',items:[],removed:[],selected:'A-01',events:[],generated:false,scanOutcome:'success',payload:'batch',integration:null,failureSeen:false,scanError:false,receiverMember:''});
      let state = initialState();
      let scanning = false, scanLog = [], modalType = null, lastFocus = null, toastTimer = null;
      const app = document.getElementById('app');
      const overlay = document.getElementById('overlay');
      function restore() {
        try {
          const saved = JSON.parse(tabStore.getItem(STORAGE_KEY));
          const valid = saved && saved.version===1 && [1,2,3,4].includes(saved.stage)
            && ['author','receiver'].includes(saved.role) && ['workspace','sources','output','history'].includes(saved.view)
            && Array.isArray(saved.items) && Array.isArray(saved.removed) && Array.isArray(saved.events)
            && saved.items.every(item => item && typeof item.id==='string' && typeof item.title==='string'
              && ['uncertain','verified','mismatch'].includes(item.status) && typeof item.evidence==='string');
          if (valid) state = {...initialState(),...saved};
        } catch (_) { /* Storage may be unavailable for local files or private browsing. */ }
      }
      function persist() {try {
        if(currentMember&&state.backendSession&&state.backendAccess==='author'&&state.backendToken){
          tabStore.setItem('author-ref-'+currentMember,JSON.stringify({backendSession:state.backendSession,backendToken:state.backendToken}));
        }
        tabStore.setItem(STORAGE_KEY,JSON.stringify(state));} catch (_) {}}
      function event(text,role=state.role) {
        state.events.push({text,role,time:new Date().toLocaleTimeString('zh-TW',{hour12:false,hour:'2-digit',minute:'2-digit'})});
      }
      function toast(text) {
        const node=document.getElementById('toast');node.textContent=text;node.classList.add('visible');
        clearTimeout(toastTimer);toastTimer=setTimeout(()=>node.classList.remove('visible'),3500);
      }
      const counts = () => ({total:state.items.length,reviewed:state.items.filter(i=>i.reviewed).length,
        verified:state.items.filter(i=>i.status==='verified').length,mismatch:state.items.filter(i=>i.status==='mismatch').length,
        uncertain:state.items.filter(i=>i.status==='uncertain').length});
      const selectedItem = () => state.items.find(i=>i.id===state.selected) || state.items[0];
      const allReviewed = () => state.items.length>0 && state.items.every(i=>i.reviewed);
      const hasSeenFailure = () => state.failureSeen || state.integration==='batch';
      const recordedCount = () => state.items.filter(item=>item.evidence.trim()).length;
      function guidance() {
        if(scanning)return {chapter:2,title:'正在整理交接草稿',description:'稍等一下，完成後會進入作者審查。',caption:'固定合成輸入，不呼叫模型 API。',action:'',label:''};
        if(!state.generated) {
          if(state.scanError)return {chapter:2,title:backendReady?'掃描未完成，請檢查錯誤資訊':'模型逾時，先保留已找到的線索',description:backendReady?'確認檔案、後端環境變數與模型連線後重試；下方會顯示可用的邊界資訊。':'這次沒有產生部分文件。可以重試正常回應，或查看下方保留的資料邊界。',caption:backendReady?'失敗時不會建立部分 HANDOFF.md。':'這是預設的 API 失敗展示。',action:'retry-scan',label:backendReady?'重試掃描':'重試正常回應'};
          if(!hasSeenFailure())return {chapter:1,title:'先看看交接後，程式為什麼壞掉',description:'開發時一次一筆資料；接收端一次補送 120 筆。按下按鈕，重現這個整合落差。',caption:backendReady?'由本機 Python 執行固定的合成範例。':'前端模擬執行，不會真的執行 Python。',action:'show-failure',label:'模擬批次執行'};
          if(state.role!=='author')return {chapter:2,title:'換開發者把隱藏假設整理出來',description:'剛才的錯誤來自輸入型別不同。現在由開發者 A 產生交接草稿。',caption:'接收者稍後再用樣本回答問題。',action:'resume-author',label:'切換至開發者 A'};
          return {chapter:2,title:'把剛才的失敗，轉成可以問清楚的問題',description:'掃描示範來源，產生待審查草稿。AI 只提出問題，作者決定是否保留。',caption:backendReady?'在上方選擇固定測試輸出或真實 Gemini；自選檔案會使用 Gemini。':'掃描回應可在下方切換為 API 逾時。',action:'scan',label:'模擬掃描並產生草稿'};
        }
        const c=counts();
        if(state.stage===2) {
          if(state.role!=='author')return {chapter:3,title:'這一步先由開發者審查',description:'確認哪些問題有根據，移除誤報，再交給接收者驗證。',caption:`作者已審查 ${c.reviewed} / ${c.total} 項。`,action:'resume-author',label:'切換至開發者 A'};
          if(!c.total)return {chapter:3,title:'清單已空白，可以補上你發現的問題',description:'新增一個人工項目，清楚寫出來源、問題與驗證方式，再交給接收者。',caption:'人工項目使用 H- 編號。',action:'add',label:'新增人工項目'};
          if(allReviewed())return {chapter:3,title:'作者審查完成，換接收者回答',description:'保留的項目已經過作者檢查；現在請接收者根據環境樣本記錄結果。',caption:`已審查 ${c.reviewed} 項，移除 ${state.removed.length} 項。`,action:'handoff',label:'交給接收者 B'};
          const current=selectedItem();const next=state.items.find(item=>!item.reviewed);
          if(current&&!current.reviewed)return {chapter:3,title:`檢查 ${current.id}：${current.title}`,description:current.id==='A-04'?'這是本地顏色設定造成的示範誤報。檢查來源後，可以移除此項並留下理由。':'先對照來源程式，再決定保留、修改或移除這個問題。保留不代表假設已被驗證。',caption:`作者已審查 ${c.reviewed} / ${c.total} 項。`,action:'focus-review',label:'查看這一項'};
          return {chapter:3,title:`已保留 ${current?.id||'目前項目'}，繼續檢查下一項`,description:`下一項是 ${next.id}「${next.title}」。逐項審查完成後，才能交給接收者。`,caption:`作者已審查 ${c.reviewed} / ${c.total} 項。`,action:'next-review',label:`審查 ${next.id}`};
        }
        if(state.view==='output'||state.stage===4)return {chapter:5,title:'把問題、證據和待辦一起交出去',description:c.mismatch||c.uncertain?`還有 ${c.mismatch} 項不符、${c.uncertain} 項待確認。匯出會保留這些狀態，方便後續修正。`:'目前保留項目均已人工標為符合。匯出記錄仍會註明合成資料與展示限制。',caption:'下載的是本次操作結果，不是固定範本。',action:state.view==='output'?'download-markdown':'finish',label:state.view==='output'?'下載交接 Markdown':'查看交接文件'};
        if(state.backendSession&&state.backendAccess==='author'&&state.backendShared)return {chapter:4,title:'清單已交出，等待接收者留下證據',description:'系統已通知指定接收者；他可以從站內收件匣開啟交接並驗證。此頁閒置時會更新結果。',caption:`已記錄 ${recordedCount()} / ${c.total} 項；不符與待確認仍需後續處理。`,action:recordedCount()===c.total?'finish':'share',label:recordedCount()===c.total?'查看交接文件':'重新送出交接通知'};
        if(state.role!=='receiver')return {chapter:4,title:'現在輪到接收者提供證據',description:'由接收者 B 選擇符合、不符或待確認，並寫下樣本來源與具體結果。',caption:`已記錄 ${recordedCount()} / ${c.total} 項。`,action:'resume-receiver',label:'切換至接收者 B'};
        const pending=state.items.find(item=>!item.evidence.trim());
        if(pending) {
          const current=selectedItem();const target=current&&!current.evidence.trim()?current:pending;
          return {chapter:4,title:`用證據回答 ${target.id} 的問題`,description:'先選狀態，再填「來源＋看到的結果」。可以參考樣本，閱讀後由你儲存。',caption:`已記錄 ${recordedCount()} / ${c.total} 項。選「待確認」也可以留下目前的發現。`,action:'focus-evidence',label:`${current?.id===target.id?'填寫':'前往'} ${target.id} 的證據`};
        }
        return {chapter:4,title:'驗證紀錄已整理好，可以查看交接文件',description:`${c.total} 個保留項目都已留下證據。後續仍要處理 ${c.mismatch} 項不符與 ${c.uncertain} 項待確認。`,caption:'有記錄不代表問題已修好；文件會如實保留未解決狀態。',action:'finish',label:'查看交接文件'};
      }
      function flowGuide() {
        const g=guidance();
        return `<section class="flow-guide" aria-label="目前操作與下一步"><div class="flow-content"><div class="flow-kicker">第 ${g.chapter} 幕 / 共 5 幕 <span>·</span> ${state.role==='author'?'開發者 A':'接收者 B'}</div><h2 class="flow-title">${esc(g.title)}</h2><p class="flow-description">${esc(g.description)}</p>${!state.generated&&state.integration==='batch'?`<div class="flow-outcome" role="status">${icon('alert')}<span><strong>模擬整合失敗 · TypeError</strong><span class="mono">consumer.py:7 · 陣列無法用 device_id 索引讀取</span></span></div>`:''}<div class="flow-caption">${icon('info')} ${esc(g.caption)}</div></div><div class="flow-action">${g.action?button(g.action,esc(g.label)+' '+icon('arrow'),'primary',scanning):'<span class="pill green">模擬掃描中…</span>'}</div></section>`;
      }
      const statusName = {uncertain:'待確認',verified:'符合',mismatch:'不符'};
      const statusPill = item => `<span class="status ${item.status}"><span class="dot"></span>${statusName[item.status]}</span>`;
      const button = (action,label,kind='',disabled=false,extra='') => `<button type="button" class="button ${kind}" data-action="${action}" ${disabled?'disabled':''} ${extra}>${label}</button>`;
      const codeBlock = (line=0) => `<div class="code code-padded" aria-label="合成來源 consumer.py">${sourceLines.map((text,i)=>`<div class="code-line ${i+1===line?'highlight':''}"><span class="code-number">${i+1}</span><span class="code-text">${esc(text)||' '}</span></div>`).join('')}</div>`;
      let fullSourceId='';
      function renderSourceSnippet(source,item,full=false) {
        const lines=source.text.replace(/\r\n?/g,'\n').split('\n');
        if(lines.length>1&&lines.at(-1)==='')lines.pop();
        const cited=Number(item.line),valid=Number.isInteger(cited)&&cited>=1&&cited<=lines.length;
        const start=full||!valid?0:Math.max(0,cited-6);
        const end=full||!valid?lines.length:Math.min(lines.length,cited+5);
        return `<div class="source-context-toolbar"><span>${valid?`引用第 <strong>${cited}</strong> 行 · ${full?'完整檔案':`顯示 ${start+1}–${end} 行`}`:'引用行號超出範圍，請核對'} / 共 ${lines.length} 行</span>${button('toggle-source',full?'只看附近行數':'查看完整檔案','small quiet')}</div>
          <div class="source-code-view" role="region" tabindex="0" aria-label="${esc(item.file)}，引用第 ${esc(item.line)} 行"><div class="source-code-lines">${lines.slice(start,end).map((text,i)=>`<div class="source-code-line ${valid&&start+i+1===cited?'is-cited':''}" ${valid&&start+i+1===cited?'aria-current="true"':''}><span class="source-line-number">${start+i+1}</span><code>${esc(text)||' '}</code></div>`).join('')}</div></div><p class="source-citation-note">醒目行為此項引用的位置；行號由草稿提供，請對照上下文審查。</p>`;
      }
      function itemSource(item) {
        const source=backendFiles.find(f=>f.path===item.file)||(item.file==='consumer.py'?{path:item.file,text:sourceLines.join('\n')}:null);
        if(!source)return `<p class="note">無法載入來源 ${esc(item.file)}:${esc(item.line)}。請確認檔名與引用行號。</p>`;
        return renderSourceSnippet(source,item,fullSourceId===item.id);
      }
      function topbar() {
        const unread=inboxNotifications.filter(n=>!n.read).length;
        return `<header class="topbar"><div class="row"><div class="brand"><span class="brand-mark">${icon('logo')}</span>handoff<span style="color:#9cac8d">.</span></div><div class="top-context">Workspace <span style="margin:0 9px;color:#c2cbbc">/</span> <strong>Mock → Real</strong></div></div><div class="row top-actions"><span class="pill orange"><span class="dot"></span>${state.backendSession?(state.backendMode==='gemini'?'Gemini 實際草稿':'Python 實跑 · 測試輸出'):'互動原型 · 合成情境'}</span>${button('guide',icon('play')+' 展示導覽','quiet')}${backendReady&&currentMember?button('notifications',icon('file')+' 通知'+(unread?` (${unread})`:''),'quiet'):''}${backendReady?button('login',currentMember?esc(members.find(m=>m.id===currentMember)?.name||currentMember)+' · 切換帳號':'登入','quiet'):''}${backendReady&&currentMember?button('logout','登出','small'):'<span class="avatar" aria-label="Group 23">G23</span>'}</div></header>`;
      }
      function sidebar() {
        const nav=(key,name,ico,count='')=>`<button type="button" class="nav-link ${state.view===key?'active':''}" data-action="view" data-value="${key}" ${state.view===key?'aria-current="page"':''}>${icon(ico)}${name}${count?`<span class="nav-count">${count}</span>`:''}</button>`;
        return `<aside class="sidebar"><div class="project-label"><div class="project-badge">${icon('folder')}</div><div class="eyebrow">Current project</div><strong>Stream sensor</strong><span class="muted small">模擬環境 → 真實資料交接</span></div><nav aria-label="工作區">${nav('workspace','交接工作區','grid',state.generated?String(state.items.length).padStart(2,'0'):'')}${nav('sources','來源與樣本','code')}${nav('output','交接文件','file')}${nav('history','操作紀錄','clock',state.events.length?String(state.events.length):'')}</nav><div class="side-section eyebrow">Selected files</div>${backendReady?backendFiles.map(f=>`<div class="side-file">${icon('file')} ${esc(f.path)}</div>`).join(''):`<div class="side-file">${icon('file')} consumer.py</div><div class="side-file">${icon('file')} fixtures/mock.json</div><div class="side-file skipped">${icon('file')} .env.example <span class="lock">${icon('lock')}</span></div>`}<div class="sidebar-bottom"><div class="local-card"><div class="local-indicator"><span class="dot"></span>本機互動展示</div><div class="small">${backendReady?'Python 實際執行。<br>是否呼叫 Gemini 由模型選項決定。':'合成資料，不呼叫模型。<br>角色切換僅作用於此頁面。'}</div></div><div class="side-footer">GROUP 23 · CSIC30216 · FALL 2026</div></div></aside>`;
      }
      function pageHeading() {
        const titles={workspace:['把假設，交代清楚。','整合之前，先讓兩邊對資料有同一份理解。'],sources:['同一段程式，兩種資料。','左邊是開發時的假設，右邊是接收端的合成樣本。'],output:['一份可以帶走的交接。','把確認結果、證據與尚未解決的問題一起留下來。'],history:['讓每一次確認，都有跡可循。','這裡記錄本次展示中的人工操作，不代表正式的 Git 歷史。']};
        const [title,sub]=titles[state.view];
        return `<div class="breadcrumb">Workspace ${icon('chevron')} Stream sensor ${icon('chevron')} <span>${state.view==='workspace'?'交接工作區':state.view==='sources'?'來源與樣本':state.view==='output'?'交接文件':'操作紀錄'}</span></div><div class="heading"><div><h1>${title}</h1><p>${sub}</p></div><div class="heading-actions"><div class="role-switch" aria-label="切換展示角色"><button type="button" data-action="role" data-value="author" ${state.backendAccess==='receiver'?'disabled':''} class="${state.role==='author'?'active':''}" aria-pressed="${state.role==='author'}">${icon('code')} 開發者 A</button><button type="button" data-action="role" data-value="receiver" class="${state.role==='receiver'?'active':''}" aria-pressed="${state.role==='receiver'}">${icon('user')} 接收者 B</button></div>${button('reset',icon('reset'),'icon-only',scanning,'aria-label="重新開始展示" title="重新開始展示"')}</div></div>`;
      }
      function mobileNav() {
        return `<nav class="mobile-nav" aria-label="手機版工作區">${[['workspace','工作區','grid'],['sources','來源與樣本','code'],['output','交接文件','file'],['history','操作紀錄','clock']].map(([key,title,ico])=>`<button type="button" data-action="view" data-value="${key}" class="${state.view===key?'active':''}" ${state.view===key?'aria-current="page"':''}>${icon(ico)}${title}</button>`).join('')}</nav>`;
      }
      function steps() {
        const chapter=guidance().chapter;
        return `<div class="steps" aria-label="交接進度">${[['失敗情境','PROBLEM'],['產生草稿','DRAFT'],['作者審查','REVIEW'],['接收者驗證','VERIFY'],['匯出交接','HANDOFF']].map(([title,en],i)=>`<div class="step ${chapter===i+1?'active':chapter>i+1?'done':''}" ${chapter===i+1?'aria-current="step"':''}><span class="step-number">${chapter>i+1?icon('check'):String(i+1).padStart(2,'0')}</span><span class="step-label">${title}<small>${en}</small></span></div>`).join('')}</div>`;
      }
      function scenario() {
        return `<div class="scenario"><div class="scenario-icon">${icon('branch')}</div><div class="scenario-text"><strong>開發時每次一筆；斷線恢復後，一次補送 120 筆。</strong><p>開發者掌握程式，接收者掌握環境。把隱藏的落差放到同一張清單上。</p></div><span class="scenario-tag">SYNTHETIC SCENARIO / 01</span></div>`;
      }
      function metrics() {
        const c=counts();
        const data=backendReady&&!state.generated?[[backendFiles.length,'目前來源檔案','file',''],['120','獨立合成批次情境','activity',''],[state.backendSkipped?.length??'—','本次過濾略過（掃描後）','shield','']]:state.generated?[[c.uncertain,'待接收者確認','clock','uncertain'],[c.mismatch,'已發現環境落差','flag','mismatch'],[c.verified,'已有人工確認','check','verified']]:[['02','送入模擬掃描的檔案','file',''],['120','接收端合成樣本筆數','activity',''],['01','依示範規則略過的檔案','shield','']];
        return `<div class="metrics">${data.map(([n,label,ico,attr])=>`<div class="metric"><div class="metric-icon">${icon(ico)}</div><div><div class="metric-value" ${attr?`data-count="${attr}"`:''}>${/^\d+$/.test(String(n))?String(n).padStart(2,'0'):esc(n)}</div><div class="metric-label">${label}</div></div><span class="metric-note">${state.generated?'本次展示':backendReady?'實際輸入／示範情境':'示範設定'}</span></div>`).join('')}</div>`;
      }
      function samplePanel() {
        const isBatch=state.payload==='batch';
        const shown=isBatch?JSON.stringify(batch.slice(0,2),null,2):JSON.stringify(single,null,2);
        return `<section class="panel"><div class="panel-head between"><div><h2>${icon('user')} 接收者 B 的環境</h2><p>選擇合成 payload，觀察資料型別落差。</p></div><span class="pill gray">合成樣本</span></div><div class="panel-body"><div class="between"><span class="eyebrow">Incoming payload</span><div class="data-switch" aria-label="資料樣本"><button type="button" data-action="payload" data-value="single" class="${!isBatch?'active':''}" aria-pressed="${!isBatch}">單筆</button><button type="button" data-action="payload" data-value="batch" class="${isBatch?'active':''}" aria-pressed="${isBatch}">批次 · 120 筆</button></div></div><pre class="sample-box">${esc(shown)}${isBatch?'\n// 顯示前 2 筆；下載可取得完整 120 筆。':''}</pre><div class="sample-summary">${icon('info')}${isBatch?'陣列 · 120 筆 · 第 17 筆 value 為 null':'物件 · 1 筆 · value 為有效數值'}</div><div class="between"><span class="small muted" style="font-size:10px">模擬 consume(payload) 的結果</span>${button('integration',icon('play')+' 模擬執行','small')}</div>${state.integration?`<div class="integration-result ${state.integration==='single'?'success':''}" role="status">${state.pythonOutcome?esc(state.pythonOutcome.message)+'<br>Python 實際執行合成 consume 範例':state.integration==='batch'?'<strong>TypeError</strong> · list indices must be integers or slices, not str<br><span class="mono">consumer.py:7 → payload["device_id"]</span>':'單筆示範資料可讀取。這是 JavaScript 模擬，未執行 Python。'}${state.integration==='batch'&&!state.pythonOutcome?'<br><span class="muted">依合成程式邏輯模擬，未執行 Python。</span>':''}</div>`:''}<div class="source-download">${button('download-batch',icon('download')+' 完整批次 JSON','small quiet')}${button('sample-detail','查看第 17 筆','small quiet')}</div></div></section>`;
      }
      function preparation() {
        if (scanning) return `<section class="panel scan-progress" aria-busy="true" aria-live="polite"><div class="spinner"></div><h3>把程式假設整理成問題…</h3><p class="small muted">${backendReady?(modelMode==='gemini'?'正在呼叫 Gemini。遇到 503 時最多重試一次，請稍候。':'正在執行 Python，模型使用固定測試輸出。'):'本次為預設資料的模擬流程，不會呼叫 API。'}</p><div class="scan-log">${scanLog.map(s=>`<div>${esc(s)}</div>`).join('')}</div></section>`;
        if(backendReady)return `${state.backendError?`<div class="error-box" role="alert">${esc(state.backendError)}${(state.backendHits||[]).map(h=>`<div>${esc(h.file)}:${h.line} [${esc(h.kind)}]</div>`).join('')}</div>`:''}${actualSources()}<section class="panel"><div class="panel-body"><h2>執行完整 Python 流程</h2><p>collect → split_sensitive → detect → draft → writer.write → writer.parse</p><p>${modelMode==='fixture'?'使用內建測試程式與固定模型輸出，不會呼叫 Gemini。':'選取的文字檔將經敏感檔案過濾後送至 Gemini；未選檔案時使用內建測試程式。'}</p>${button('scan',icon('spark')+' 掃描並建立 HANDOFF.md','primary',state.role!=='author')}<p class="note">這裡的掃描會在 Python 實際執行。下方單筆／批次範例是獨立的合成失敗情境。</p></div></section><div style="margin-top:20px">${samplePanel()}</div>`;
        return `${state.backendError?`<div class="error-box" role="alert">${esc(state.backendError)}</div>`:''}${state.scanError&&!backendReady?`<div class="error-box" role="alert"><strong>模擬模型逾時 · 未產生交接草稿</strong><p>沒有寫入部分文件。保留模擬偵測到的邊界：<span class="mono">consumer.py:5 [boundary]</span>，可供人工整理。</p><p>切回「正常回傳」後，可以重新模擬掃描。</p></div>`:''}<div class="preparation"><section class="panel"><div class="panel-head between"><div><h2>${icon('code')} 開發者 A 的專案</h2><p>用單筆 mock 開發的感測器接收程式。</p></div><span class="pill green">Python</span></div><div class="panel-body"><div class="eyebrow">Input selection · 固定示範檔案</div>${[['consumer.py','Python source · 10 lines',false],['fixtures/mock.json','JSON fixture · one observation',false],['.env.example','合成檔名示範 · 整份略過',true]].map(([name,desc,skip])=>`<div class="file-row"><span class="file-icon">${icon(skip?'lock':'file')}</span><div class="file-info"><strong class="mono">${name}</strong><small>${desc}</small></div>${skip?'<span class="pill gray">已排除</span>':`<span class="check-box">${icon('check')}</span>`}</div>`).join('')}<div class="section-label">consumer.py <span class="muted" style="font-weight:400">/ 合成範例，可在「來源與樣本」下載</span></div>${codeBlock()}<div class="scan-footer"><label class="small muted" style="font-size:10px">模擬回應 <select id="scan-outcome" aria-label="模擬模型回應"><option value="success" ${state.scanOutcome==='success'?'selected':''}>正常回傳</option><option value="timeout" ${state.scanOutcome==='timeout'?'selected':''}>API 逾時</option></select></label>${button('scan',icon('spark')+' 模擬掃描並產生草稿','primary',state.role!=='author')}</div><p class="inline-notice">${state.role!=='author'?'切換至「開發者 A」開始掃描。':'固定合成輸入與預設草稿；本頁不會讀取你的檔案或呼叫 Gemini。'}</p></div></section>${samplePanel()}</div>`;
      }
      function itemCards() {
        return `<div class="items">${state.items.map(item=>`<button type="button" class="item-card ${selectedItem()?.id===item.id?'selected':''}" data-action="select" data-value="${esc(item.id)}" aria-pressed="${selectedItem()?.id===item.id}"><span class="item-top"><span class="item-id">${esc(item.id)}</span>${state.stage===2?`<span class="pill ${item.reviewed?'green':'gray'}">${item.reviewed?'已保留':'待審查'}</span>`:statusPill(item)}</span><h3>${esc(item.title)}</h3><span class="item-file">${esc(item.file)}:${item.line}</span><span class="item-bottom"><span class="category">${esc(item.label)}</span><span>${state.stage>=3?(item.evidence?icon('check')+' 已記錄證據':icon('clock')+' 尚未記錄'):(item.reviewed?icon('check')+' 已審查':icon('clock')+' 待作者審查')}</span></span></button>`).join('')}${state.role==='author'?`<button type="button" class="add-card" data-action="add">${icon('plus')} 人工新增項目 <span class="mono">H-</span></button>`:''}</div>`;
      }
      function detail() {
        const item=selectedItem();
        if(!item)return '<div class="empty-card">目前沒有保留的項目。切換開發者後，可人工新增一個項目。</div>';
        const c=counts();
        return `<section class="panel detail"><div class="panel-head"><div class="between"><span class="row"><span class="item-id">${esc(item.id)}</span><span class="category">${esc(item.label)}</span><span class="pill gray" style="font-size:9px">${item.addedBy==='human'?'人工新增':state.backendMode==='gemini'?'Gemini 草稿':'測試輸出'}</span></span>${state.role==='author'?`<span class="row" style="gap:3px">${button('edit',icon('edit')+' 編輯','quiet small')}${button('remove',icon('trash')+' 移除此項','quiet small danger')}</span>`:statusPill(item)}</div><h2 class="detail-title">${esc(item.title)}</h2><div class="detail-source">${icon('code')}<span class="mono">${esc(item.file)}:${item.line}</span><span>·</span>資料邊界 ${icon('chevron')} ${esc(item.category)}</div></div><div class="detail-body"><details class="source-disclosure" open><summary>${icon('code')} 查看來源程式 <span class="mono">${esc(item.file)}:${item.line}</span></summary>${itemSource(item)}</details><p class="detail-description">${esc(item.assumption)}</p><div class="question"><strong>ASK THE RECEIVING ENGINEER</strong>${esc(item.question)}</div><div class="impact">${icon('alert')}<span>${esc(item.impact)}</span></div>${state.role==='author'?`<div class="review-box"><div><strong>${item.reviewed?'已由開發者確認':'這個假設有根據嗎？'}</strong><p>檢查來源、修改內容，或移除與交接無關的誤報。</p></div>${button('review',icon(item.reviewed?'reset':'check')+(item.reviewed?' 重新審查':' 保留此項'),item.reviewed?'small':'primary small')}</div>`:`<div class="review-box"><div><strong>建議驗證方式</strong><p>${esc(item.verify)}</p></div></div>`}</div><div class="evidence-section"><h3>${icon('user')} 接收者驗證 <span class="muted" style="font-size:9px;font-weight:400;margin-left:5px">人決定結果，AI 不會代為確認。</span></h3>${state.role==='receiver'&&state.stage>=3?verificationForm(item):`<div class="evidence-readonly">${item.evidence?esc(item.evidence):'尚未記錄驗證證據。完成作者審查後，交給接收者確認。'}</div>${item.evidence?`<div class="evidence-meta"><span>接收者 B</span><span>${esc(item.evidenceType)}</span>${statusPill(item)}</div>`:''}${state.role==='receiver'?'<p class="note">作者尚未完成審查，暫時不能寫入驗證結果。</p>':''}`}</div></section>`;
      }
      function verificationForm(item) {
        return `<form id="evidence-form" data-form="evidence">
          <p class="item-guide">先判斷假設是否符合，再寫下證據。儲存後，上方會提示你下一個要確認的項目。</p>
          <fieldset class="verification-fieldset"><legend>1. 這個假設符合接收端的資料嗎？</legend>
            <div class="verification-options">${[['verified','符合','樣本支持這個假設'],['mismatch','不符','樣本與程式假設不同'],['uncertain','待確認','證據還不夠完整']].map(([value,label,help])=>`<label><input type="radio" name="status" value="${value}" ${item.status===value?'checked':''}><span>${label}<small>${help}</small></span></label>`).join('')}</div>
          </fieldset>
          <label class="field" for="evidence-type">2. 你用什麼方式確認？</label>
          <select class="field" id="evidence-type" name="evidenceType">${[['inspect_sample','檢視樣本 · inspect_sample'],['run_check','執行檢查 · run_check'],['ask_owner','詢問負責人 · ask_owner']].map(([value,label])=>`<option value="${value}" ${item.evidenceType===value?'selected':''}>${label}</option>`).join('')}</select>
          <label class="field" for="evidence-text">3. 證據與來源</label>
          <div class="evidence-template"><p>寫「資料來自哪裡」＋「看到的具體結果」。</p>${button('load-evidence',icon('file')+' 載入合成樣本證據','small',!item.sampleEvidence)}</div>
          <textarea class="field" id="evidence-text" name="evidence" required maxlength="4000" placeholder="來源：檔名、樣本位置或執行指令。&#10;結果：觀察到的型別、筆數、缺值或具體輸出。">${esc(item.evidence)}</textarea>
          <details class="evidence-hint"><summary>證據可以怎麼寫？</summary><p>${esc(item.sampleEvidence||'例如：來源為接收端提供的樣本檔，第 17 筆 value 為 null；程式直接轉換數值，沒有缺值處理。')}</p><p>這些文字是合成資料的示範證據。請閱讀內容，並自行選擇狀態；載入文字不會自動完成驗證。</p></details>
          ${item.evidence?`<div class="result-state">${icon('check')} ${esc(item.id)} 已儲存：${statusPill(item)}<span>修改後請再次儲存。</span></div>`:''}
          <div class="evidence-actions"><span class="evidence-save-note">儲存會更新清單與匯出文件。</span><button class="button primary" type="submit">${icon('check')} 記錄驗證結果</button></div><div id="evidence-error" class="form-error" role="alert"></div>
        </form>`;
      }
      function workspace() {
        if(!state.generated)return preparation();
        const c=counts();
        return `<div class="workspace-toolbar"><div><h2>交接清單 <span class="pill gray">${c.total} 項</span></h2><p>${state.role==='author'?`${c.reviewed} / ${c.total} 已完成作者審查${state.items.some(i=>i.id==='A-04')?' · A-04 是可移除的示範誤報':''}`:'依真實流程選擇狀態與證據；請針對本次掃描來源提供證據。'}</p></div><span class="pill ${state.stage===2?'orange':'green'}">${state.stage===2?'作者審查中':state.stage===3?'接收者驗證中':'已建立交接快照'}</span></div><div class="workspace">${itemCards()}${detail()}</div><div class="full-footer"><div><p>${state.stage===2?'先由作者判斷，再交給接收者驗證。':c.mismatch?`找到 ${c.mismatch} 個環境落差，交接仍有待處理項目。`:c.uncertain?`仍有 ${c.uncertain} 項待確認，尚未完成交接。`:'目前保留項目皆由接收者標為符合。'}</p><small>${state.stage===2?'需要審查所有保留項目，才能交給接收者。':'驗證狀態只代表本次合成資料展示，不能作為使用者研究結果。'}</small></div>${state.stage===2?button('handoff',icon('users')+' 交給接收者 '+icon('arrow'),'primary',!allReviewed()||state.role!=='author'):button('finish',icon('file')+' 查看交接文件 '+icon('arrow'),'primary')}</div>`;
      }
      function sourcesView() {
        if(state.backendSession)return actualSources()+samplePanel();
        return `<div class="source-grid"><section class="panel"><div class="panel-head"><h2>${icon('code')} consumer.py</h2><p>固定的合成 Python 範例；本頁不執行此檔案。</p></div><div class="panel-body">${codeBlock()}<div class="section-label">fixtures/mock.json</div><pre class="sample-box">${esc(JSON.stringify(single,null,2))}</pre><div class="source-download">${button('download-source',icon('download')+' consumer.py','small')}${button('download-mock',icon('download')+' mock.json','small')}</div></div></section>${samplePanel()}</div>`;
      }
      function markdown() {
        if(state.backendSession && backendMarkdown)return backendMarkdown;
        const c=counts();
        const safe = value => String(value??'').replace(/[\r\n]+/g,' ').trim();
        const lines=['# HANDOFF — Stream sensor (interactive demo)','','> 互動展示／合成資料／非實際 CLI 或模型執行結果。',
          '> 本頁角色操作不代表跨裝置同步，也不是使用者研究或效能評估證據。','',
          '## 掃描範圍','- consumer.py','- fixtures/mock.json','- 略過 .env.example（示範規則）','',
          '## 狀態統計',`uncertain ${c.uncertain} | verified ${c.verified} | mismatch ${c.mismatch}`,'',
          `交接狀態：${c.total===0?'尚未建立清單':c.mismatch||c.uncertain?'仍有待處理項目':'本次保留項目皆已人工確認；僅適用於合成樣本'}`,'',
          '## 項目'];
        for (const item of state.items) lines.push('',`### ${safe(item.id)} — ${safe(item.title)}`,
          `- assumption: ${safe(item.assumption)}`,`- file: ${safe(item.file)}`,`- line: ${item.line}`,
          `- category: ${safe(item.category)}`,`- question: ${safe(item.question)}`,`- impact: ${safe(item.impact)}`,
          `- evidence_wanted: ${safe(item.verify)}`,`- verify_type: ${safe(item.evidenceType)}`,`- verify_step: ${safe(item.verify)}`,
          `- status: ${item.status}`,`- evidence: ${safe(item.evidence)}`,`- added_by: ${item.addedBy}`,`- author_reviewed: ${item.reviewed?'yes':'no'}`);
        lines.push('','## 作者審查紀錄');
        if(!state.removed.length)lines.push('- 尚未移除項目。');
        for(const item of state.removed)lines.push(`- 移除 ${safe(item.id)}：${safe(item.title)}。理由：${safe(item.reason)}`);
        lines.push('','## 本頁操作紀錄');
        for(const e of state.events)lines.push(`- ${safe(e.time)} ${e.role==='author'?'開發者 A':'接收者 B'}：${safe(e.text)}`);
        lines.push('','## 限制','此示範文件不是 writer.py 的相容性測試；格式含展示專用欄位，未承諾能由正式 parser 讀回。',
          '本次沒有執行 Python、呼叫 Gemini、量測協作成效或驗證正式 main 的端到端流程。','');
        return lines.join('\n');
      }
      let markdownView='preview';
      // Render the Markdown constructs used by writer.py; raw HTML stays text.
      function renderMarkdown(text) {
        const inline=value=>{
          const tokens=String(value).split(/(`[^`]+`|\*\*[^*]+\*\*)/g);
          return tokens.map(token=>token.startsWith('`')&&token.endsWith('`')?'<code>'+esc(token.slice(1,-1))+'</code>':token.startsWith('**')&&token.endsWith('**')?'<strong>'+esc(token.slice(2,-2))+'</strong>':esc(token)).join('');
        };
        const cells=line=>{
          let values=[],part='',escaped=false;
          for(const ch of line.trim().replace(/^\|/,'').replace(/\|$/,'')) {
            if(escaped){part+='\\'+ch;escaped=false;}
            else if(ch==='\\')escaped=true;
            else if(ch==='|'){values.push(part.trim().replace(/\\\|/g,'|'));part='';}
            else part+=ch;
          }
          if(escaped)part+='\\';values.push(part.trim().replace(/\\\|/g,'|'));return values;
        };
        const lines=String(text).replace(/\r\n?/g,'\n').split('\n');
        const html=[];let paragraph=[],list=null,quote=[],code=null;
        function flushParagraph(){if(paragraph.length){html.push('<p>'+inline(paragraph.join(' '))+'</p>');paragraph=[];}}
        function flushQuote(){if(quote.length){html.push('<blockquote>'+quote.map(line=>'<p>'+inline(line)+'</p>').join('')+'</blockquote>');quote=[];}}
        function closeList(){if(list){html.push('</'+list+'>');list=null;}}
        for(let i=0;i<lines.length;i++) {
          const line=lines[i];
          if(/^\s*```/.test(line)){
            flushParagraph();flushQuote();closeList();
            if(code!==null){html.push('<pre><code>'+esc(code.join('\n'))+'</code></pre>');code=null;}else code=[];
            continue;
          }
          if(code!==null){code.push(line);continue;}
          if(!line.trim()){flushParagraph();flushQuote();closeList();continue;}
          const heading=line.match(/^(#{1,6})\s+(.+)$/);
          if(heading){flushParagraph();flushQuote();closeList();const level=heading[1].length;html.push('<h'+level+'>'+inline(heading[2])+'</h'+level+'>');continue;}
          if(line.includes('|')&&i+1<lines.length&&/^\s*\|?\s*:?-{3,}/.test(lines[i+1])&&cells(lines[i+1]).every(c=>/^:?-{3,}:?$/.test(c))){
            flushParagraph();flushQuote();closeList();const headers=cells(line);i++;
            const rows=[];
            while(i+1<lines.length&&lines[i+1].trim()&&lines[i+1].includes('|'))rows.push(cells(lines[++i]));
            html.push('<div class="md-table-scroll"><table><thead><tr>'+headers.map(c=>'<th scope="col">'+inline(c)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+headers.map((_,j)=>'<td>'+inline(row[j]||'')+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>');continue;
          }
          const q=line.match(/^>\s?(.*)$/);
          if(q){flushParagraph();closeList();quote.push(q[1]);continue;}
          flushQuote();
          const bullet=line.match(/^\s*([-*+]\s+|\d+\.\s+)(.*)$/);
          if(bullet){flushParagraph();const type=/^\d/.test(bullet[1])?'ol':'ul';if(list!==type){closeList();html.push('<'+type+'>');list=type;}html.push('<li>'+inline(bullet[2])+'</li>');continue;}
          if(/^\s*(---+|\*\*\*+)\s*$/.test(line)){flushParagraph();closeList();html.push('<hr>');continue;}
          closeList();paragraph.push(line.trim());
        }
        flushParagraph();flushQuote();closeList();if(code!==null)html.push('<pre><code>'+esc(code.join('\n'))+'</code></pre>');
        return html.join('');
      }
      function outputView() {
        if(!state.generated)return `<section class="panel"><div class="panel-body empty-card">${icon('file')}<p>先產生草稿，完成作者審查與接收者驗證。</p>${button('workspace','回到交接工作區','primary')}</div></section>`;
        const c=counts();
        return `<div class="output-grid"><section class="panel"><div class="panel-head between"><div><h2>${icon('file')} ${state.backendSession?'HANDOFF.md':'HANDOFF_demo.md'}</h2><p>${state.backendSession?'正式 writer 格式 · 已儲存在 Python 後端':'依目前操作即時產生 · 展示專用格式'}</p></div>${button('copy',icon('copy')+' 複製','small')}</div><div class="document-view-switch" aria-label="交接文件顯示方式"><button type="button" data-action="markdown-view" data-value="preview" class="${markdownView==='preview'?'active':''}" aria-pressed="${markdownView==='preview'}">排版預覽</button><button type="button" data-action="markdown-view" data-value="source" class="${markdownView==='source'?'active':''}" aria-pressed="${markdownView==='source'}">Markdown 原始碼</button></div>${markdownView==='source'?`<pre class="markdown-preview">${esc(markdown())}</pre>`:`<article class="markdown-document" aria-label="交接文件排版預覽">${renderMarkdown(markdown())}</article>`}</section><div><section class="panel"><div class="panel-head"><h2>這次交接留下了什麼？</h2></div><div class="panel-body"><div class="summary-row"><span>保留項目</span><strong class="mono">${c.total}</strong></div><div class="summary-row"><span>作者已審查</span><strong class="mono">${c.reviewed} / ${c.total}</strong></div><div class="summary-row"><span>接收者確認符合</span><span class="pill green">${c.verified}</span></div><div class="summary-row"><span>已發現不符</span><span class="pill red">${c.mismatch}</span></div><div class="summary-row"><span>仍待確認</span><span class="pill orange">${c.uncertain}</span></div><div class="summary-row"><span>作者移除項目</span><strong class="mono">${state.removed.length}</strong></div><p class="note">${c.total===0?'清單為空，不能判定交接完成。':c.mismatch||c.uncertain?'清單已留下落差與證據，仍需要後續修正或確認。':'目前所有保留項目都已人工標為符合；不能推論清單沒有遺漏。'}</p>${button('download-markdown',icon('download')+' 下載 Markdown','primary',false,'style="width:100%"')}<p class="note">${state.backendSession?'下載後可由正式 writer.parse 讀回。模式標記會註明固定測試輸出或 Gemini 推論。':'匯出內容會保留「合成資料／互動展示」標記。這些計數不是評估結果。'}</p></div></section><div style="margin-top:14px">${button('workspace',icon('arrow')+' 繼續審查與驗證','quiet')}</div></div></div>`;
      }
      function historyView() {
        return `<section class="panel"><div class="panel-head between"><div><h2>${icon('clock')} 本次展示紀錄</h2><p>${state.backendSession?'共用交接的操作紀錄；角色標記不代表實名身分驗證。':'僅保存在此瀏覽器；不是正式系統的稽核紀錄。'}</p></div><span class="pill gray">${state.events.length} events</span></div><div class="panel-body">${state.events.length?state.events.slice().reverse().map(e=>`<div class="audit-entry"><time>${esc(e.time)}</time><span class="audit-role">${e.role==='author'?'開發者 A':'接收者 B'}</span><p>${esc(e.text)}</p></div>`).join(''):'<div class="empty-card">尚未開始展示。回到交接工作區進行模擬掃描。</div>'}</div></section>`;
      }
      function render() {
        app.innerHTML=topbar()+`<div class="shell">${sidebar()}<main>${pageHeading()}${mobileNav()}${backendControls()}${sharedControls()}${steps()}${state.view==='workspace'?flowGuide()+(state.generated?actualSources():'')+metrics()+workspace():state.view==='sources'?sourcesView():state.view==='output'?flowGuide()+outputView():historyView()}<footer class="page-footer"><span class="row" style="gap:5px">${icon('shield')}${backendReady?'本機 Python 後端 · key 僅由後端環境變數讀取':'離線合成展示 · 不呼叫 API'}</span><span class="footer-brand">Built for better handoffs <span style="margin:0 6px;color:#c4ccba">/</span> Group 23</span></footer></main></div>`;
        if(fullSourceId===selectedItem()?.id) {
          const viewport=document.querySelector?.('.source-code-view');
          const cited=viewport?.querySelector?.('.is-cited');
          if(viewport&&cited)viewport.scrollTop=Math.max(0,cited.offsetTop-viewport.clientHeight/2+cited.clientHeight/2);
        }
      }
      function closeModal() {overlay.innerHTML='';modalType=null;lastFocus?.focus();lastFocus=null;}
      function modal(type,title,body) {
        lastFocus=document.activeElement;modalType=type;
        overlay.innerHTML=`<div class="modal-backdrop"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title" tabindex="-1"><div class="modal-head between"><h2 id="modal-title">${title}</h2>${button('close',icon('close'),'quiet icon-only',false,'aria-label="關閉視窗"')}</div><div class="modal-body">${body}</div></section></div>`;
        overlay.querySelector('input,textarea,button')?.focus();
      }
      function showGuide() {
        modal('guide','用一個交接故事，走完這個展示。',`<p class="note" style="margin-top:0">這是一個可操作的前端原型。兩個角色在同一頁切換；本機後端啟動後，掃描與驗證會透過實際 Python 模組執行；完成作者審查後可分享連結，讓另一個瀏覽器加入同一份清單。</p>${[['01','看見兩邊的落差','在「來源與樣本」或起始畫面切換單筆／批次，按「模擬執行」。'],['02','作者審查 AI 草稿','以開發者 A 進行模擬掃描。逐項檢查，移除 A-04 誤報，再按「保留此項」。'],['03','接收者用證據回答','交給接收者後，選擇不符／符合／待確認，載入合成樣本證據，再由人決定並儲存。'],['04','把交接結果帶走','開啟交接文件，下載隨操作更新的 Markdown。只要還有不符或待確認，就不顯示交接完成。']].map(([n,t,d])=>`<div class="guide-step"><span class="step-number">${n}</span><div><strong>${t}</strong><p>${d}</p></div></div>`).join('')}<div class="note">延伸展示：起始畫面將「模擬回應」改成 API 逾時，觀察失敗提示與保留的邊界資訊。所有數字皆是示範設定，不能當作評估結果。</div><div class="modal-actions">${button('close','開始操作 '+icon('arrow'),'primary')}</div>`);
      }
      function editingModal(isNew) {
        const item=isNew?{title:'',file:'consumer.py',line:7,category:'timing_batching',question:'',assumption:'',impact:'',verify:''}:selectedItem();
        if(!item)return;
        modal(isNew?'add':'edit',isNew?'新增人工項目 · H-':'修改交接草稿',`<form data-form="item"><label class="field" for="item-title">項目標題</label><input class="field" id="item-title" name="title" required maxlength="120" value="${esc(item.title)}" placeholder="你發現了什麼尚未被列出的假設？"><div class="row"><div style="flex:1"><label class="field" for="item-file">來源檔案</label><input class="field" id="item-file" name="file" required maxlength="200" value="${esc(item.file)}"></div><div style="width:85px"><label class="field" for="item-line">行號</label><input class="field" id="item-line" name="line" type="number" min="1" max="1000000" required value="${item.line}"></div></div><label class="field" for="item-category">類別</label><select class="field" id="item-category" name="category">${[['format','資料格式'],['null','缺值處理'],['units_sign','單位與正負'],['timing_batching','批次與時序'],['ordering','順序'],['volume','資料量'],['errors','錯誤處理']].map(([k,v])=>`<option value="${k}" ${item.category===k?'selected':''}>${v}</option>`).join('')}</select><label class="field" for="item-assumption">程式的假設</label><textarea class="field" id="item-assumption" name="assumption" required maxlength="1500">${esc(item.assumption)}</textarea><label class="field" for="item-question">要問接收者的問題</label><textarea class="field" id="item-question" name="question" required maxlength="1500">${esc(item.question)}</textarea><label class="field" for="item-impact">不成立時的影響</label><textarea class="field" id="item-impact" name="impact" required maxlength="1500">${esc(item.impact)}</textarea><label class="field" for="item-verify">建議驗證步驟</label><textarea class="field" id="item-verify" name="verify" required maxlength="1500">${esc(item.verify)}</textarea><div id="item-error" class="form-error" role="alert"></div><div class="modal-actions">${button('close','取消')}<button type="submit" class="button primary">${icon('check')} 儲存項目</button></div></form>`);
      }
      function download(name,text,type='text/plain;charset=utf-8') {
        const url=URL.createObjectURL(new Blob([text],{type}));const link=document.createElement('a');
        link.href=url;link.download=name;document.body.appendChild(link);link.click();link.remove();
        setTimeout(()=>URL.revokeObjectURL(url),1000);toast(`已下載 ${name}`);
      }
      function authHeaders() {
        return {...(state.backendToken?{'Authorization':'Bearer '+state.backendToken}:{}),...(identityToken?{'X-Demo-Identity':identityToken}:{})};
      }
      function loginDialog(message='') {
        const roster=members.length?members:[{id:'bonginn',name:'鐘邦郡'},{id:'x85432',name:'吳弘叡'},{id:'DanielTeng0811',name:'鄧皓澤'},{id:'Cactex',name:'方騏為'}];
        modal('login','登入 Group 23 展示帳號',`<p>選擇目前操作的人。這是展示用組員身分；存取碼不會驗證校方或 GitHub 帳號。</p><form data-form="login"><label class="field" for="login-member">組員</label><select class="field" id="login-member" name="member">${roster.map(m=>`<option value="${esc(m.id)}" ${m.id===currentMember?'selected':''}>${esc(m.name)} · ${esc(m.id)}</option>`).join('')}</select>${createKeyRequired?'<label class="field" for="login-code">展示存取碼</label><input class="field" id="login-code" name="access_code" type="password" autocomplete="current-password" required>':''}<div id="login-error" class="form-error" role="alert">${esc(message)}</div><div class="modal-actions"><button type="submit" class="button primary">登入</button></div></form>`);
      }
      function clearAccount() {
        identityToken=currentMember=createKey=backendMarkdown=fullSourceId='';
        inboxNotifications=[];uploads=[];backendFiles=clone(backendDefaultFiles);
        state=initialState();modelMode='fixture';evidenceDirty=false;
        tabStore.removeItem(IDENTITY_KEY);
        tabStore.removeItem(STORAGE_KEY);
        if(location.hash)history.replaceState(null,'',location.pathname);
        STORAGE_KEY='handoff-interactive-demo-v1';
        tabStore.removeItem(STORAGE_KEY);
        closeModal();render();
      }
      async function logout() {
        let message='已登出';
        try {await api('/api/logout',{});}
        catch(error){message='已從此頁登出。伺服器未確認撤銷登入，請重啟新版後端。';}
        clearAccount();toast(message);
        return true;
      }
      async function login(member, accessCode='') {
        try {
          const previous=identityToken;
          const response=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json',...(createKey?{'X-Create-Key':createKey}:{})},body:JSON.stringify({member,access_code:accessCode})});
          const data=await response.json();if(!response.ok)throw new Error(data.error||'登入失敗');
          if(previous){
            try {await api('/api/logout',{});} catch (_) {toast('舊登入未確認撤銷');}
            if(currentMember!==data.member)clearAccount();
          }
          createKey=accessCode;
          identityToken=data.login_token;currentMember=data.member;members=data.members;
          if(!state.backendSession&&!uploads.length){
            const ref=JSON.parse(tabStore.getItem('author-ref-'+currentMember)||'null');
            if(ref)Object.assign(state,ref,{backendAccess:'author'});
          }
          tabStore.setItem(IDENTITY_KEY,JSON.stringify({token:identityToken,member:currentMember}));
          closeModal();await refreshInbox(true);render();toast(`已登入：${data.name}`);
          if(state.backendSession)await connectSession();
          return true;
        } catch(error) {const node=document.getElementById('login-error');if(node)node.textContent=error.message;else toast(error.message);return false;}
      }
      async function acceptInvite() {
        const response=await fetch('/api/accept-invite',{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({session:joiningSession,invite_token:joiningToken})});
        const data=await response.json();
        if(!response.ok)throw new Error(data.error||'交接邀請無效');
        identityToken=data.login_token;currentMember=data.member;
        tabStore.setItem(IDENTITY_KEY,JSON.stringify({token:identityToken,member:currentMember}));
        await refreshInbox(true);
        return data;
      }
      async function refreshInbox(announce=false) {
        if(!backendReady||!identityToken)return false;
        try {
          const token=identityToken;
          const response=await fetch('/api/inbox',{headers:{'X-Demo-Identity':identityToken}});
          if(token!==identityToken)return false;
          if(response.status===403&&!evidenceDirty){clearAccount();toast('請重新登入');return false;}
          if(!response.ok)return false;
          const data=await response.json();
          if(token!==identityToken)return false;
          const previous=new Set(inboxNotifications.map(n=>n.id));
          inboxNotifications=data.notifications||[];
          if(announce&&inboxNotifications.some(n=>!n.read&&!previous.has(n.id)))toast('收到新的交接通知');
          const header=app.querySelector('.topbar');
          if(header&&header.querySelector('[data-action=notifications]')){
            const unread=inboxNotifications.filter(n=>!n.read).length;
            header.querySelector('[data-action=notifications]').innerHTML=icon('file')+' 通知'+(unread?' ('+unread+')':'');
          }
          if(modalType==='inbox'&&inboxNotifications.some(n=>!previous.has(n.id)))notificationDialog();
          return true;
        } catch (_) {return false;}
      }
      function notificationDialog() {
        const rows=inboxNotifications.length?inboxNotifications.map(n=>`<div class="review-box" style="margin:8px 0"><div><strong>${esc(n.summary)}</strong><p>${esc(n.created_at)} · ${n.read?'已讀':'未讀'}</p></div>${button('open-notification','檢視交接','primary small',false,`data-value="${esc(n.id)}"`)}</div>`).join(''):'<p class="note">目前沒有交接通知。</p>';
        modal('inbox','交接通知',`<p>指定給你的交接會出現在這裡。</p>${rows}<div class="modal-actions">${button('close','關閉')}</div>`);
      }
      async function openNotification(id) {
        const notification=inboxNotifications.find(n=>n.id===id);
        if(!notification?.receiver_token)return {error:'找不到可開啟的交接邀請。'};
        try {
          await api('/api/inbox/read',{notification:id});
          state=initialState();state.backendSession=notification.session;state.backendToken=notification.receiver_token;
          state.backendAccess='receiver';state.role='receiver';state.view='workspace';
          const response=await fetch('/api/session/'+encodeURIComponent(state.backendSession),{headers:authHeaders()});
          const data=await response.json();if(!response.ok)throw new Error(data.error||'無法開啟交接');
          applyShared(data);state.role='receiver';state.view='workspace';closeModal();await refreshInbox(true);render();return true;
        } catch(error) {toast(error.message);return {error:error.message};}
      }
      async function api(path, body) {
        const response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json',...authHeaders(),...(createKey?{'X-Create-Key':createKey}:{})},body:JSON.stringify(body)});
        const data=await response.json();
        if(!response.ok){const error=new Error(data.error||'後端執行失敗');error.details=data;error.status=response.status;throw error;}
        return data;
      }
      function applyShared(data) {
        const selected=state.selected, view=state.view;
        state.items=data.items.map(i=>({...i,title:i.assumption,label:i.category,
          reviewed:(data.reviewed_ids||[]).includes(i.id),addedBy:i.added_by,
          evidenceType:i.verify_type,verify:i.verify_step,sampleEvidence:''}));
        state.backendSession=data.session;state.backendRevision=data.revision;
        state.backendMode=data.mode;state.backendSkipped=data.skipped;
        state.backendShared=data.shared;state.stage=data.stage;state.generated=true;
        state.receiverMember=data.receiver_member||state.receiverMember||'';
        state.removed=data.removed||[];state.events=data.events||[];
        state.selected=state.items.some(i=>i.id===selected)?selected:state.items[0]?.id||'';
        state.view=view;backendMarkdown=data.markdown;backendFiles=data.files;modelMode=data.mode;
        if(state.backendAccess==='receiver')state.role='receiver';
        persist();
      }
      async function connectSession() {
        if(!state.backendSession||!identityToken)return false;
        const response=await fetch('/api/session/'+encodeURIComponent(state.backendSession),{headers:authHeaders()});
        const data=await response.json();
        if(!response.ok){tabStore.removeItem('author-ref-'+currentMember);state=initialState();backendMarkdown='';backendFiles=clone(backendDefaultFiles);persist();render();loginDialog(data.error||'這個帳號無法開啟交接。請登入被指定的組員帳號。');return false;}
        state.backendAccess=data.access_role;applyShared(data);render();return true;
      }
      async function refreshShared(quiet=false) {
        if(!state.backendSession||!backendReady||backendBusy||scanning||modalType||evidenceDirty)return false;
        try {
          const token=identityToken, sid=state.backendSession;
          const response=await fetch('/api/session/'+encodeURIComponent(sid),{headers:authHeaders()});
          const data=await response.json();
          if(token!==identityToken||sid!==state.backendSession||evidenceDirty||backendBusy||modalType)return false;
          if(!response.ok)throw new Error(data.error||'無法更新交接資料');
          if(data.revision!==state.backendRevision){applyShared(data);render();if(!quiet)toast('已取得最新交接資料');}
          else if(!quiet)toast('目前已是最新版本');
          return true;
        } catch(error){if(!quiet)toast(error.message);return false;}
      }
      function shareDialog(token) {
        const link=location.origin+location.pathname+'#handoff='+encodeURIComponent(state.backendSession)+'&token='+encodeURIComponent(token);
        const receiver=members.find(m=>m.id===state.receiverMember);
        modal('share',`已通知 ${esc(receiver?.name||state.receiverMember)}`,`<p>交接通知已放進 ${esc(receiver?.name||state.receiverMember)} 的站內收件匣。對方目前若已登入，幾秒內會看到通知；若尚未登入，下次登入也會看到。</p><label class="field" for="share-link">備用邀請連結</label><input id="share-link" class="field" readonly value="${esc(link)}"><p class="note">站內通知不需要你另外傳連結。備用連結可在通知系統暫時無法使用時交給指定接收者。</p><div class="modal-actions">${button('copy-share','複製備用連結','small')}${button('close','完成','primary')}</div>`);
      }
      function sharedControls() {
        if(!backendReady)return '';
        if(!state.backendSession)return createKeyRequired?`<section class="review-box"><p>建立交接需輸入展示存取碼。</p>${button('unlock-create','輸入存取碼','small')}</section>`:'';
        const roster=members.filter(m=>m.id!==currentMember);
        return `<section class="review-box" style="margin-bottom:20px;flex-wrap:wrap"><div><strong>${state.backendAccess==='receiver'?'指定給你的交接':'作者工作區 · 共用交接'}</strong><p>登入：${esc(members.find(m=>m.id===currentMember)?.name||currentMember||'未登入')} · 版本 ${state.backendRevision||1} · ${state.backendShared?'已通知接收者':'掃描完成後選擇接收者'}${evidenceDirty?' · 有尚未儲存的證據':''}</p></div><div class="row">${state.backendAccess!=='receiver'?`<label class="small">交接給 <select id="receiver-member" class="field" ${state.backendShared?'disabled':''}><option value="">選擇組員</option>${roster.map(m=>`<option value="${esc(m.id)}" ${state.receiverMember===m.id?'selected':''}>${esc(m.name)}</option>`).join('')}</select></label>`:''}${button(evidenceDirty?'discard-refresh':'refresh-shared',evidenceDirty?'放棄未儲存變更並更新':'更新共用資料','small')}${state.backendAccess!=='receiver'?button('share',state.backendShared?'重新送出通知':'送出交接通知','primary small',!allReviewed()||!state.receiverMember):''}</div></section>`;
      }
      function backendControls() {
        return `<section class="review-box" style="margin-bottom:20px;flex-wrap:wrap"><div><strong>${backendReady?'Python 後端已連線':'離線展示模式'}</strong><p>${backendReady?'掃描、過濾、偵測、寫檔與標記使用實際 Python 模組。':'若要完整流程，請執行 python3 demo/server.py，再開啟 http://127.0.0.1:8765。'}</p></div>${backendReady?`<div class="row" style="flex-wrap:wrap"><label>模型 <select id="backend-mode" ${state.generated?'disabled':''}><option value="fixture" ${modelMode==='fixture'?'selected':''}>內建測試輸出（不呼叫 API）</option><option value="gemini" ${modelMode==='gemini'?'selected':''}>Gemini 真實模型</option></select></label><label class="button small">選擇文字檔<input id="upload-files" type="file" multiple accept=".py,.json,.csv,.txt,.md" ${state.generated?'disabled':''} style="max-width:190px"></label><span class="small">${uploads.length?uploads.length+' 個自選檔案':'預設：內建 stream_demo 測試程式'}</span></div>`:''}</section>`;
      }
      function actualSources() {
        if(!backendReady)return '';
        return `<section class="panel" style="margin-bottom:20px"><div class="panel-head"><h2>本次實際掃描來源</h2><p>${(state.backendMode||modelMode)==='gemini'?(state.generated?'Gemini 生成草稿':state.scanError?'Gemini 草稿未完成 · 下列是本次保留的輸入':'Gemini 待掃描來源'):'固定測試輸出模式'} · ${backendFiles.length} 個保留檔案</p></div><div class="panel-body">${backendFiles.map(f=>`<details class="source-disclosure"><summary>${esc(f.path)}</summary><pre class="sample-box">${esc(f.text)}</pre></details>`).join('')}</div></section>`;
      }
      async function scan() {
        if(backendReady&&(!identityToken||(createKeyRequired&&!createKey))){loginDialog();return false;}
        if(state.backendAccess==='receiver')return false;
        if(!backendReady)return offlineScan();
        if(scanning||state.generated||state.role!=='author')return false;
        scanning=true;state.view='workspace';state.scanError=false;state.backendError='';scanLog=['Python：collect → filter → detect → draft → write'];render();
        try {
          const data=await api('/api/scan',{mode:modelMode,files:uploads.length?uploads:undefined});
          state.items=data.items.map(i=>({...i,title:i.assumption,label:i.category,reviewed:false,addedBy:i.added_by,evidenceType:i.verify_type,verify:i.verify_step,sampleEvidence:''}));
          state.backendToken=data.author_token;state.backendAccess='author';applyShared(data);
          state.generated=true;state.stage=2;state.selected=state.items[0]?.id||'';
          event(`Python 完成掃描與 HANDOFF.md 寫入；模式 ${data.mode}，略過 ${data.skipped.length} 個敏感檔案`);
          toast('實際 HANDOFF.md 已建立，請審查草稿');return true;
        } catch(error) {state.scanError=true;toast(error.message);state.backendError=error.message;state.backendHits=error.details?.hits||[];state.backendMode=error.details?.mode||modelMode;state.backendAttempts=error.details?.attempts||1;if(error.details?.files)backendFiles=error.details.files;state.backendSkipped=error.details?.skipped||[];return false;}
        finally {scanning=false;persist();render();}
      }
      async function offlineScan() {
        if(scanning||state.generated||state.role!=='author')return false;
        scanning=true;state.view='workspace';state.scanError=false;scanLog=[];render();
        const logs=['✓ Inputs    2 個合成檔案已選取','✓ Filter    .env.example 已依示範規則略過','✓ Detector  consumer.py:5 [boundary]','… Drafter   模擬產生待人工審查的問題'];
        try {
          for(const log of logs){scanLog.push(log);render();await new Promise(resolve=>setTimeout(resolve,240));}
          if(state.scanOutcome==='timeout') {state.scanError=true;event('模擬模型逾時；沒有建立部分交接文件');toast('模擬逾時：保留邊界資訊，沒有產生草稿');}
          else {state.items=clone(defaults);state.generated=true;state.stage=2;state.selected='A-01';event('由固定合成輸入產生 4 個示範草稿，等待人工審查');toast('已產生 4 個示範草稿，請先由作者審查');}
        } finally {scanning=false;persist();render();}
        return !state.scanError;
      }
      function saveItem(payload) {
        if(state.role!=='author'||!state.generated)return {error:'請切換至開發者，並先產生草稿。'};
        const required=['title','file','assumption','question','impact','verify'];
        if(required.some(k=>!String(payload[k]??'').trim()))return {error:'請填寫所有欄位，讓項目可以被理解與驗證。'};
        const line=Number(payload.line);if(!Number.isInteger(line)||line<1||line>1000000)return {error:'請填寫有效的正整數行號。'};
        const labels={format:'資料格式',null:'缺值處理',units_sign:'單位與正負',timing_batching:'批次與時序',ordering:'順序',volume:'資料量',errors:'錯誤處理'};
        if(!labels[payload.category])return {error:'請選擇有效的類別。'};
        const data=Object.fromEntries(required.map(k=>[k,String(payload[k]).trim()]));
        data.line=line;data.category=payload.category;data.label=labels[payload.category];
        if(payload.isNew) {
          const used=[...state.items,...state.removed].filter(i=>/^H-\d+$/.test(i.id)).map(i=>Number(i.id.slice(2)));
          const id='H-'+String(Math.max(0,...used)+1).padStart(2,'0');
          state.items.push({...data,id,status:'uncertain',evidence:'',evidenceType:'inspect_sample',reviewed:true,addedBy:'human',sampleEvidence:''});state.selected=id;
          event(`人工新增 ${id}：${data.title}`);state.stage=2;
        } else {
          const item=selectedItem();if(!item)return {error:'找不到項目。'};
          Object.assign(item,data,{reviewed:false,status:'uncertain',evidence:'',sampleEvidence:''});
          state.stage=2;event(`修改 ${item.id} 的內容；重設此項的審查與驗證狀態`);
        }
        persist();render();return {ok:true};
      }
      function saveEvidence(payload) {
        const item=selectedItem();
        if(!item||state.role!=='receiver'||state.stage<3)return {error:'先由作者完成審查，再交給接收者驗證。'};
        if(!['verified','mismatch','uncertain'].includes(payload.status))return {error:'請選擇有效的驗證狀態。'};
        if(!['inspect_sample','run_check','ask_owner'].includes(payload.evidenceType))return {error:'請選擇有效的驗證方式。'};
        if(!String(payload.evidence??'').trim())return {error:'請填寫證據與來源；本頁不會自動替你確認。'};
        item.status=payload.status;item.evidence=String(payload.evidence).trim();item.evidenceType=payload.evidenceType;
        state.stage=3;event(`將 ${item.id} 記錄為 ${statusName[item.status]}（${item.status}），附上 ${item.evidenceType} 證據`);
        persist();render();toast('已記錄人工驗證結果');return {ok:true};
      }
      async function dispatch(action,payload={}) {
        if(scanning&&!['close','guide'].includes(action)){toast('模擬掃描進行中，請稍候。');return false;}
        switch(action) {
          case 'unlock-create':modal('create-key','輸入展示存取碼',`<p>向啟動伺服器的組員取得存取碼。這不是 Gemini API key。</p><form data-form="create-key"><input class="field" name="key" type="password" autocomplete="off" required><div class="modal-actions"><button class="button primary" type="submit">確認</button></div></form>`);return;
          case 'logout':return logout();
          case 'login':loginDialog();return;
          case 'login-as':return login(payload.member,payload.access_code||'');
          case 'set-recipient':if(state.backendAccess==='receiver'||payload.member===currentMember)return false;state.receiverMember=payload.member;persist();render();return true;
          case 'notifications':notificationDialog();return;
          case 'open-notification':return openNotification(payload.value);
          case 'copy-share': {
            const field=document.getElementById('share-link');
            try{await navigator.clipboard.writeText(field.value);toast('已複製接收者連結');}
            catch(_){field.focus();field.select();toast('請手動複製已選取的連結');}return;
          }
          case 'scan':return scan();
          case 'markdown-view':if(['preview','source'].includes(payload.value))markdownView=payload.value;break;
          case 'view':if(['workspace','sources','output','history'].includes(payload.value))state.view=payload.value;break;
          case 'workspace':state.view='workspace';break;
          case 'role':if(state.backendAccess==='receiver')return false;if(['author','receiver'].includes(payload.value))state.role=payload.value;break;
          case 'toggle-source':fullSourceId=fullSourceId===selectedItem()?.id?'':selectedItem()?.id;break;
          case 'select':if(state.items.some(i=>i.id===payload.value))state.selected=payload.value;break;
          case 'payload':if(['single','batch'].includes(payload.value)){state.payload=payload.value;state.integration=null;state.pythonOutcome=null;}break;
          case 'integration':state.integration=state.payload;if(state.payload==='batch')state.failureSeen=true;event(`模擬執行${state.payload==='batch'?'批次輸入：單筆讀取失敗':'單筆輸入：可讀取'}`);break;
          case 'show-failure':state.payload='batch';state.integration='batch';state.failureSeen=true;state.view='workspace';event('模擬批次輸入：單筆讀取失敗，開始檢查交接落差');break;
          case 'retry-scan':state.scanOutcome='success';state.role='author';state.view='workspace';return scan();
          case 'resume-author':state.role='author';state.view='workspace';break;
          case 'resume-receiver':if(state.stage<3)return false;state.role='receiver';state.view='workspace';break;
          case 'next-review': {
            if(state.role!=='author'||state.stage!==2)return false;
            const next=state.items.find(item=>!item.reviewed);if(next)state.selected=next.id;state.view='workspace';break;
          }
          case 'focus-review':state.view='workspace';render();document.querySelector?.('.detail')?.scrollIntoView?.({behavior:'smooth',block:'start'});return;
          case 'focus-evidence': {
            if(state.role!=='receiver'||state.stage<3)return false;
            const current=selectedItem();const target=current&&!current.evidence.trim()?current:state.items.find(item=>!item.evidence.trim());
            if(target)state.selected=target.id;state.view='workspace';persist();render();
            const field=document.getElementById('evidence-text');field?.scrollIntoView?.({behavior:'smooth',block:'center'});field?.focus();return;
          }
          case 'scan-outcome':if(['success','timeout'].includes(payload.value))state.scanOutcome=payload.value;break;
          case 'review': {
            if(state.role!=='author')return false;
            const item=selectedItem();if(!item)return false;
            item.reviewed=!item.reviewed;state.stage=2;event(`${item.reviewed?'確認保留':'重新審查'} ${item.id}：${item.title}`);break;
          }
          case 'handoff':if(state.role!=='author'||!allReviewed()){toast('請先審查每一個保留項目。');return false;}state.stage=3;state.role='receiver';state.view='workspace';event('作者完成審查，交給接收者驗證','author');toast('已切換至接收者 B，請逐項填寫證據');break;
          case 'finish':if(!state.generated)return false;if(state.stage<3){toast('先完成作者審查，再進行驗證。');return false;}state.stage=4;state.view='output';event('建立本次交接文件快照；未解決項目仍保留原狀態');break;
          case 'edit':if(state.role==='author'&&state.generated)editingModal(false);return;
          case 'add':if(state.role==='author'&&state.generated)editingModal(true);return;
          case 'save-item':return saveItem(payload);
          case 'save-evidence':return saveEvidence(payload);
          case 'remove': {
            if(state.role!=='author')return false;const item=selectedItem();if(!item)return false;
            modal('remove',`移除 ${esc(item.id)}，並留下理由`, `<p class="note">只有作者能判斷此項是否與交接有關。移除紀錄會一併匯出，其他項目的 ID 保持穩定。</p><form data-form="remove"><label class="field" for="remove-reason">移除理由</label><textarea class="field" id="remove-reason" name="reason" required maxlength="1500" placeholder="例如：這是本地顏色設定，沒有參與外部資料處理。"></textarea><div id="remove-error" class="form-error" role="alert"></div><div class="modal-actions">${button('close','取消')}<button type="submit" class="button danger">${icon('trash')} 確認移除</button></div></form>`);return;
          }
          case 'confirm-remove': {
            if(state.role!=='author')return false;const item=selectedItem();if(!item)return false;
            const reason=String(payload.reason??'').trim();if(!reason)return {error:'請說明移除理由。'};
            state.removed.push({...clone(item),reason});state.items=state.items.filter(i=>i.id!==item.id);state.selected=state.items[0]?.id||'';state.stage=2;
            event(`移除 ${item.id}：${reason}`);persist();render();return {ok:true};
          }
          case 'load-evidence': {
            if(state.role!=='receiver'||state.stage<3)return false;const item=selectedItem();const field=document.getElementById('evidence-text');
            if(item?.sampleEvidence&&field){field.value=item.sampleEvidence;field.focus();toast('已載入合成證據；請自行選擇狀態並儲存');}return;
          }
          case 'guide':showGuide();return;
          case 'sample-detail':modal('sample','合成批次的第 17 筆',`<pre class="sample-box">${esc(JSON.stringify(batch[16],null,2))}</pre><p class="note">這筆資料刻意包含 null，供展示第二個隱藏假設。下載批次 JSON 可取得完整 120 筆。</p><div class="modal-actions">${button('close','關閉')}</div>`);return;
          case 'close':closeModal();return;
          case 'reset':modal('reset','重新開始這次展示？',`<p class="note">這會清除本頁保存的草稿、驗證證據與操作紀錄。已下載的檔案不受影響。</p><div class="modal-actions">${button('close','取消')}${button('confirm-reset','重新開始','primary')}</div>`);return;
          case 'confirm-reset':if(joiningSession){location.href=location.origin+location.pathname;return;}evidenceDirty=false;state=initialState();backendMarkdown='';backendFiles=clone(backendDefaultFiles);uploads=[];modelMode='fixture';closeModal();persist();render();toast('已重設展示');return;
          case 'download-source':download('consumer.py',sourceLines.join('\n')+'\n','text/x-python;charset=utf-8');return;
          case 'download-mock':download('mock.json',JSON.stringify(single,null,2)+'\n','application/json');return;
          case 'download-batch':download('batch_payload.json',JSON.stringify(batch,null,2)+'\n','application/json');return;
          case 'download-markdown':if(state.generated)download(state.backendSession?'HANDOFF.md':'HANDOFF_demo.md',markdown(),'text/markdown;charset=utf-8');return;
          case 'copy': {
            if(!state.generated)return false;
            try {if(!navigator.clipboard)throw new Error('Clipboard unavailable');await navigator.clipboard.writeText(markdown());toast('已複製交接文件');}
            catch (_) {toast('此瀏覽器無法複製，請使用下載 Markdown。');}return;
          }
          default:return false;
        }
        persist();render();return true;
      }
      function serverItems() {
        return state.items.map(i=>({id:i.id,assumption:i.assumption,file:i.file,line:i.line,category:i.category,
          question:i.question,impact:i.impact,evidence_wanted:i.evidence_wanted||i.verify,
          verify_type:i.evidenceType,verify_step:i.verify,status:i.status,evidence:i.evidence,added_by:i.addedBy}));
      }
      let backendBusy=false;
      async function perform(action,payload={}) {
        if(backendBusy){toast('正在儲存或執行，請稍候。');return false;}
        backendBusy=true;
        try{return await performUnlocked(action,payload);}finally{backendBusy=false;}
      }
      async function performUnlocked(action,payload={}) {
        if(action==='logout'&&evidenceDirty){
          modal('logout','登出並捨棄未儲存的證據？',`<p>已儲存的交接紀錄會保留。選擇取消可回到表單繼續填寫。</p><div class="modal-actions">${button('close','取消')}${button('confirm-logout','捨棄並登出','danger')}</div>`);
          return;
        }
        if(action==='confirm-logout'&&modalType==='logout')return logout();
        if(evidenceDirty&&['login','login-as','open-notification','view','select','role','reset','finish','focus-evidence','resume-author'].includes(action)){toast('請先儲存目前的驗證證據，或放棄變更並更新。');return false;}
        if(action==='discard-refresh'){modal('discard-refresh','放棄尚未儲存的證據？',`<p>更新會載入伺服器資料，請先複製需要保留的輸入。</p><div class="modal-actions">${button('close','取消')}${button('confirm-discard-refresh','放棄並更新','primary')}</div>`);return;}
        if(action==='confirm-discard-refresh'){evidenceDirty=false;delete state.pendingEvidence;closeModal();action='refresh-shared';}
        if(action==='refresh-shared') {
          if(evidenceDirty){toast('請先儲存驗證表單，避免更新時遺失輸入。');return false;}
          // perform() owns the busy flag; refreshShared guards background work.
          backendBusy=false;try{return await refreshShared();}finally{backendBusy=true;}
        }
        if(state.backendAccess==='receiver'&&['review','handoff','share','confirm-remove','save-item','edit','add','scan','resume-author'].includes(action))return false;
        if(state.backendSession&&['handoff','share'].includes(action)) {
          if(!allReviewed()){toast('請先審查每一個保留項目。');return false;}
          try {
            if(!state.receiverMember){toast('請先指定一位接收者。');return false;}
            const data=await api('/api/share',{session:state.backendSession,revision:state.backendRevision,receiver_member:state.receiverMember});
            applyShared(data);state.role='author';persist();render();shareDialog(data.receiver_token);return true;
          }catch(error){toast(error.message);return {error:error.message};}
        }
        const before=clone(state);
        const result=await dispatch(action,payload);
        if(backendReady&&['integration','show-failure'].includes(action)) {
          try {state.pythonOutcome=await api('/api/integration',{kind:state.payload});persist();render();toast('Python 實際執行：'+state.pythonOutcome.message);}
          catch(error){state=before;persist();render();toast(error.message);}
          return result;
        }
        if(!state.backendSession||!backendReady)return result;
        try {
          let data;
          if(action==='save-evidence'&&result?.ok) {
            data=await api('/api/mark',{session:state.backendSession,revision:before.backendRevision,id:before.selected,status:payload.status,evidence:payload.evidence,evidence_type:payload.evidenceType});
          } else if(['review','confirm-remove','save-item'].includes(action)&&result!==false&&!result?.error) {
            data=await api('/api/review',{session:state.backendSession,revision:before.backendRevision,items:serverItems(),reviewed_ids:state.items.filter(i=>i.reviewed).map(i=>i.id),removed:state.removed,events:state.events});
          }
          if(data){applyShared(data);if(action==='save-evidence')evidenceDirty=false;}
          render();return result;
        } catch(error) {state=before;persist();render();
          if(action==='save-evidence') {
            const form=document.querySelector('[data-form="evidence"]');
            if(form){for(const [name,value] of Object.entries(payload)){const field=form.elements.namedItem(name);if(field)field.value=value;}}
            evidenceDirty=true;
            if(error.status===409){state.pendingEvidence=payload;toast('資料已更新，輸入已保留；請先按「放棄未儲存變更並更新」，確認最新清單後重填。');}
          }else toast(error.message);
          return {error:error.message};}

      }
      document.addEventListener('click', e => {
        const target=e.target.closest('[data-action]');if(!target||target.disabled)return;
        perform(target.dataset.action,{value:target.dataset.value});
      });
      document.addEventListener('input',e=>{if(e.target.closest?.('[data-form="evidence"]')){evidenceDirty=true;const b=document.querySelector('[data-action="refresh-shared"]');if(b){b.dataset.action='discard-refresh';b.textContent='放棄未儲存變更並更新';}}});
      document.addEventListener('change', e => {
        if(e.target.closest?.('[data-form="evidence"]'))evidenceDirty=true;
        if(e.target.id==='backend-mode'){modelMode=e.target.value;delete state.backendMode;render();return;}
        if(e.target.id==='upload-files'){Promise.all(Array.from(e.target.files).map(async f=>({path:f.name,text:await f.text()}))).then(files=>{uploads=files;backendFiles=clone(files);modelMode='gemini';delete state.backendMode;state.backendSkipped=undefined;render();});return;}
        if(e.target.id==='scan-outcome')dispatch('scan-outcome',{value:e.target.value});
        if(e.target.id==='receiver-member'){state.receiverMember=e.target.value;persist();render();}
      });
      document.addEventListener('submit', async e => {
        const kind=e.target.dataset.form;if(!kind)return;e.preventDefault();
        const payload=Object.fromEntries(new FormData(e.target).entries());
        if(kind==='create-key'){createKey=payload.key;closeModal();loginDialog();return;}
        if(kind==='login'){await perform('login-as',payload);return;}
        if(kind==='evidence') {
          const result=await perform('save-evidence',payload);
          if(result?.error)document.getElementById('evidence-error').textContent=result.error;
        } else {
          const action=kind==='remove'?'confirm-remove':'save-item';payload.isNew=modalType==='add';
          const result=await perform(action,payload);
          if(result?.error)document.getElementById(kind==='remove'?'remove-error':'item-error').textContent=result.error;
          else if(result?.ok){closeModal();toast(kind==='remove'?'已移除項目並保留審查紀錄':'已儲存人工修改');}
        }
      });
      document.addEventListener('keydown',e=>{
        if(!modalType)return;
        if(e.key==='Escape'){closeModal();return;}
        if(e.key==='Tab') {
          const nodes=Array.from(overlay.querySelectorAll('button,input,textarea,select,[tabindex="0"]')).filter(n=>!n.disabled);
          if(!nodes.length)return;const first=nodes[0],last=nodes[nodes.length-1];
          if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
          else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
        }
      });
      window.HandoffDemo={dispatch:perform,getState:()=>clone(state),getCounts:()=>clone(counts()),getGuidance:()=>clone(guidance()),getMarkdown:markdown,getNotifications:()=>clone(inboxNotifications),renderMarkdown,renderSourceSnippet,getBatch:()=>clone(batch)};
      restore();if(!state.backendSession)render();
      if(typeof location!=='undefined'&&['http:','https:'].includes(location.protocol)) {
        if(joiningSession){state=initialState();state.backendSession=joiningSession;state.backendToken=joiningToken;state.backendAccess='receiver';state.role='receiver';}
        fetch('/api/health').then(r=>r.ok?r.json():null).then(async data=>{
          if(!data?.backend)return;backendReady=true;createKeyRequired=data.create_key_required;
          backendFiles=(await (await fetch('/api/sample')).json()).files;backendDefaultFiles=clone(backendFiles);
          members=data.members||[];
          if(state.backendSession&&!joiningSession&&!identityToken)state=initialState();
          if(state.backendSession) {
            try {if(joiningSession)await acceptInvite();await connectSession();}
            catch(error){backendReady=false;app.textContent=error.message;return;}
          } else if(state.generated) {state=initialState();persist();}
          if(identityToken)await refreshInbox(false);
          render();
          setInterval(()=>{if(state.backendSession&&!evidenceDirty)refreshShared(true);refreshInbox(true);},5000);
        }).catch(()=>{if(joiningSession){app.textContent='無法連上共用交接後端，請確認網址並重新整理。';}});
      }
    })();
