"use strict";
const $ = id => document.getElementById(id);
let state, topicId, sessionId, repos = [], dirty = false, change = 0, saving = false, toastTimer;
let selectedRepo = "", selectedRef = "", fileSearch = "", files = [], pinned = "", viewEpoch = 0;
const uid = () => crypto.randomUUID();
const clone = obj => JSON.parse(JSON.stringify(obj));
const topic = () => state.topics.find(t => t.id === topicId);
const session = () => topic()?.sessions.find(s => s.id === sessionId);
const fresh = title => ({id:uid(),title,scopes:[],questions:[],outputs:[],constraints:"",assets:[]});
function el(tag, attrs={}, ...children) {
  const node = document.createElement(tag);
  for (const [k,v] of Object.entries(attrs)) {
    if (k.startsWith("on")) node.addEventListener(k.slice(2),v);
    else if (k === "className") node.className=v;
    else if (k === "checked" || k === "disabled" || k === "value") node[k]=v;
    else node.setAttribute(k,v);
  }
  children.flat().filter(c=>c!==null&&c!==undefined).forEach(c=>node.append(c instanceof Node?c:document.createTextNode(String(c))));
  return node;
}
function btn(text,fn,cls="",aria) {return el("button",{className:cls,onclick:fn,...(aria?{"aria-label":aria}:{})},text);}
function row(...children){return el("div",{className:"row"},...children);}
function spacer(){return el("div",{className:"spacer"});}
function mark(){dirty=true;change++;$("save").textContent="Save •";}
function toast(message,error=false){const n=$("status");n.textContent=message;n.className="show"+(error?" error":"");clearTimeout(toastTimer);toastTimer=setTimeout(()=>n.className="",4200);}
async function api(path,body){
  const r=await fetch(path,body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  const d=await r.json();if(!r.ok)throw Error(d.error||"Request failed");return d;
}
async function save(){
  if(saving)throw Error("Save in progress; try again");
  if(!dirty)return;
  saving=true; $("save").disabled=true;
  const snapshot=clone(state), seq=change;
  try {const result=await api("/api/save",snapshot);state.revision=result.revision;if(change===seq){dirty=false;$("save").textContent="Save";}toast("Workspace saved");}
  finally{saving=false;$("save").disabled=false;}
}
function report(e){toast(e.message||String(e),true);}
function setTopic(id,sid){topicId=id;sessionId=sid||topic()?.sessions[0]?.id;selectedRepo="";selectedRef="";fileSearch="";files=[];pinned="";render();}
function addTopic(){
  const title=window.prompt("Topic title");if(!title?.trim())return;
  const s=fresh("New session");const t={id:uid(),title:title.trim(),material:"",questions:[],archived:false,sessions:[s]};
  state.topics.push(t);mark();setTopic(t.id,s.id);
}
function addSession(t){
  const title=window.prompt("Session title");if(!title?.trim())return;
  const s=fresh(title.trim());t.sessions.push(s);mark();setTopic(t.id,s.id);
}
function renderNav(){
  const nav=$("topics");nav.replaceChildren();const query=$("topic-search").value.toLowerCase();
  for(const t of state.topics){
    if((t.archived&&!$("show-archived").checked)||!t.title.toLowerCase().includes(query))continue;
    nav.append(btn((t.archived?"◌ ":"▾ ")+t.title,()=>setTopic(t.id),"topic-row"+(t.id===topicId?" active":"")+(t.archived?" archived":"")));
    if(t.id===topicId){
      for(const s of t.sessions){nav.append(btn(s.title,()=>setTopic(t.id,s.id),"session-row"+(s.id===sessionId?" active":"")));}
      nav.append(btn("+ New session",()=>addSession(t),"new-session"));
    }
  }
}
function field(label,node){return el("div",{className:"field"},el("label",{},label),node);}
function input(value,fn,placeholder="",label=""){return el("input",{value,placeholder,"aria-label":label||placeholder,oninput:e=>{fn(e.target.value);mark();}});}
function area(value,fn,placeholder,rows=3){const node=el("textarea",{placeholder,rows,"aria-label":placeholder,oninput:e=>{fn(e.target.value);mark();}});node.value=value;return node;}
function select(values,placeholder,fn,current=""){
  const n=el("select",{"aria-label":placeholder,onchange:e=>fn(e.target.value)});
  n.append(el("option",{value:""},placeholder));
  values.forEach(v=>{const item=typeof v==="string"?{value:v,label:v}:v;n.append(el("option",{value:item.value},item.label));});
  n.value=current;return n;
}
function panel(title,...children){return el("section",{className:"panel"},el("div",{className:"section-title"},el("h2",{},title)),...children);}
function mutate(fn){fn();mark();render();}
function addCustom(promptText,fn){const value=window.prompt(promptText);if(value?.trim())mutate(()=>fn(value.trim()));}
function move(items,i,d){if(i+d<0||i+d>=items.length)return;[items[i],items[i+d]]=[items[i+d],items[i]];mark();render();}
function usePreset(s,id){const p=state.library.presets.find(x=>x.id===id);if(!p)return;if(!confirm("Replace this session's configuration with the preset?"))return;mutate(()=>{for(const k of ["scopes","questions","outputs","constraints","assets"])s[k]=clone(p[k]);});}
function savePreset(s){const name=prompt("Preset name");if(!name?.trim())return;mutate(()=>state.library.presets.push({...clone(s),id:uid(),title:name.trim(),questions:s.questions.map(q=>({...q,answer:""}))}));toast("Preset saved without user answers");}
function render(){
  viewEpoch++;renderNav();const main=$("main");main.replaceChildren();const t=topic(),s=session();
  if(!t){main.append(el("div",{className:"empty"},btn("Create a topic",addTopic,"primary")));return;}
  main.append(el("div",{className:"breadcrumb"},"Topics / "+t.title));
  const heading=el("div",{className:"page-heading"},el("h1",{},s?.title||t.title),spacer(),
    btn(t.archived?"Restore topic":"Archive topic",()=>mutate(()=>{t.archived=!t.archived;if(t.archived)$("show-archived").checked=true;}),"quiet"),
    ...(s?[btn("Duplicate session",()=>{let copy={...clone(s),id:uid(),title:s.title+" (copy)"};t.sessions.push(copy);mark();setTopic(t.id,copy.id);},"quiet")]:[]));
  main.append(heading);
  const title=input(t.title,v=>{t.title=v;renderNav();},"Topic title");
  main.append(panel("Topic",field("Title",title),field("Seed material · shared across sessions",area(t.material,v=>t.material=v,"Seed material",5)),
    row(el("span",{className:"muted"},(t.questions||[]).length+" topic questions"),spacer(),btn("+ Topic question",()=>addCustom("Topic question",v=>{if(!t.questions.includes(v))t.questions.push(v);}),"small"))));
  if(!s){main.append(btn("New session",()=>addSession(t),"primary"));return;}
  main.append(panel("Session",field("Session name",input(s.title,v=>{s.title=v;renderNav();},"Session name")),
    row(select(state.library.presets.map(p=>({value:p.id,label:p.title})),"Load preset",id=>usePreset(s,id)),btn("Save as preset",()=>savePreset(s)))));
  const scope=panel("Scope sequence",el("p",{className:"muted"},"Steps execute in the selected order."));
  s.scopes.forEach((step,i)=>{
    const title=el("strong",{},step.name);
    scope.append(el("div",{className:"item"},row(el("span",{className:"num"},i+1),title,spacer(),btn("↑",()=>move(s.scopes,i,-1),"small","Move scope up"),btn("↓",()=>move(s.scopes,i,1),"small","Move scope down"),btn("×",()=>mutate(()=>s.scopes.splice(i,1)),"small remove","Remove scope")),
      area(step.instruction,v=>step.instruction=v,"Additional instruction (optional)",2),
      el("label",{className:"check"},el("input",{type:"checkbox",checked:step.pause,onchange:e=>{step.pause=e.target.checked;mark();}}),"Wait for human confirmation")));
  });
  scope.append(row(select(state.library.scopes,"Add scope",v=>{if(v)mutate(()=>s.scopes.push({name:v,instruction:"",pause:false}));}),btn("+ Custom",()=>addCustom("Scope name",v=>s.scopes.push({name:v,instruction:"",pause:false})))));main.append(scope);
  const qpanel=panel("Questions",el("p",{className:"muted"},"Provide your answer or leave it blank for the agent."));
  s.questions.forEach((q,i)=>qpanel.append(el("div",{className:"item"},row(el("strong",{},q.text),spacer(),btn("×",()=>mutate(()=>s.questions.splice(i,1)),"small remove","Remove question")),area(q.answer,v=>q.answer=v,"Your answer (optional)",2))));
  const qoptions=[...new Set([...state.library.questions,...(t.questions||[])])].filter(q=>!s.questions.some(x=>x.text===q));
  qpanel.append(row(select(qoptions,"Add question",v=>{if(v)mutate(()=>s.questions.push({text:v,answer:""}));}),btn("+ Custom",()=>addCustom("Question",v=>s.questions.push({text:v,answer:""})))));
  main.append(qpanel);
  const op=panel("Outputs");
  s.outputs.forEach((o,i)=>op.append(el("div",{className:"item"},row(el("strong",{},o),spacer(),btn("×",()=>mutate(()=>s.outputs.splice(i,1)),"small remove","Remove output")))));
  op.append(row(select(state.library.outputs.filter(o=>!s.outputs.includes(o)),"Add deliverable",v=>{if(v)mutate(()=>s.outputs.push(v));}),btn("+ Custom",()=>addCustom("Deliverable",v=>s.outputs.push(v)))),field("Format, destination and acceptance constraints",area(s.constraints,v=>s.constraints=v,"Output constraints (optional)",3)));
  main.append(op,assetPanel(s));
  const copyButton=btn("Copy instruction",()=>copyInstruction(t,s,copyButton),"primary");
  main.append(el("div",{className:"bottom"},el("span",{className:"muted"},s.scopes.length+" scopes · "+s.questions.length+" questions · "+s.assets.length+" assets"),spacer(),copyButton));
}
function assetPanel(s){
  const panelNode=panel("Git assets",el("p",{className:"muted"},"Read-only branch discovery. Files are pinned to the selected commit."));
  s.assets.forEach((a,i)=>panelNode.append(el("div",{className:"item"},row(el("span",{className:"asset-path"},a.path),spacer(),btn("×",()=>mutate(()=>s.assets.splice(i,1)),"small remove","Remove asset")),el("div",{className:"asset-meta"},(a.label||a.repo)+" · "+a.ref+" · "+a.commit.slice(0,12)),select([{value:"reference",label:"Reference"},{value:"inline",label:"Inline content"},{value:"filename",label:"Filename only"}],"Export mode",v=>{if(v){a.mode=v;mark();}},a.mode))));
  if(!repos.length){panelNode.append(el("p",{className:"muted"},"No repositories configured. Start Repack with --repo /path/to/repository."));return panelNode;}
  const repoPicker=select(repos.map(r=>({value:r.id,label:r.name+" — "+r.path})),"Select repository",async v=>{
    selectedRepo=v;selectedRef="";files=[];pinned="";fileSearch="";render();
  },selectedRepo);
  const refHolder=el("div",{className:"field"});
  panelNode.append(row(repoPicker,btn("Refresh",async()=>{try{repos=await api("/api/repos");selectedRef="";files=[];pinned="";render();}catch(e){report(e);}})),refHolder);
  if(selectedRepo){
    const epoch=viewEpoch;
    api("/api/refs?repo="+encodeURIComponent(selectedRepo)).then(refs=>{
      if(epoch!==viewEpoch)return;
      refHolder.replaceChildren(select(refs.map(r=>({value:r.ref,label:r.ref.replace(/^refs\/(heads|remotes)\//,"")})),"Select branch",async ref=>{
        selectedRef=ref;files=[];pinned="";fileSearch="";
        const repo=selectedRepo;
        render();
        if(!ref)return;
        try {const d=await api("/api/files?repo="+encodeURIComponent(repo)+"&ref="+encodeURIComponent(ref));if(selectedRepo!==repo||selectedRef!==ref||session()!==s)return;files=d.files;pinned=d.commit;render();}catch(e){report(e);}
      },selectedRef));
    }).catch(report);
  }
  if(selectedRef&&pinned){
    const result=el("div",{className:"asset-results"});
    const fill=()=>{
      result.replaceChildren();
      const selected=new Set(s.assets.map(a=>a.repo+"\n"+a.commit+"\n"+a.path));
      const matches=files.filter(f=>f.toLowerCase().includes(fileSearch.toLowerCase()));
      matches.slice(0,200).forEach(f=>{
        const key=selectedRepo+"\n"+pinned+"\n"+f;
        const control=el("input",{type:"checkbox",checked:selected.has(key),"aria-label":"Select asset "+f,onchange:e=>{
          if(e.target.checked)s.assets.push({repo:selectedRepo,label:repos.find(r=>r.id===selectedRepo)?.name||selectedRepo,ref:selectedRef,commit:pinned,path:f,mode:"reference"});
          else s.assets=s.assets.filter(a=>a.repo+"\n"+a.commit+"\n"+a.path!==key);
          mark();render();
        }});
        result.append(el("label",{className:"asset-result"},control,f));
      });
      if(matches.length>200)result.append(el("p",{className:"muted"},"Showing first 200 matches; refine search."));
      if(!matches.length)result.append(el("p",{className:"muted"},"No matching files."));
    };
    panelNode.append(el("input",{value:fileSearch,placeholder:"Filter tracked documents","aria-label":"Filter tracked documents",oninput:e=>{fileSearch=e.target.value;fill();}}),result);fill();
  }
  return panelNode;
}
async function copyInstruction(t,s,button){
  button.disabled=true;
  try{
    const payload={topic:{title:t.title,material:t.material},session:clone(s)};
    const result=await api("/api/compile",payload);
    // Localhost is a secure clipboard context. Fallback is a temporary textarea, not a preview.
    let copied=false;
    try{await navigator.clipboard.writeText(result.instruction);copied=true;}catch(_){}
    if(!copied){const box=el("textarea",{"aria-label":"Temporary clipboard buffer"});box.value=result.instruction;document.body.append(box);box.select();copied=document.execCommand("copy");box.remove();}
    if(!copied)throw Error("Clipboard unavailable; allow clipboard access and try again");
    toast("Session instruction copied");
  }catch(e){report(e);}finally{button.disabled=false;}
}
function showLibrary(){
  const b=$("dialog-body");b.replaceChildren(el("h1",{},"Component library"));
  for(const [key,label] of [["scopes","Scopes"],["questions","Questions"],["outputs","Outputs"]]){
    const values=state.library[key];
    const editor=el("textarea",{rows:5,"aria-label":label});editor.value=values.join("\n");
    b.append(panel(label,editor,btn("Apply "+label.toLowerCase(),()=>{
      state.library[key]=[...new Set(editor.value.split("\n").map(v=>v.trim()).filter(Boolean))];mark();render();toast(label+" updated");
    },"small")));
  }
  const p=panel("Presets");
  state.library.presets.forEach((preset,i)=>p.append(row(el("span",{},preset.title),spacer(),btn("Remove",()=>{state.library.presets.splice(i,1);mark();showLibrary();render();},"small"))));
  b.append(p);
  if(!$("dialog").open)$("dialog").showModal();
}
$("new-topic").addEventListener("click",addTopic);
$("topic-search").addEventListener("input",renderNav);
$("show-archived").addEventListener("change",renderNav);
$("save").addEventListener("click",()=>save().catch(report));
$("library").addEventListener("click",showLibrary);
$("close-dialog").addEventListener("click",()=>$("dialog").close());
window.addEventListener("beforeunload",e=>{if(dirty){e.preventDefault();e.returnValue="";}});
document.addEventListener("keydown",e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="s"){e.preventDefault();save().catch(report);}});
(async()=>{try{[state,repos]=await Promise.all([api("/api/workspace"),api("/api/repos")]);const t=state.topics.find(t=>!t.archived);if(t)setTopic(t.id);else render();}catch(e){report(e);}})();
