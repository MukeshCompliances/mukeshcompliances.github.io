/* New look: small changes to the page frame only (icons for the menu, "More" on phones, account buttons inside the top bar). No feature is touched. */
(function(){if(!document.documentElement.classList.contains("lk"))return;
const P={nDash:"<path d='M4 13h6V4H4zM14 20h6V4h-6zM4 20h6v-3H4z'/>",nList:"<path d='M9 6h11M9 12h11M9 18h11M4 6l1 1 2-2M4 12l1 1 2-2M4 18l1 1 2-2'/>",nClients:"<path d='M4 20V5h9v15M13 9h7v11M2 20h20M7 9h3M7 13h3M16 13h1M16 16h1'/>",nVault:"<path d='M6 11h12v9H6zM8.5 11V7.5a3.5 3.5 0 0 1 7 0V11'/>",nDocs:"<path d='M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6'/>",nNt:"<path d='M3 6h18v13H3zM3 7l9 7 9-7'/>",nIns:"<path d='M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z'/>",nLu:"<path d='M12 4v16M5 20h14M5 7h14M5 7l-3 7h6zM19 7l-3 7h6z'/>",nMn:"<path d='M4 5h6a2 2 0 0 1 2 2v13a2 2 0 0 0-2-2H4zM20 5h-6a2 2 0 0 0-2 2v13a2 2 0 0 1 2-2h6z'/>",nTeam:"<circle cx='9' cy='8' r='3.5'/><path d='M3 20c0-4 3-6 6-6s6 2 6 6M16 5a3.5 3.5 0 0 1 0 6.5M18 14.5c2 .8 3 2.8 3 5.5'/>",nBk:"<path d='M5 4h14v16H5zM9 4v16M12 9h4M12 13h4'/>",addBtn:"<path d='M12 5v14M5 12h14'/>",lkMore:"<path d='M4 7h16M4 12h16M4 17h16'/>"};
const nav=document.querySelector("header nav"),head=document.querySelector("header");if(!nav)return;
const more=document.createElement("button");more.id="lkMore";more.type="button";more.className="lkP";more.setAttribute("aria-expanded","false");nav.appendChild(more);
["nDash","nList","nClients","nNt"].forEach((id,i)=>{const b=document.getElementById(id);if(b)b.classList.add("lkP")});
const W={hi:["और","बंद"],en:["More","Close"],zh:["更多","关闭"]};
const EMO=/^[\s]*(?:[\u{1F000}-\u{1FAFF}\u2600-\u27BF\u2B00-\u2BFF]\uFE0F?|\+)\s*/u;
const setT=(n,v)=>{if(n.nodeValue!==v)n.nodeValue=v};
function tidy(){let l="en";try{l=localStorage.getItem("cr_lang2")||"en"}catch(e){}
  const open=nav.classList.contains("open"),w=(W[l]||W.en)[open?1:0];if(more.textContent!==w)more.textContent=w;more.setAttribute("aria-expanded",String(open));
  nav.querySelectorAll("button").forEach(b=>{if(P[b.id]&&!b.style.getPropertyValue("--ic"))b.style.setProperty("--ic",'url("data:image/svg+xml,'+encodeURIComponent("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='#000' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'>"+P[b.id]+"</svg>")+'")');
    const n=b.firstChild;if(n&&n.nodeType===3&&EMO.test(n.nodeValue))setT(n,n.nodeValue.replace(EMO,""))});
  document.querySelectorAll("#partBar button").forEach(b=>{const n=b.firstChild;if(n&&n.nodeType===3)setT(n,n.nodeValue.replace(EMO,""))});
  const sb=document.getElementById("siteBar");if(sb){if(sb.parentNode!==head)head.appendChild(sb);document.documentElement.classList.add("lkBar");
    const m=sb.querySelector("#sbMsg");if(m&&m.title!==m.textContent)m.title=m.textContent;const n=m&&m.firstChild;if(n&&n.nodeType===3)setT(n,n.nodeValue.replace(EMO,""));
    sb.classList.toggle("lkWarn",/fde8e8|fff3cd|253, 232, 232|255, 243, 205/.test(sb.style.background))}}
more.onclick=e=>{e.stopPropagation();nav.classList.toggle("open");tidy()};
document.addEventListener("click",e=>{if(nav.classList.contains("open")&&e.target!==more){nav.classList.remove("open");tidy()}});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&nav.classList.contains("open")){nav.classList.remove("open");tidy()}});
let q=0;const run=()=>{if(q)return;q=1;Promise.resolve().then(()=>{q=0;tidy()})};
new MutationObserver(run).observe(head,{childList:true,subtree:true,characterData:true});new MutationObserver(run).observe(document.body,{childList:true});tidy()})();
