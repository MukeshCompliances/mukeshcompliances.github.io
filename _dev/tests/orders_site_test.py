"""Orders on the built site: saved in the firm's own data, and read again after a refresh. Made-up data only.
Run: FB=<firebase folder> xvfb-run -a python3 _dev/tests/orders_site_test.py [folder for pictures]"""
import os,sys
here=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(here,"session_test.py"),encoding="utf8").read().rsplit("\nwith sync_playwright",1)[0]
exec(compile(src,os.path.join(here,"session_test.py"),"exec"));pic=sys.argv[1] if len(sys.argv)>1 else None
with sync_playwright() as p:
    d=tempfile.mkdtemp();c=openb(p,d);pg=c.pages[0];er=[];c.on("weberror",lambda e:"Access is denied for this document" in str(e.error) or er.append(str(e.error)));pg.set_viewport_size({"width":1280,"height":900});login(pg);pg.wait_for_timeout(1500)
    pg.evaluate("""async()=>{const y=bkFyNow();await appDb.collection("bk_books").doc("t1").set({pid:"t1",name:"Test Traders",st:"06",L:{cash:{n:"Cash",g:"cash"},sales:{n:"Sales",g:"sales"},c1:{n:"Alpha Customer",g:"sdr",st:"06"}},I:{a:{n:"Chem A",u:"KGS",r:18,op:{[y]:{q:100,v:10000}}}}});show("bk");bkOpen("t1",y)}""");pg.wait_for_timeout(800)
    pg.click('.bkTab[data-t="ord"]');pg.wait_for_timeout(500);ok("tab opens on the site",pg.locator(".odS").count()==13)
    pg.click('.odS[data-k="so"]');pg.click("#odNew");pg.fill("#oP","Alpha Customer");pg.fill(".olI","Chem A");pg.fill(".olQ","10");pg.fill(".olP","150");pg.click("#oGo");pg.wait_for_timeout(700)
    ok("saved inside the firm",pg.evaluate("Object.keys(__store).filter(k=>/bk_ord/.test(k)).every(k=>k.startsWith('firms/U1/bk_ord/t1_'))&&Object.keys(__store).some(k=>/bk_ord/.test(k))"))
    if pic:pg.screenshot(path=os.path.join(pic,"site_order.png"));pg.evaluate("closeSheet()");pg.click('.odS[data-k="home"]');pg.wait_for_timeout(300);pg.screenshot(path=os.path.join(pic,"site_home.png"))
    pg.reload();state(pg);pg.wait_for_timeout(1200);pg.evaluate("show('bk');bkOpen('t1',bkFyNow());bk.tab='ord';renderBk()");pg.wait_for_timeout(1200)
    ok("still there after a refresh",pg.evaluate("odAll('so').length")==1);ok("another client's books show no orders",pg.evaluate("(async()=>{await appDb.collection('bk_books').doc('t2').set({pid:'t2',name:'Other',st:'06',L:{cash:{n:'Cash',g:'cash'}}});bkOpen('t2',bkFyNow());bk.tab='ord';renderBk();await new Promise(r=>setTimeout(r,800));return odAll('so').length})()")==0)
    # two people in the same firm: what one saves the other sees; purchase voucher finds the MRN without the orders page being opened first
    pg.evaluate("""async()=>{const T=todayStr();await appDb.collection("bk_books").doc("t1").set({L:{v1:{n:"Good Vendor",g:"scr",st:"06"},purch:{n:"Purchase",g:"purch"},icgst:{n:"Input CGST",g:"dt"},isgst:{n:"Input SGST",g:"dt"},round:{n:"Round Off",g:"iexp"}}},{merge:true});
      await appDb.collection("bk_ord").doc("t1_other").set({pid:"t1",d:{p1:{k:"po",no:"PO/9",d:T,party:"v1",cur:"INR",fx:1,st:"ok",at:"1",by:"U2",ln:[{it:"a",q:10,p:90}]},m1:{k:"mrn",no:"MRN/9",d:T,party:"v1",po:"p1",st:"ok",at:"1",by:"U2",ch:"C9",ln:[{it:"a",pl:0,q:10,cq:10,ok:10,rej:0,keep:0}]}}});bk.tab="day";bkOpen("t1",bkFyNow())}""");pg.wait_for_timeout(900)
    pg.evaluate("()=>{od.pid='';od.un=null;od.ready=false;od.D={};bkNewOf('purch')}");pg.wait_for_timeout(900);ok("two people: the other's MRN is offered in the purchase voucher",pg.locator("#odAgS").count()==1 and "MRN/9" in pg.inner_text("#odAgS"))
    pg.select_option("#odAgS",index=1);pg.wait_for_timeout(500);pic and pg.screenshot(path=os.path.join(pic,"site_purch.png"));pg.click("#bvGo");pg.wait_for_timeout(900);ok("saved and tied in the firm's data",pg.evaluate("Object.keys(odGet('m1').inv||{}).length")==1 and pg.evaluate("odMatch(odGet('m1')).st")=="ok")
    # who saves first gets the first number: four people press Save together, each with the same number on the screen
    r=pg.evaluate("""async()=>{const shown=odNext("so"),mk=i=>odPut({k:"so",d:todayStr(),party:"c1",st:"ok",ln:[{it:"a",q:i,p:1}]},"new"),ids=await Promise.all([1,2,3,4].map(mk)),nos=ids.map(i=>odGet(i).no);const later=odGet(await mk(5)).no;
      const saved=Object.values(__store).flatMap(d=>Object.values(d.d||{})).filter(x=>x.k==="so"&&x.party==="c1").map(x=>x.no);return{shown,nos,later,saved,retry:window.__retry||0}}""")
    ok("saved together: four different numbers in a row "+str(sorted(r["nos"])),sorted(r["nos"])==["SO/26-27/%04d"%i for i in range(int(r["shown"][-4:]),int(r["shown"][-4:])+4)] and r["retry"]>0);ok("the next one gets the next number, none missing or twice",int(r["later"][-4:])==int(max(r["nos"])[-4:])+1 and len(set(r["saved"]))==len(r["saved"]))
    r=pg.evaluate("""async()=>{const p=odGet("p1"),A=Object.assign({},p,{nar:"first"}),B=Object.assign({},p,{nar:"second"});const res=await Promise.allSettled([odPut(A,"edit"),odPut(B,"edit")]);const ok=res.filter(x=>x.status==="fulfilled").length,why=res.filter(x=>x.status!=="fulfilled").map(x=>odWhy(x.reason)).join();
      const one=odGet("p1").nar;const m=await Promise.allSettled([1,2,3].map(i=>odAdd("p1",n=>Object.assign({},n,{snt:Object.assign({},n.snt||{},{["x"+i]:"1"})}),"add")));return{ok,why,one,adds:Object.keys(odGet("p1").snt||{}).length}}""");ok("two change the same order: the first one stays, the second is told",r["ok"]==1 and "Someone else" in r["why"] and r["one"] in("first","second"));ok("small additions of several people are all kept",r["adds"]==3)
    if pic:
        for k in("mrn","po"):pg.evaluate("k=>{closeSheet();bk.tab='ord';od.sub=k;renderBk();odForm(k)}",k);pg.wait_for_timeout(300);pg.screenshot(path=os.path.join(pic,"site_form_"+k+".png"))
    c.close();ok("no page errors",not er);er and print(er[:3])
print(("%d FAILED"%len(bad)) if bad else "0 failed");os._exit(1 if bad else 0)
