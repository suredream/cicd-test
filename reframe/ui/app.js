"use strict";
const $=id=>document.getElementById(id);
const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
const btn=(text,on,cls="secondary")=>{const b=el("button",cls,text);b.type="button";b.addEventListener("click",on);return b;};
const badge=s=>el("span","status "+s,String(s).replaceAll("_"," "));
const state={token:"",resources:{memories:[],skills:[]},query:"",scope:"active",mode:"manual",include:[],exclude:[],sort:"priority",page:1,rows:[],total:0,snapshot:null,selected:[],active:null,view:"messages",preview:null,session:null,sessionTab:"input",previewVersion:0};
let queue=Promise.resolve(),noticeTimer;
function run(fn){queue=queue.then(fn).catch(e=>notify(e.message||String(e),true));return queue;}
function notify(text,error=false){clearTimeout(noticeTimer);const n=$("notice");n.textContent=text;n.hidden=false;n.className=error?"error":"";noticeTimer=setTimeout(()=>n.hidden=true,error?8000:3500);}
async function api(path,data){
  const opts=data===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json","X-Reframe-Token":state.token},body:JSON.stringify(data)};
  const r=await fetch("/api/"+path,opts);const result=await r.json();if(!r.ok)throw Error(result.error||"Request failed");return result;
}
function draft(over={}){return {mode:state.mode,query:state.query,scope:state.scope,include:[...state.include],exclude:[...state.exclude],...over};}
async function resolve(over={}){
  const r=await api("selection",draft(over));Object.assign(state,{mode:r.snapshot.mode,query:r.snapshot.query,scope:r.snapshot.scope,include:r.snapshot.include,exclude:r.snapshot.exclude,snapshot:r.snapshot,selected:r.selected});return r;
}
async function load(over={}){
  const d=draft(over),page=over.page??state.page,sort=over.sort??state.sort;
  const p=new URLSearchParams({query:d.query,scope:d.scope,page,sort});
  try{
    const list=await api("messages?"+p);await resolve(d);
    Object.assign(state,{rows:list.rows,total:list.total,page:list.page,size:list.size,sort});
    $("query-error").hidden=true;renderRows();renderSelection();
    if(state.active)await showDetail(state.active,false);
  }catch(e){$("query-error").textContent=e.message;$("query-error").hidden=false;throw e;}
}
const checked=id=>state.snapshot?.ids.includes(id);
function toggled(id,desired,inc,exc){const i=new Set(inc),e=new Set(exc);if(desired){i.add(id);e.delete(id);}else{i.delete(id);if(state.mode==="query")e.add(id);else e.delete(id);}return {include:[...i],exclude:[...e]};}
async function toggle(id,desired){try{await resolve(toggled(id,desired,state.include,state.exclude));}finally{renderRows();renderSelection();}}
function renderRows(){
  const body=$("message-rows");const focused=document.activeElement;const focusId=focused?.closest("tr")?.dataset.id;const focusKind=focused?.matches("input[type=checkbox]")?"input[type=checkbox]":focused?.matches(".row-title")?".row-title":null;body.replaceChildren();
  for(const m of state.rows){
    const tr=el("tr",(checked(m.id)?"checked ":"")+(m.id===state.active?"active-row":""));tr.dataset.id=m.id;
    const td=el("td","row-check");const cb=el("input");cb.type="checkbox";cb.checked=checked(m.id);cb.setAttribute("aria-label","Select "+m.title);cb.addEventListener("change",()=>run(()=>toggle(m.id,cb.checked)));td.append(cb);
    const info=el("td");const title=btn(m.title,()=>run(()=>showDetail(m.id)),"row-title");title.title=m.title;
    title.addEventListener("keydown",e=>{if(e.key===" "){e.preventDefault();run(()=>toggle(m.id,!checked(m.id)));}else if(["ArrowDown","ArrowUp"].includes(e.key)){e.preventDefault();const idx=state.rows.findIndex(x=>x.id===m.id)+(e.key==="ArrowDown"?1:-1);if(state.rows[idx])body.querySelectorAll(".row-title")[idx].focus();}});
    info.append(title,el("div","row-meta",m.type+" · "+(m.goal||"No goal")+" · "+m.tags.join(", ")+" · "+(m.updated_at||"").slice(0,10)));
    const status=el("td");status.append(badge(m.status));const pri=el("td");const p=el("div","priority");const meter=el("meter");meter.min=0;meter.max=100;meter.value=m.priority??50;p.append(meter,el("span","",String(m.priority??50)));pri.append(p);tr.append(td,info,status,pri);body.append(tr);
  }
  $("empty").hidden=state.rows.length!==0;$("match-count").textContent=state.total+" matching messages";
  $("page-info").textContent="Page "+state.page+" of "+Math.max(1,Math.ceil(state.total/state.size));
  $("prev").disabled=state.page<=1;$("next").disabled=state.page*state.size>=state.total;
  const n=state.rows.filter(m=>checked(m.id)).length;$("page-check").checked=n>0&&n===state.rows.length;$("page-check").indeterminate=n>0&&n<state.rows.length;$("page-check").disabled=!state.rows.length;
  if(focusId&&focusKind){const row=[...body.rows].find(r=>r.dataset.id===focusId);row?.querySelector(focusKind)?.focus({preventScroll:true});}
  for(const b of document.querySelectorAll(".tabs button"))b.classList.toggle("current",(b.dataset.filter===state.scope&&!state.query)||(b.dataset.filter==="ready"&&state.query==="status:ready")||(b.dataset.filter==="blocked"&&state.query==="status:blocked")||(b.dataset.filter==="attention"&&state.query==="attention:action_required"));
}
function renderSelection(){
  $("selected-count").textContent=state.selected.length;$("selection-mode").textContent=state.mode==="query"?"Query selection":"Manual selection";
  for(const id of ["boost","drop","restore","tag","compose"])$(id).disabled=!state.selected.length;
  $("select-matches").textContent=state.mode==="query"?"All matches selected":"Select all matches";
}
async function showDetail(id,visible=true){
  try{
    const d=await api("messages/"+id),m=d.message;state.active=id;const pane=$("detail-pane");pane.replaceChildren();
    const head=el("div","section-heading");head.append(el("span","muted",m.type.toUpperCase()),btn("×",()=>{state.active=null;pane.classList.remove("open");pane.replaceChildren(el("div","empty detail-empty","Select a message title to view its details."));renderRows();},"icon-button"));pane.append(head,badge(m.status),el("h2","",m.title));
    const tags=el("div");m.tags.forEach(t=>tags.append(el("span","tag",t)));pane.append(tags);
    const dl=el("dl","details-dl");for(const [k,v] of Object.entries({Goal:m.goal,Priority:m.priority,Attention:m.attention,Source:m.source.provider,Updated:m.updated_at.slice(0,16).replace("T"," ")})){dl.append(el("dt","",k),el("dd","",String(v??"Unknown")));}pane.append(dl);
    pane.append(section("Content"),el("pre","detail-body",d.body),section("Closure contract"));
    if(m.closure_contract){pane.append(el("p","helper",m.closure_contract.expected_outcome));for(const check of m.closure_contract.acceptance_checks)pane.append(el("div","tag",check));}else pane.append(el("p","helper","No task closure contract"));
    pane.append(section("Related sessions"));if(!d.sessions.length)pane.append(el("p","helper","No session references yet."));
    for(const s of d.sessions)pane.append(btn(s.objective+" · "+s.status,()=>run(()=>openSession(s.session_id)),"text-btn"));
    const actions=el("div","detail-actions");actions.append(btn(checked(id)?"Remove from selection":"Add to selection",()=>run(async()=>{await toggle(id,!checked(id));await showDetail(id);}),"secondary"));pane.append(actions);
    if(visible)pane.classList.add("open");renderRows();
  }catch(e){state.active=null;$("detail-pane").replaceChildren(el("div","empty",e.message));renderRows();}
}
function section(text){const h=el("div","section-heading");h.append(el("h3","",text));return h;}
function showView(view){
  state.view=view;for(const n of ["messages","composer","sessions","resources"])$(n+"-view").hidden=n!==view;
  $("heading").textContent=({messages:"Messages",composer:"Context composer",sessions:"Sessions",resources:"Resources"})[view];
  for(const n of document.querySelectorAll(".nav"))n.classList.toggle("active",n.dataset.view===view);
}
function modal(title){$("modal-title").textContent=title;$("modal-body").replaceChildren();$("modal-actions").replaceChildren();if(!$("modal").open)$("modal").showModal();return $("modal-body");}
function closeModal(){$("modal").close();}
$("modal-close").onclick=closeModal;
function modalButton(title,fn,cls="primary"){const button=btn(title,()=>run(fn),cls);$("modal-actions").append(button);return button;}
function modalError(e){const b=$("modal-body");b.querySelector(".modal-error")?.remove();b.append(el("p","modal-error",e.message));}
async function showBasket(){
  const body=modal("Selection · "+state.selected.length+" messages");
  if(!state.selected.length)body.append(el("p","helper","No messages selected."));
  for(const m of state.selected){const row=el("div","modal-row");row.append(el("span","",m.title),badge(m.status),btn("Remove",()=>run(async()=>{await toggle(m.id,false);await showBasket();}),"text-btn"));body.append(row);}
  modalButton("Done",closeModal,"secondary");
}
async function historyDialog(){
  const b=modal("Add outside current query"),input=el("input");input.placeholder="Search all history";input.setAttribute("aria-label","Search all history");const results=el("div","modal-list");b.append(input,results);
  async function search(){try{const d=await api("messages?"+new URLSearchParams({query:input.value,scope:"all",size:50}));results.replaceChildren();for(const m of d.rows){const row=el("div","modal-row");row.append(el("span","",m.title),badge(m.status),btn(checked(m.id)?"Added":"Add",()=>run(async()=>{await toggle(m.id,true);await search();}),"text-btn"));results.append(row);}}catch(e){results.replaceChildren(el("span","modal-error",e.message));}}
  input.addEventListener("input",()=>{clearTimeout(input.timer);input.timer=setTimeout(search,180)});await search();modalButton("Done",closeModal,"secondary");input.focus();
}
async function bulk(action){
  const b=modal(({boost:"Boost priority",drop:"Drop messages",tag:"Add tag",restore:"Restore messages"})[action]);b.append(el("p","helper",state.selected.length+" selected messages. Preview changes before applying."));
  const input=el("input");input.placeholder=action==="drop"?"Reason for rejecting this opportunity":action==="tag"?"Tag (kebab-case)":action==="boost"?"Priority delta":"";if(action==="boost"){input.type="number";input.value="10"}if(action!=="restore")b.append(input);
  const list=el("div","modal-list");b.append(list);
  modalButton("Preview changes",async()=>{
    try{const p=await api("bulk-preview",{snapshot:state.snapshot,action,reason:action==="drop"?input.value:"",tag:action==="tag"?input.value:undefined,delta:action==="boost"?Number(input.value):10});
      list.replaceChildren();for(const change of p.changes)list.append(el("div","modal-row",(state.selected.find(m=>m.id===change.id)?.title||change.id)+" · "+change.before+" → "+change.after+" · Priority "+change.priority+" · "+change.tags.join(", ")));
      $("modal-actions").replaceChildren();modalButton("Cancel",closeModal,"secondary");modalButton("Apply "+p.changes.length+" changes",async()=>{try{const result=await api("bulk-apply",{token:p.token});closeModal();await load();notify(result.changes.length+" changes applied");}catch(e){modalError(e);}});
    }catch(e){modalError(e);}
  });modalButton("Cancel",closeModal,"secondary");
}
function invalidatePreview(){state.previewVersion++;state.preview=null;$("create-session").disabled=true;$("preview").textContent="Input changed. Preview again.";$("preview-size").textContent="Not generated";}
function resourceOptions(target,items){
  const node=$(target);node.replaceChildren();
  for(const r of items){const row=el("label","resource-row");const input=el("input");input.type="checkbox";input.value=r.id;input.disabled=r.status==="expired";input.onchange=invalidatePreview;const content=el("div");content.append(el("strong","",r.id),el("small","",r.body));row.append(input,content,el("span","muted","v"+r.version+(r.status==="expired"?" · expired":"")));node.append(row);}
}
function openComposer(){
  if(!state.selected.length)return;
  showView("composer");$("objective").value="";$("compose-count").textContent=state.selected.length;$("compose-messages").replaceChildren();
  for(const m of state.selected){const row=el("div","resource-row");row.append(el("div","",m.title),badge(m.status));$("compose-messages").append(row);}
  resourceOptions("memory-options",state.resources.memories);resourceOptions("skill-options",state.resources.skills);invalidatePreview();$("objective").focus();
}
function download(text,name){const url=URL.createObjectURL(new Blob([text],{type:"text/markdown"}));const a=el("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),500);}
async function copyPrompt(text){try{await navigator.clipboard.writeText(text);notify("Prompt copied.");}catch{download(text,"prompt.md");notify("Clipboard unavailable. Prompt downloaded.");}}
async function openSessions(){showView("sessions");const items=await api("sessions");$("session-count").textContent=items.length+" sessions";const list=$("session-items");list.replaceChildren();if(!items.length)list.append(el("div","empty","No sessions yet. Compose selected messages first."));
  for(const m of items){const row=btn("",()=>run(()=>openSession(m.session_id)),"session-item"+(state.session?.manifest.session_id===m.session_id?" active":""));row.append(badge(m.status),el("strong","",m.objective),el("span","muted",m.messages.length+" messages · "+m.created_at.slice(0,10)+(m.outcome?" · "+m.outcome:"")));list.append(row);}
}
async function openSession(sid){state.session=await api("sessions/"+sid);state.sessionTab="input";await openSessions();renderSession();}
async function sessionRefresh(){const sid=state.session.manifest.session_id;state.session=await api("sessions/"+sid);await openSessions();renderSession();}
async function sessionAct(action,data){const sid=state.session.manifest.session_id;const out=await api("sessions/"+sid+"/"+action,data);await sessionRefresh();return out;}
function ask(title,label,fn,defaultValue=""){const b=modal(title),input=el("input");input.placeholder=label;input.setAttribute("aria-label",label);input.value=defaultValue;b.append(el("p","helper",label),input);modalButton("Confirm",async()=>{try{await fn(input.value);closeModal();}catch(e){modalError(e);}});modalButton("Cancel",closeModal,"secondary");input.focus();}
function renderSession(){
  const d=state.session,m=d.manifest,root=$("session-detail");root.replaceChildren();root.append(badge(m.status),el("h2","",m.objective),el("p","muted",m.session_id+" · "+m.messages.length+" source messages"+(m.outcome?" · "+m.outcome:"")));
  const actions=el("div","detail-actions");
  actions.append(btn("Copy prompt",()=>copyPrompt(d.prompt)),btn("Export .md",()=>download(d.prompt,m.session_id+".md")));
  if(m.status==="prepared"){actions.append(btn("Start manual session",()=>run(()=>sessionAct("start",{mode:"manual"})),"primary"),btn("Start mock session",()=>run(()=>sessionAct("start",{mode:"mock"}))));}
  if(m.status==="reviewed")actions.append(btn("Close session",()=>ask("Close session","Optional close note",async reason=>{await sessionAct("close",{reason,confirm:true});notify("Session closed. Source messages unchanged.");}),"primary"));
  if(["prepared","running"].includes(m.status))actions.append(btn("Close without result",()=>ask("Close without result","Required reason",reason=>sessionAct("close",{reason,confirm:true}))));
  if(m.outcome==="accepted"){actions.append(btn("Publish result message",()=>run(async()=>{await sessionAct("publish-result",{});notify("Result message published");})),btn("Register asset",()=>{const b=modal("Register synthetic asset"),ref=el("input"),reviewer=el("input");ref.placeholder="Asset reference";ref.setAttribute("aria-label","Asset reference");reviewer.placeholder="Reviewer name";reviewer.setAttribute("aria-label","Reviewer name");b.append(el("p","helper","Approve an actual synthetic asset reference."),ref,el("p","helper","Reviewer"),reviewer);modalButton("Register",async()=>{try{await sessionAct("asset",{asset_ref:ref.value,reviewer:reviewer.value,confirm:true});closeModal();notify("Asset reference registered.");}catch(e){modalError(e);}});modalButton("Cancel",closeModal,"secondary");}));}
  root.append(actions);const tabs=el("div","session-tabs");for(const t of ["input","result","review"]){tabs.append(btn(t[0].toUpperCase()+t.slice(1),()=>{state.sessionTab=t;renderSession();},state.sessionTab===t?"current":""));}root.append(tabs);
  if(state.sessionTab==="input"){root.append(section("Frozen input"),el("pre","prompt",d.prompt));}
  if(state.sessionTab==="result"){
    if(!d.result&&m.status==="running"){
      const field=el("textarea");field.rows=13;field.placeholder="Paste JSON result from IDE Chat";field.setAttribute("aria-label","Result JSON");root.append(section("Import structured result"),field);
      const controls=el("div","detail-actions");controls.append(btn("Load mock result",()=>run(async()=>{field.value=JSON.stringify(await api("sessions/"+m.session_id+"/mock-result",{}),null,2);}),"secondary"),btn("Receive result",()=>run(async()=>{const parsed=JSON.parse(field.value);await sessionAct("receive",{result:parsed});state.sessionTab="review";renderSession();}),"primary"));root.append(controls);
    }else if(d.result){root.append(badge(d.result.status),el("div","result-summary",d.result.summary),section("Structured result"),el("pre","prompt",JSON.stringify(d.result,null,2)));}else root.append(el("p","helper","No result returned. Start the session to import JSON."));
  }
  if(state.sessionTab==="review"){
    if(d.result){root.append(badge(d.result.status),el("div","result-summary",d.result.summary),section("Evidence"),el("pre","detail-body",d.result.evidence.join("\n")||"No evidence"));}
    if(m.status==="review"){
      const row=el("div","detail-actions"),accept=btn("Accept result",()=>ask("Accept result","Reviewer name",reviewer=>sessionAct("review",{decision:"accept",reviewer,confirm:true})),"primary");accept.disabled=d.result?.status!=="completed"||!d.result.evidence.length;row.append(accept,btn("Reject result",()=>ask("Reject result","Reviewer name",reviewer=>sessionAct("review",{decision:"reject",reviewer,confirm:true}))));root.append(row);
    }
    if(m.review)root.append(el("p","helper","Reviewed by "+m.review.reviewer+" · "+m.review.decision));
    root.append(section("Source task closure"),el("p","helper","Closing a session never closes its source messages. Confirm task acceptance separately."));
    if(m.outcome==="accepted")for(const r of m.messages){const row=el("div","resource-row");row.append(el("div","",r.id),btn("Confirm task closure",()=>ask("Close source task","Reviewer name",reviewer=>sessionAct("close-task",{message_id:r.id,reviewer,confirm:true}))));root.append(row);}
  }
}
function openResources(kind){showView("resources");$("heading").textContent=kind==="memory"?"Memory":"Skills";for(const n of document.querySelectorAll(".nav"))n.classList.toggle("active",n.dataset.view===kind);const root=$("resource-list");root.replaceChildren();root.append(el("p","helper","Read-only synthetic registry."));for(const r of state.resources[kind==="memory"?"memories":"skills"]){const row=el("div","resource-row");const text=el("div");text.append(el("strong","",r.id),el("small","",r.body));row.append(text,el("span","pill","v"+r.version),badge(r.status||"ready"));root.append(row);}}
$("query-form").onsubmit=e=>{e.preventDefault();run(()=>load({query:$("query").value,page:1}));};
for(const b of document.querySelectorAll(".tabs button"))b.onclick=()=>run(async()=>{const f=b.dataset.filter;const query=({attention:"attention:action_required",ready:"status:ready",blocked:"status:blocked"})[f]||"";const scope=f==="all"?"all":"active";await load({query,scope,page:1});$("query").value=query;});
$("sort").onchange=()=>run(()=>load({sort:$("sort").value,page:1}));
$("prev").onclick=()=>run(()=>load({page:state.page-1}));$("next").onclick=()=>run(()=>load({page:state.page+1}));
$("select-matches").onclick=()=>run(async()=>{await resolve({mode:"query"});renderRows();renderSelection();notify("Query selection enabled. Matching messages + manual overrides.");});
$("page-check").onchange=()=>{const desired=$("page-check").checked;run(async()=>{let d=draft();for(const m of state.rows)d={...d,...toggled(m.id,desired,d.include,d.exclude)};await resolve(d);renderRows();renderSelection();});};
$("clear").onclick=()=>run(async()=>{await resolve({mode:"manual",include:[],exclude:[]});renderRows();renderSelection();});
$("basket").onclick=()=>run(showBasket);$("add-history").onclick=()=>run(historyDialog);for(const action of ["boost","drop","restore","tag"])$(action).onclick=()=>run(()=>bulk(action));
$("compose").onclick=()=>openComposer();$("back-compose").onclick=()=>showView("messages");$("objective").oninput=invalidatePreview;
$("preview-btn").onclick=()=>run(async()=>{const selected=target=>[...$(target).querySelectorAll("input:checked")].map(x=>x.value);const version=state.previewVersion;const preview=await api("preview",{snapshot:state.snapshot,objective:$("objective").value,memories:selected("memory-options"),skills:selected("skill-options")});if(version!==state.previewVersion)return;state.preview=preview;$("preview").textContent=state.preview.prompt;$("preview-size").textContent=state.preview.bytes+" bytes";$("create-session").disabled=false;});
$("create-session").onclick=()=>run(async()=>{if(!state.preview)return;const m=await api("create",{token:state.preview.token});state.preview=null;await openSession(m.session_id);notify("Session prepared. Copy the prompt or confirm start.");});
$("refresh-sessions").onclick=()=>run(openSessions);
for(const n of document.querySelectorAll(".nav"))n.onclick=()=>run(async()=>{const v=n.dataset.view;if(v==="messages"){showView(v);await load();}else if(v==="sessions")await openSessions();else openResources(v);});
$("theme").onclick=()=>{const dark=document.documentElement.dataset.theme==="dark";document.documentElement.dataset.theme=dark?"light":"dark";$("theme").textContent=dark?"☾":"☀";};
$("help").onclick=()=>{const b=modal("Keyboard shortcuts");for(const [k,v] of [["/","Focus search"],["Tab","Move between controls"],["↑ / ↓","Move among message titles"],["Space","Toggle focused checkbox/message"],["Esc","Close dialog"]]){const r=el("div","modal-row");r.append(el("kbd","",k),el("span","",v));b.append(r)}modalButton("Done",closeModal,"secondary");};
document.addEventListener("keydown",e=>{if(e.isComposing||$("modal").open||["INPUT","TEXTAREA","SELECT"].includes(e.target.tagName)||e.target.isContentEditable)return;if(e.key==="/"&&state.view==="messages"){e.preventDefault();$("query").focus();}if(e.key==="Escape"&&state.view==="messages")$("detail-pane").classList.remove("open");});
run(async()=>{const bootstrap=await api("bootstrap");state.token=bootstrap.token;state.resources=bootstrap.resources;await load();});
