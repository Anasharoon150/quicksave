const form=document.querySelector("#form"), input=document.querySelector("#url"), statusEl=document.querySelector("#status");
const fetchBtn=document.querySelector("#fetch"), result=document.querySelector("#result"), installBtn=document.querySelector("#install");
let deferredPrompt=null;
function say(msg,error=false){statusEl.textContent=msg;statusEl.classList.toggle("error",error)}
async function fetchPin(url){
  result.classList.add("hidden"); fetchBtn.disabled=true; fetchBtn.textContent="Working…"; say("Finding downloadable media…");
  try{
    const res=await fetch("/api/fetch",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({url})});
    const data=await res.json(); if(!res.ok) throw new Error(data.detail||"Could not process this Pin.");
    document.querySelector("#filename").textContent=data.filename;
    document.querySelector("#filekind").textContent=data.kind==="image"?"Image ready":"Video ready";
    document.querySelector("#fileicon").textContent=data.kind==="image"?"▧":"▶";
    const link=document.querySelector("#download"); link.href="/api/download/"+encodeURIComponent(data.token); link.download=data.filename;
    result.classList.remove("hidden"); say("Ready. Tap Download file to save it.");
  }catch(e){say(e.message||"Something went wrong.",true)}
  finally{fetchBtn.disabled=false;fetchBtn.textContent="Fetch"}
}
form.addEventListener("submit",e=>{e.preventDefault();if(input.value.trim())fetchPin(input.value.trim())});
window.addEventListener("appinstalled",()=>{installBtn.classList.add("hidden");say("QuickSave installed.")});
window.addEventListener("beforeinstallprompt",e=>{e.preventDefault();deferredPrompt=e;installBtn.classList.remove("hidden")});
installBtn.addEventListener("click",async()=>{if(!deferredPrompt)return;deferredPrompt.prompt();await deferredPrompt.userChoice;deferredPrompt=null;installBtn.classList.add("hidden")});
// Android Web Share Target sends shared URL as ?url=...; text/title are also checked for common share formats.
const params=new URLSearchParams(location.search);
const shared=params.get("url")||params.get("text")||"";
if(shared){const match=shared.match(/https?:\/\/(?:www\.)?(?:pinterest\.com|pin\.it)\/[^\s]+/i);if(match){input.value=match[0].replace(/[),.]+$/,"");fetchPin(input.value)}}
if("serviceWorker" in navigator) navigator.serviceWorker.register("/static/sw.js").catch(()=>{});
