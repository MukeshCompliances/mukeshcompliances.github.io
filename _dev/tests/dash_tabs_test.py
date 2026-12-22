"""Dashboard tabs (new look) and the fee estimates. Made-up data only. Run: FB=<firebase folder> python3 _dev/tests/dash_tabs_test.py [folder for pictures]"""
import os,sys
here=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(here,"session_test.py"),encoding="utf8").read().rsplit("\nwith sync_playwright",1)[0]
exec(compile(src,os.path.join(here,"session_test.py"),"exec"));pic=sys.argv[1] if len(sys.argv)>1 else None
MK="""()=>{const A=[];let n=0;const add=(code,name,cat,period,due,g,st)=>A.push({id:"t"+(++n),code,name,category:cat,period,dueDate:due,gstin:g||"",status:st||"pending",client:"SAMPLE TRADERS PRIVATE LIMITED",clientId:"P0",proofs:[]});
 const H="06AAACX1234A1Z1",M="27AAACX1234A1ZX";[["Apr 2026","05"],["May 2026","06"],["Jun 2026","07"],["Jul 2026","08"],["Aug 2026","09"],["Sep 2026","10"],["Oct 2026","11"],["Nov 2026","12"]].forEach(([p,m])=>{[H,M].forEach(g=>{add("GSTR-1","GSTR-1","gst",p,"2026-"+m+"-11",g);add("GSTR-3B","GSTR-3B","gst",p,"2026-"+m+"-20",g)});add("TDS-PAY","TDS / TCS deposit (challan)","it",p,"2026-"+m+"-07");add("PF","PF","pf",p,"2026-"+m+"-15")});
 add("DPT-3","DPT-3","roc","FY 2025-26","2026-06-30");add("AOC-4","AOC-4","roc","FY 2025-26","2026-10-30");add("ADV","Advance tax – 1st (15%) instalment","it","FY 2026-27","2026-06-15");add("GSTR-1","GSTR-1","gst","Done","2026-05-11",H,"filed_proof");
 items=A;ntItems=[{id:"n1",dept:"gst",status:"new",client:"SAMPLE TRADERS PRIVATE LIMITED",clientId:"P0",f:{form:"DRC-01",dueDate:todayStr()}}];DS_BK=[];DS_BK_AT=Date.now();window.__o=[];openDetail=id=>window.__o.push(id);render();return A.length}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,w,h in(("m",390,844),("d",1366,900)):
        c=b.new_context(viewport={"width":w,"height":h},is_mobile=n=="m",has_touch=n=="m",timezone_id="Asia/Kolkata",locale="en-IN");c.route("**/*",route);c.add_init_script(SEED);calm(c);pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)));pg.clock.set_system_time("2026-12-22T11:50:00Z")
        login(pg,"?look=new");pg.wait_for_timeout(1500);pg.evaluate("document.querySelectorAll('#wnCard').forEach(e=>e.remove())");pg.evaluate(MK);pg.wait_for_timeout(500);pg.evaluate("document.querySelectorAll('#wnCard').forEach(e=>e.remove())");J=pg.evaluate
        ok(n+" tabs with counts",J("[...document.querySelectorAll('.dsT')].map(b=>b.dataset.g+b.querySelector('b').textContent).join()")=="nt1,gst32,tds8,it1,roc2,pf8")
        ok(n+" tab counts add up to all pending",J("[...document.querySelectorAll('.dsT b')].reduce((s,b)=>s+ +b.textContent,0)===dsPrio([]).length"))
        ok(n+" at most 5 important lines, notice first",J("document.querySelectorAll('.dsL').length")==5 and "DRC-01" in pg.inner_text(".dsL >> nth=0"))
        ok(n+" GST: 2 lines, 32 months, none lost",J("[document.querySelectorAll('.dsR').length,document.querySelectorAll('.dsC').length].join()")=="2,32")
        ok(n+" both states can be told apart",J("[...document.querySelectorAll('.dsC')].filter(x=>/May 2026/.test(x.textContent)).map(x=>x.textContent.slice(-2)).sort().join()")=="HR,HR,MH,MH")
        pg.screenshot(path=pic+f"/{n}_gst.png") if pic else 0
        pg.click(".dsT[data-g=tds]");pg.wait_for_timeout(150);tx=pg.inner_text(".dsBody");ok(n+" TDS deposit: interest, not the return's daily fee","1.5%" in tx and "200/day" not in tx and "about" not in tx)
        pg.click(".dsC >> nth=0");ok(n+" a month button opens its entry",J("__o.length===1&&items.find(i=>i.id===__o[0]).code==='TDS-PAY'"))
        pg.locator(".dsL",has_text="GSTR-3B").click();pg.wait_for_timeout(150);ok(n+" an important line with many months opens its tab",J("document.querySelector('.dsT.on').dataset.g")=="gst")
        pg.click(".dsT[data-g=roc]");pg.wait_for_timeout(150);tx=pg.inner_text(".dsBody");ok(n+" DPT-3: multiple of fee; AOC-4: per day","12 times" in tx and "5,300" in tx)
        ok(n+" GST fee stops at the maximum",J("[dsAmt({code:'GSTR-1'},225),dsAmt({code:'GSTR-1'},164),dsAmt({code:'TDS-PAY'},198),dsAmt({code:'TDS-SAL'},10),dsAmt({code:'DPT-3'},175)].join()")=="10000,8200,0,2000,0")
        ok(n+" no sideways scroll",J("document.documentElement.scrollWidth<=innerWidth"));ok(n+" no page errors",not er);er and print(er[:2])
        pg.screenshot(path=pic+f"/{n}_full.png",full_page=True) if pic else 0
        J("document.documentElement.classList.remove('lk');render()");ok(n+" old look keeps its list",J("document.querySelectorAll('.dsP').length===8&&!document.querySelector('.dsT')"));c.close()
print(("%d FAILED"%len(bad)) if bad else "0 failed");os._exit(1 if bad else 0)
