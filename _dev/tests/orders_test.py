"""Orders, purchase, MRN and stock value (ROADMAP Part C). Made-up data only, clicks through the real screens.
Run: python3 _dev/tests/orders_test.py [folder for pictures]   (APP=<other index.html> tests another copy)"""
import os,sys,json
from playwright.sync_api import sync_playwright
here=os.path.dirname(os.path.abspath(__file__));APP=os.environ.get("APP",os.path.join(here,"..","index.html"));pic=sys.argv[1] if len(sys.argv)>1 else None
n=[0,0]
def ok(name,c,info=""):
    n[0 if c else 1]+=1
    if not c or os.environ.get("V"):print("✔" if c else "✖",name,"" if c else info)
SEED="""()=>{const y=bkFyOfD(todayStr());const S={books:{x:{pid:"x",name:"Test Traders",st:"06",fy0:y,L:{cash:{n:"Cash",g:"cash"},bank:{n:"Bank",g:"bank"},sales:{n:"Sales",g:"sales"},purch:{n:"Purchase",g:"purch"},round:{n:"Round Off",g:"iexp"},
 ocgst:{n:"Output CGST",g:"dt"},osgst:{n:"Output SGST",g:"dt"},oigst:{n:"Output IGST",g:"dt"},icgst:{n:"Input CGST",g:"dt"},isgst:{n:"Input SGST",g:"dt"},iigst:{n:"Input IGST",g:"dt"},
 c1:{n:"Alpha Customer",g:"sdr",st:"06"},v1:{n:"Good Vendor",g:"scr",st:"06",em:"owner2@example.com",ph:"9999999999"},v2:{n:"New Vendor",g:"scr",st:"06"}},
 I:{a:{n:"Chem A",u:"KGS",r:18,hsn:"2801",op:{[y]:{q:100,v:10000}}}}}},vm:{}};localStorage.setItem(BK_LK,JSON.stringify(S));localStorage.removeItem(OD_LK);show("bk");bk.pid="x";bk.fy=y;bkLoadLocal();bk.tab="ord";od.pid="";od.sub="home";renderBk()}"""
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={"width":1200,"height":900});er=[];pg.on("pageerror",lambda e:er.append(str(e)))
    pg.route("**/*",lambda r:r.continue_() if r.request.url.startswith("file:") else r.abort())
    pg.goto("file://"+os.path.abspath(APP));pg.wait_for_timeout(1500);E=pg.evaluate;E(SEED);pg.add_style_tag(content="#wnCard{display:none!important}")
    ans=[""];pg.on("dialog",lambda d:d.accept(ans[0]))
    w=lambda ms=250:pg.wait_for_timeout(ms)
    def shot(x):
        if pic:pg.screenshot(path=os.path.join(pic,x+".png"))
    def click(s):pg.click(s);w()
    err=lambda:E("($('#odE')||{}).textContent||''")
    def sub(k):E("k=>{closeSheet();od.sub=k;renderBk()}",k)
    def latest(k):return E("k=>odAll(k).sort((a,b)=>a.no<b.no?1:-1)[0]",k)
    opn=lambda k:(E("k=>odOpen(odAll(k).sort((a,b)=>a.no<b.no?1:-1)[0].id)",k),w())
    free=lambda:E("odFree().a")
    ok("tab is in the menu",pg.locator('.bkTab[data-t="ord"]').count()==1);shot("home")
    # --- settings
    sub("set");pg.fill("#sCp","Alpha Customer");pg.fill("#sCl","9000");pg.select_option("#sB","1");pg.select_option("#sDt","1");click("#sGo");S=E("odSet()")
    ok("settings saved",S["cr"]["c1"]["lim"]==9000 and S["batch"] and S["dates"],json.dumps(S));shot("settings")
    pg.select_option("#sM","lifo");click("#sGo");ok("LIFO under AS 2 warns first",E("odSet().method")=="fifo" and "LIFO" in err(),err())
    ans[0]="";click("#sGo");ok("method does not change without a reason",E("odSet().method")=="fifo",err())
    ans[0]="owner wants it";click("#sGo");ok("method changes with a reason, kept on record",E("odSet().method")=="lifo" and "owner wants it" in json.dumps(E("odSet().ch")))
    sub("set");pg.select_option("#sM","fifo");click("#sGo")
    # --- technical sheet, requisition, rate request, PO
    sub("ts");click(".odTs");pg.fill("#tsG","Tech");pg.fill("#tsP","99.5%");pg.check("#tsC");click("#tsGo")
    ok("technical sheet v1",E("odSpec('a').v")==1)
    sub("rq");click("#odNew");pg.fill("#oDep","Store");pg.fill(".olI","Chem A");pg.fill(".olQ","50");click("#oAdd");L=pg.locator("#odLn .olR");L.nth(1).locator(".olI").fill("Pens");w()
    ok("other item (pens) is told apart from stock","Not a stock item" in L.nth(1).inner_text() and L.nth(1).locator(".olU").is_visible());L.nth(1).locator(".olQ").fill("20");click("#oGo");rq=latest("rq")
    ok("requisition with a chemical and pens",[l["it"] for l in rq["ln"]]==["a","~Pens|NOS"] and rq["dep"]=="Store",json.dumps(rq)+err());ok("no window opens by itself after saving",not E("$('#ov').classList.contains('on')") and E("od.sub")=="rq")
    sub("rfq");click("#odNew");pg.select_option("#fR",rq["id"]);w();ok("rate request asks which items and suppliers",pg.locator(".fI").count()==2);pg.locator(".fI").nth(1).uncheck()
    for v in("Good Vendor","New Vendor"):pg.fill("#fA",v);click("#fG")
    click("#fO");ok("rate request made, nothing opened",len(E("odAll('rfq')"))==1 and latest("rfq")["it"]=="a" and not E("$('#ov').classList.contains('on')"),err());opn("rfq")
    c=pg.locator("#sheet .olR");c.nth(0).locator(".vP").fill("90");c.nth(1).locator(".vP").fill("80");click("#vSv");shot("rates")
    ok("rates of both kept",sorted(x["p"] for x in latest("rfq")["vs"].values())==["80","90"])
    ans[0]="ok";pg.locator('#sheet .olR[data-v="v1"] .vOk').click();w();ok("vendor approved for the item",E("odSet().av.a.v1")is True and E("odNotAppr('a','v2')") and not E("odNotAppr('a','v1')"))
    click("#vAl");m=pg.input_value("#shT");ok("rate mail carries item, qty and technical terms","Chem A" in m and "50" in m and "99.5%" in m,m);h=pg.locator(".shM").nth(0).get_attribute("href");ok("opens an Outlook draft for each supplier",pg.locator(".shR").count()==2 and h.startswith("https://outlook.office.com/mail/deeplink/compose?to=owner2%40example.com&subject=Rate%20request") and "99.5%25" in h,h)
    pg.locator(".shE").nth(1).fill("owner2@example.com");pg.evaluate("document.querySelectorAll('.shM').forEach(a=>a.addEventListener('click',e=>e.preventDefault()))");pg.locator(".shM").nth(1).click();w();ok("typed e-mail kept in the ledger, draft noted",E("bk.book.L.v2.em")=="owner2@example.com" and bool(latest("rfq")["vs"]["v2"].get("ml")));shot("mail");click("#odX")
    # --- PO only from a requisition
    sub("po");click("#odNew");shot("po_empty");click("#oGo");ok("no PO without a requisition",len(E("odAll('po')"))==0 and "requisition" in err(),err())
    pg.select_option("#oSrc",rq["id"]);w();o=pg.inner_text("#oP");ok("items come from the requisition",pg.locator("#odLn .olR").count()==2 and pg.locator("#oAdd").count()==0);ok("only suppliers of these items, with their rates","Good Vendor" in o and "1 rates" in o and "not approved" in o,o)
    pg.locator("#odLn .olX").nth(1).click();w();o=pg.inner_text("#oP");ok("rate and lowest shown for one item","90.00" in o and "(lowest)" in o,o);pg.select_option("#oP","Good Vendor");w();ok("rate filled from the quotation",pg.input_value(".olP")=="90");shot("po_form")
    pg.fill("#oDue",E("bkAddD(todayStr(),-1)"));click("#oGo");po=latest("po");ok("PO approved, carries sheet v1 and its requisition",po["st"]=="ok" and po["ln"][0]["sv"]==1 and po["ln"][0]["rq"]==rq["id"] and E("odRqNos(odAll('po')[0])")==rq["no"],json.dumps(po)+err())
    ok("requisition knows: chemical ordered, pens pending",[l["pend"] for l in E("odRqLines(odAll('rq')[0])")]==[0,20]);ok("list says part pending","PO part pending" in E("odTxt(odState(odAll('rq')[0]))"));opn("rq");shot("requisition")
    sub("ts");click(".odTs");pg.fill("#tsP","98%");click("#tsGo");ok("a new sheet version does not touch the old PO",E("odSpec('a').v")==2 and latest("po")["ln"][0]["sv"]==1 and "99.5%" in E("odSpecT('a',1)"))
    # --- MRN: full form, supplier first, then his pending orders
    opn("po");ok("PO says no MRN yet","MRN" in pg.inner_text("#sheet") and pg.locator("#sheet .odGo").count()==0)
    sub("mrn");click("#odNew");ok("MRN form opens in full, with only suppliers who have a pending PO",pg.locator("#oVeh").count()==1 and "Good Vendor" in pg.inner_text("#oP") and "New Vendor" not in pg.inner_text("#oP"));click("#oGo");ok("order must be chosen",bool(err()))
    pg.select_option("#oP","Good Vendor");w();ok("his only order comes by itself",pg.input_value("#oSrc")==po["id"] and pg.input_value(".olQ")=="50" and E("odNext('mrn')") in pg.inner_text("#sheet h3"));shot("mrn_form")
    pg.fill(".olQ","60");ok("excess over the order shown at once","over the order by 10" in pg.inner_text(".olM") and "Allowance is 0%" in pg.inner_text(".olM"),pg.inner_text(".olM"));click("#oGo");ok("excess above the allowance is stopped first",len(E("odAll('mrn')"))==0 and "10" in err(),err())
    pg.fill(".olC","50");pg.fill(".olQ","48");pg.fill("#oVeh","TEST-1");pg.fill("#oCh","B-1");click("#oGo");mr=latest("mrn");ok("MRN saved, list shown",mr["st"]=="prov" and not mr["ln"][0].get("xs") and "Provisional" in pg.inner_text("#bkBody"),json.dumps(mr)+err());shot("mrn_list")
    pg.click(".odPb");ok("print from the list, invoice-like, subject to check",all(x in pg.inner_text("#bkPrint") for x in("SUBJECT TO QUALITY AND QUANTITY CHECK","MATERIAL RECEIPT NOTE",po["no"],rq["no"],"TEST-1","PO Qty","Checked by")),pg.inner_text("#bkPrint"));shot("print_prov");pg.click("#bkPx");w()
    f=free();ok("provisional MRN: goods in check, not in free stock",f["chk"]==48 and f["free"]==100,json.dumps(f))
    opn("mrn");ok("MRN shows order, short and balance","short 2" in pg.inner_text("#sheet") and "ordered 50" in pg.inner_text("#sheet") and "still pending 2" in pg.inner_text("#sheet"),pg.inner_text("#sheet"))
    click("#oMsg");m=pg.input_value("#shT");ok("provisional MRN draft","SUBJECT TO" in m and "Provisional MRN" in pg.inner_text("#sheet h3"));E("document.querySelectorAll('.shM').forEach(a=>a.addEventListener('click',e=>e.preventDefault()))");pg.locator(".shM").click();w();ok("draft of the provisional MRN noted",bool(latest("mrn")["snt"].get("p")) and E("odToSend(odAll('mrn')[0])")=="");click("#odX")
    opn("po");ok("PO lists its MRN with qty",pg.locator("#sheet .odGo").count()==1 and mr["no"] in pg.inner_text("#sheet") and "48" in pg.inner_text("#sheet .odGo"));click("#sheet .odGo");ok("pressing it opens the MRN",mr["no"] in pg.inner_text("#sheet h3"))
    ok("rupee order ignores an exchange rate",E("odAmt({cur:'INR',fx:100,ln:[{q:120,p:1050}]})")==126000 and E("odAmt({cur:'USD',fx:80,ln:[{q:2,p:10}]})")==1600)
    ok("PO balance = 2",E("odPoLines(odAll('po')[0])[0].pend")==2)
    ok("payment warned while in check","MRN/" in E("bkPost({t:'pay',d:todayStr(),no:'9',ln:[{l:'v1',a:100},{l:'bank',a:-100}]}).warn||''"))
    opn("mrn");click("#oQc");pg.fill(".qR","3");ok("passed works itself out",pg.input_value(".qO")=="45" and pg.locator(".qKp").is_disabled());pg.fill(".qO","48");click("#qGo");ok("check must add up","51" in err(),err());pg.fill(".qO","45")
    click("#qGo");ok("reason needed for rejection",bool(err()));pg.fill(".qW","wet");click("#qGo");ok("batch needed",bool(err()));pg.fill(".qB","B1");click("#qGo");ok("expiry needed",bool(err()))
    pg.fill(".qM",E("todayStr()"));pg.fill(".qE",E("bkAddD(todayStr(),40)"));click("#qGo");f=free();ok("final MRN: 45 free, none in check",f["grn"]==45 and f["free"]==145 and f["chk"]==0,json.dumps(f)+err())
    ok("rejected goes back to the PO balance",E("odPoLines(odAll('po')[0])[0].pend")==5);ok("final MRN waits to be sent too",E("odToSend(odAll('mrn')[0])")=="f")
    opn("mrn");click("#oPr");ok("final print",all(x in pg.inner_text("#bkPrint") for x in("FINAL","Accepted","Rejected","Batch: B1","wet")));shot("print_final");pg.click("#bkPx");opn("mrn");click("#oMsg");m=pg.input_value("#shT");ok("vendor message: short and rejected","short 2" in m and "REJECTED 3" in m and "wet" in m,m);click("#odX")
    ok("vendor rating",E("odRate('v1')")=={"n":1,"ont":0,"rej":6.3},json.dumps(E("odRate('v1')")))
    # --- excess with an allowance; other items never touch stock
    r=E("""async()=>{await odWrite('x_set',{set:{exP:10}});const p={k:'po',no:'PA/T1',d:todayStr(),party:'v2',cur:'INR',fx:1,st:'ok',ln:[{it:'a',q:100,p:10},{it:'~Pens|NOS',q:20,p:5}]};const id=await odPut(p,'new');odForm('mrn',{party:'v2',po:id,ln:odFrom('mrn',odGet(id)).ln});return id}""");w();q=pg.locator(".olQ");q.nth(0).fill("110");w();ok("within 10%: accepted","Within the 10% allowance" in pg.inner_text("#odLn"));q.nth(0).fill("115");w();click("#oGo");click("#oGo")
    x=latest("mrn");ok("above it: recorded, extra 5 marked for return",x["ln"][0].get("xs")==5,json.dumps(x)+err());opn("mrn");click("#oQc");ok("return is prefilled in the check",pg.locator(".qR").nth(0).input_value()=="5" and pg.locator(".qO").nth(0).input_value()=="110")
    pg.locator(".qR").nth(0).fill("0");pg.locator(".qO").nth(0).fill("115");click("#qGo");ok("cannot pass more than the allowance","at least 5" in err(),err());E("closeSheet()")
    ok("pens stay out of stock",E("Object.keys(odFree())")==["a"]);E("async()=>{const m=odAll('mrn').find(m=>odGet(m.po).no=='PA/T1');await odPut(Object.assign({},m,{st:'x'}),'t');await odPut(Object.assign({},odGet(m.po),{st:'x'}),'t');await odWrite('x_set',{set:{exP:0}})}")
    # --- bill and matching, through the real voucher form
    E("()=>{closeSheet();od.sub='mrn';renderBk();bkNewOf('purch')}");w();ok("purchase voucher offers the MRN with its PO",mr["no"] in pg.inner_text("#odAgS") and po["no"] in pg.inner_text("#odAgS"),pg.inner_text("#odAg") if pg.locator("#odAg").count() else "none")
    pg.select_option("#odAgS",mr["id"] if "id" in mr else 0);w();ok("bill form filled from the MRN",pg.input_value(".biQ")=="45" and pg.input_value(".biP")=="90" and pg.input_value("#bvInv")=="B-1" and pg.input_value("#bvParty")=="Good Vendor" and rq["no"] in pg.inner_text("#odAg"));pg.fill("#odSd","2026-12-20");shot("purchase")
    pg.fill(".biP","95");pg.locator(".biP").dispatch_event("input");w();click("#bvGo");w(500);ok("supplier invoice date, MRN and PO kept in the voucher",E("bkV().find(v=>v.t==='purch').gst.x.sd")=="2026-12-20" and mr["no"] in E("bkV().find(v=>v.t==='purch').gst.x.oref"));ok("bill saved and tied",len(E("odAll('mrn').find(m=>m.st!=='x').inv||{}"))==1,pg.inner_text("#bvE") if pg.locator("#bvE").count() else "")
    ok("rate above PO → held",E("odMatch(odAll('mrn').find(m=>m.st!=='x')).st")=="hold");f=free();ok("billed goods counted once",f["books"]==145 and f["grn"]==0 and f["free"]==145,json.dumps(f))
    E("()=>{closeSheet();odOpen(odAll('mrn').find(m=>m.st!=='x').id)}");w();ans[0]="agreed";click("#oMo");ok("difference accepted by the approver",E("odMatch(odAll('mrn').find(m=>m.st!=='x')).st")=="okd" and not E("odHeld('v1').length"))
    vid=E("Object.keys(odAll('mrn').find(m=>m.st!=='x').inv)[0]");E("async i=>{const v=bkV().find(x=>x.id===i);await bkMerge('bk_vm',v.doc,{v:{[i]:{del:true,at:new Date().toISOString()}}},true)}",vid);w();f=free();ok("bill deleted → goods unbilled again",f["books"]==100 and f["grn"]==45,json.dumps(f))
    # --- sales
    sub("so");click("#odNew");pg.fill("#oP","Alpha Customer");pg.fill(".olI","Chem A");pg.fill(".olQ","60");pg.fill(".olP","150");pg.fill("#oPo","CP-7");click("#oGo");so=latest("so");ok("order within the limit (9,000)",so["st"]=="ok" and not so.get("cw"),json.dumps(so)+err())
    ok("order keeps stock aside",free()["free"]==85)
    sub("so");click("#odNew");pg.fill("#oP","Alpha Customer");pg.fill(".olI","Chem A");pg.fill(".olQ","1");pg.fill(".olP","150");click("#oGo");ok("credit limit crossed: warned first",len(E("odAll('so')"))==1 and "9,000" in err(),err());E("closeSheet()")
    opn("so");click("#oDn");ok("delivery note filled from the order",pg.input_value(".olQ")=="60");pg.fill(".olQ","70");click("#oGo");ok("cannot send more than ordered",len(E("odAll('dn')"))==0 and "60" in err(),err())
    pg.fill(".olQ","40");click("#oGo");ok("part delivery",E("odSoLines(odAll('so')[0])[0].pend")==20,err());f=free();ok("sent goods leave free stock once",f["out"]==40 and f["res"]==20 and f["free"]==85,json.dumps(f))
    opn("dn");click("#oInv");ok("invoice filled with order no.",pg.input_value(".biQ")=="40" and pg.input_value("#bx_ord")=="CP-7" and pg.input_value("#bx_del")==latest("dn")["no"]);shot("invoice");click("#bvGo");w(500);f=free();ok("invoice moves the stock, free unchanged",f["books"]==60 and f["out"]==0 and f["free"]==85,json.dumps(f))
    E("closeSheet()");opn("dn");ok("no second invoice",pg.locator("#oInv").count()==0)
    opn("so");shot("order");ans[0]="customer said no";click("#oCl");L=E("odSoLines(odAll('so')[0])[0]");ok("ordered = sent + pending + closed",L["del"]==40 and L["cl"]==20 and L["pend"]==0)
    E("async()=>{await odWrite('x_set',{set:{neg:'stop',cr:{c1:{lim:''}}}})}");sub("so");click("#odNew");pg.fill("#oP","Alpha Customer");pg.fill(".olI","Chem A");pg.fill(".olQ","500");pg.fill(".olP","150");click("#oGo");opn("so");click("#oDn");click("#oGo");click("#oGo");ok("more than stock is stopped",len(E("odAll('dn')"))==1 and bool(err()),err());E("closeSheet()")
    # --- sales return → credit note
    sub("sr");click("#odNew");pg.fill("#oP","Alpha Customer");pg.fill(".olI","Chem A");pg.fill(".olQ","5");pg.fill("#oRef","1");click("#oGo");ok("returned goods are in check first",free()["chk"]==5,err());opn("sr");click("#oQc");pg.fill(".qB","B1");pg.fill(".qE",E("bkAddD(todayStr(),40)"));click("#qGo");ok("return passed",latest("sr")["st"]=="ok",err());opn("sr");click("#oCn");ok("credit note filled",pg.input_value(".biQ")=="5");E("closeSheet()")
    # --- second look (23 Dec): edit, cancel, odd names, two people, bills of other items, speed, data file
    nm='<img src=x onerror="window.__x=1"> 5" & \'A\'';E("async n=>{closeSheet();await bkMerge('bk_books','x',{I:{odd:{n,u:'KGS',r:18,op:{}}},L:{stat:{n:'Printing & Stationery',g:'iexp'}}},true);await odWrite('x_set',{set:{neg:'warn',batch:false,dates:false,exP:0}})}",nm)
    sub("rq");click("#odNew");pg.fill(".olI",nm);pg.fill(".olQ","5");click("#oAdd");pg.locator(".olI").nth(1).fill('Pens 5" | "blue"');w();pg.locator(".olQ").nth(1).fill("3");click("#oGo");r5=latest("rq");opn("rq");ok("odd item names are kept and never run as code",r5["ln"][0]["it"]=="odd" and r5["ln"][1]["it"].startswith("~Pens 5") and nm in pg.inner_text("#sheet") and not E("window.__x"),json.dumps(r5))
    click("#oEd");ok("requisition opens for a change with its items",pg.locator(".olI").nth(0).input_value()==nm and pg.locator(".olQ").nth(1).input_value()=="3");pg.locator(".olQ").nth(1).fill("4");click("#oGo");ok("changed, earlier version kept in the history",latest("rq")["ln"][1]["q"]==4 and '"was"' in json.dumps(latest("rq")["h"]),err())
    click('.odO[data-id="'+r5["id"]+'"]');click("#oPoN");pg.select_option("#oP","Good Vendor") if "Good Vendor" in pg.inner_text("#oP") else pg.select_option("#oP","*");w();"Good Vendor" in (pg.input_value("#oP") or "") or pg.select_option("#oP","Good Vendor");w()
    for i in(0,1):pg.locator(".olP").nth(i).fill("10")
    click("#oGo");p5=latest("po");ok("PO for both",[l["q"] for l in p5["ln"]]==[5,4],err());opn("po");click("#oEd");ok("PO opens for a change, still on its requisition",r5["no"] in pg.inner_text("#oSx") and pg.input_value("#oP")=="Good Vendor" and pg.locator(".olQ").nth(1).input_value()=="4")
    E("async i=>{await odPut(Object.assign({},odGet(i),{nar:'changed by another person'}),'edit')}",p5["id"]);click("#oGo");ok("a change made meanwhile by someone else is not overwritten","Someone else" in err() and E("i=>odGet(i).nar",p5["id"])=="changed by another person",err());E("closeSheet()")
    rem=lambda:[l["pend"] for l in E("i=>odRqLines(odGet(i))",r5["id"])];x0=rem();ans[0]="wrong";opn("po");click("#oCx");x1=rem();ok("cancelled PO gives the quantity back to the requisition",x0==[0,0] and x1==[5,4],str([x0,x1]));E("closeSheet()")
    q5=E("""async r=>{const id=await odPut({k:'po',no:'PA/T5',d:todayStr(),party:'v1',cur:'INR',fx:1,st:'ok',ln:[{it:'odd',q:5,p:10,rq:r,rl:0},{it:r&&odGet(r).ln[1].it,q:4,p:7,rq:r,rl:1}]},'new');return odPut({k:'mrn',no:'M/T5',d:todayStr(),party:'v1',po:id,ln:[{it:'odd',pl:0,q:5,cq:5,ok:5,rej:0,keep:0},{it:odGet(r).ln[1].it,pl:1,q:4,cq:4,ok:4,rej:0,keep:0}],st:'ok'},'new')}""",r5["id"])
    E("i=>odBill(odGet(i),'purch')",q5);w();L=pg.locator(".biL");ok("bill: pens wait for an expense ledger, chemical goes to Purchase",L.nth(0).input_value()=="Purchase" and L.nth(1).input_value()=="" and "expense ledger" in pg.inner_text("#sheet"));pg.fill("#bvInv","T-5");click("#bvGo");ok("cannot be saved without it",not (E("i=>odGet(i).inv",q5) or {}));L.nth(1).fill("Printing & Stationery");L.nth(1).dispatch_event("change");w();click("#bvGo");w(400)
    ok("saved: pens in expenses, not in stock",E("bkV().some(v=>(v.ln||[]).some(l=>l.l==='stat'&&l.a===28))") and E("i=>odMatch(odGet(i)).st",q5)=="ok" and not E("Object.keys(odFree()).some(k=>k[0]==='~')"),pg.inner_text("#bvE") if pg.locator("#bvE").count() else "")
    opnI=lambda i:(E("i=>{closeSheet();odOpen(i)}",i),w());opnI(q5);ok("billed MRN cannot be cancelled",pg.locator("#oCx").count()==0);E("async i=>{const id=Object.keys(odGet(i).inv)[0],v=bkV().find(v=>v.id===id);await bkMerge('bk_vm',v.doc,{v:{[id]:{del:true,at:new Date().toISOString()}}},true)}",q5);opnI(q5);ok("after its bill is deleted it can",pg.locator("#oCx").count()==1);E("closeSheet()")
    r=E("""async()=>{const f=()=>odFree().a.free,a=f();const id=await odPut({k:'sr',no:'S/T',d:todayStr(),party:'c1',ln:[{it:'a',q:5,ok:3,rej:2,keep:0}],st:'ok'},'new');const b=f();await bkMerge('bk_vm','x_'+bk.fy+'_z',{pid:'x',fy:bk.fy,v:{cnz:{d:todayStr(),t:'cn',no:'z',at:'1',gst:{party:'c1',items:[{it:'a',l:'sales',q:5,v:500,r:0}]},ln:[{l:'c1',a:-500},{l:'sales',a:500}]}}},false);await odPut(Object.assign({},odGet(id),{inv:{cnz:{t:'cn',fy:bk.fy,q:{a:5}}}}),'x');return[b-a,f()-a]}""");ok("rejected returned goods never become free stock",r==[3,3],str(r))
    r=E("""async()=>{let got=null;const _s=bkSaveBlob;bkSaveBlob=async(b,n)=>{got=JSON.parse(await new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).text())};try{await bkDataFile()}finally{bkSaveBlob=_s}return got&&[Object.keys(got.books).length,Object.keys(got.ord||{}).length>1]}""");ok("data file (backup) carries the orders",r==[1,True],str(r))
    r=E("""()=>{const keep=od.D,d={},T=todayStr();let n=0;const add=r=>{d["z"+(n++)]=Object.assign({at:"2026",by:"x",d:T,st:"ok"},r);return"z"+(n-1)};for(let i=0;i<700;i++){const q=add({k:"rq",no:"RQ/"+i,rby:"p",ln:[{it:"a",q:10}]}),p=add({k:"po",no:"PO/"+i,party:"v1",cur:"INR",fx:1,due:T,ln:[{it:"a",q:10,p:5,rq:q,rl:0}]});add({k:"mrn",no:"M/"+i,party:"v1",po:p,ln:[{it:"a",pl:0,q:9,cq:9,ok:9,rej:0,keep:0}]});const s=add({k:"so",no:"S/"+i,party:"c1",ln:[{it:"a",q:5,p:9}]});add({k:"dn",no:"D/"+i,party:"c1",so:s,ln:[{it:"a",q:4,sl:0,p:9}]})}od.D=Object.assign({},keep,{big:{pid:"x",d}});let m=0;for(const k of["home","po","mrn","rq","free"]){od.sub=k;const t=performance.now();renderBk();m=Math.max(m,performance.now()-t)}od.D=keep;od.sub="home";renderBk();return Math.round(m)}""");ok("3,500 records: every page within 2 seconds",r<2000,str(r)+" ms")
    r=E("async()=>{const _w=appDb,_m=mode,o=myRole;myRole=()=>'viewer';try{od.sub='po';renderBk();const a=!$('#odNew');odOpen(odAll('mrn')[0].id);const b=[...document.querySelectorAll('#sheet .actions button')].map(x=>x.id).sort().join();closeSheet();return[a,b]}finally{myRole=o}}");ok("view-only person: no making, changing or approving",r[0] and not set(r[1].split(","))&{"oEd","oCx","oBl","oQc","oAp","oMr"},str(r))
    # --- rights and limits (as other users)
    r=E("""async()=>{const _r=myRole,_m=mode,o={};await odWrite('x_set',{set:{lim:{u1:{amt:1000},u2:{amt:50000,away:{u:'u1',f:todayStr(),t:todayStr()}},u3:{amt:0}},rt:{u1:{buy:true},u3:{tech:true}}}});const id=me.id;myRole=()=>'junior';const as=(u,f)=>{me.id=u;return f()};
      const P={ln:[{q:100,p:90}]};o.small=as('u1',()=>odLimit('u1',bkAddD(todayStr(),1)));o.stand=as('u1',()=>odMayApprove(P));o.own=as('u2',()=>odLimit('u2'));o.none=as('u9',()=>odLimit('u9'));o.fx=as('u2',()=>odMayApprove({ln:[{q:100,p:90}],cur:'USD',fx:80}));o.buy=as('u1',()=>odCan('buy'));o.tech=as('u1',()=>odCan('tech'));o.t3=as('u3',()=>odCan('tech')&&!odCan('buy'));o.na=as('u2',()=>odMayApprove({ln:[{q:1,p:1}],na:true}));o.set=as('u1',()=>odCan('set'));me.id=id;myRole=_r;return o}""")
    ok("limits, stand-in and rights",r=={"small":1000,"stand":True,"own":50000,"none":-1,"fx":False,"buy":True,"tech":False,"t3":True,"na":False,"set":False},json.dumps(r))
    # --- cost engine, worked by hand
    C=lambda op,mv,o:E("([a,b,c])=>odCost(a,b,c)",[op,mv,o]);o0={"q":0,"v":0};B=[{"d":"2026-04-01","q":10,"v":1000,"b":"A"},{"d":"2026-05-01","q":10,"v":1200,"b":"B"}];S=lambda q,d="2026-06-01",**k:dict({"d":d,"q":-q},**k)
    ok("FIFO 5 sold → 1,700 left",C(o0,B+[S(5)],{"m":"fifo"})["v"]==1700);ok("LIFO → 1,600",C(o0,B+[S(5)],{"m":"lifo"})["v"]==1600);ok("average → 1,650",C(o0,B+[S(5)],{"m":"avg"})["v"]==1650)
    r=C(o0,B+[S(5,b="B")],{"m":"fifo","batch":True});ok("chosen batch B keeps its own cost",r["cogs"]==600 and r["v"]==1600,json.dumps(r));ok("no batch chosen: oldest batch",C(o0,B+[S(5)],{"m":"fifo","batch":True})["cogs"]==500)
    ok("earliest expiry first",C(o0,B+[S(5)],{"m":"fifo","batch":True,"exf":True,"ex":{"A":"2027-05-01","B":"2027-01-01"}})["cogs"]==600)
    r=C(o0,B[:1]+[dict(B[1],b="A")]+[S(5,b="A")],{"m":"fifo","batch":True});ok("two rates in one batch: average inside",r["cogs"]==550,json.dumps(r))
    r=C(o0,B+[S(12,party="c"),{"d":"2026-06-05","q":3,"ret":True,"party":"c"}],{"m":"fifo"});ok("sales return comes back at the cost it left with",r["cogs"]==1240-2*120-100 and r["v"]==2200-r["cogs"],json.dumps(r))
    r=C(o0,B+[{"d":"2026-06-05","q":-2,"ret":True,"src":{"2026-05-01":1}}],{"m":"fifo"});ok("purchase return leaves its own layer",r["v"]==1960 and r["cogs"]==0,json.dumps(r))
    X=B+[S(5,"2026-04-20"),{"d":"2026-06-10","q":10,"v":1500},S(8,"2026-07-01")];X.sort(key=lambda z:z["d"]);a=C(o0,X[:3],{"m":"avg"});r=C(o0,X,{"m":"lifo","from":"2026-06-01","end":"2027-03-31"})
    ok("method from a date: earlier value unmoved, then LIFO",r["v"]==round(a["v"]+300,2) and r["q"]==17,json.dumps([a,r]))
    r=C(o0,[S(5),{"d":"2026-06-02","q":10,"v":1000}],{"m":"fifo"});ok("negative stock: later purchase pays for it",r["q"]==5 and r["v"]==500 and r["cogs"]==500 and r["neg"]==0,json.dumps(r))
    # --- landed cost + NRV in the report
    r=E("""async()=>{const y=bk.fy,d=y+"-05-01";bk.book.I;await bkMerge("bk_books","x",{I:{b:{n:"Chem B",u:"KGS",r:18,op:{}}}},true);await bkMerge("bk_vm","x_"+y+"_05",{pid:"x",fy:y,ym:y+"-05",v:{p1:{d,t:"purch",no:"P1",at:"1",gst:{party:"v1",inv:"P1",items:[{it:"b",l:"purch",q:10,p:100,v:1000,r:0}]},ln:[{l:"purch",a:1000},{l:"v1",a:-1000}]},s1:{d:y+"-06-01",t:"sales",no:"S1",at:"2",gst:{party:"c1",inv:"S1",items:[{it:"b",l:"sales",q:4,p:200,v:800,r:0}]},ln:[{l:"c1",a:800},{l:"sales",a:-800}]}}},false);
      await odPut({k:"lc",no:"LC1",d:y+"-07-01",v:"p1",amt:200,how:"v",nar:"freight",st:"ok"},"new");const before=bkReport().SK.cv;const X=odValue(),b=X.list.find(i=>i.id==="b");await odWrite("x_set",{set:{nrv:{[y]:{b:90}}}});const n=odValue().list.find(i=>i.id==="b");return{v:b.ch.v,c:b.ch.cogs,n:n.fin,same:before===bkReport().SK.cv}}""")
    ok("late freight: 720 in stock, 480 to cost of sales; NRV 540; books not touched",r=={"v":720,"c":480,"n":540,"same":True},json.dumps(r))
    sub("val");shot("value");ok("value report shows",pg.locator(".odNrv").count()==2);sub("free");shot("free");sub("home");shot("overview")
    # --- languages, phone, all-states view
    for lg in("hi","en","zh"):
        E("l=>{lang=l;paintStatic()}",lg)
        for k in E("OD_SUB.map(x=>x[0])"):sub(k)
    E("()=>{lang='hi';paintStatic()}");pg.set_viewport_size({"width":390,"height":800});sub("home");shot("phone");ok("phone: page is not wider than the screen",E("document.documentElement.scrollWidth<=innerWidth+1"),str(E("document.documentElement.scrollWidth")));opn("so");shot("phone_order")
    ok("not in the all-states view",E("(()=>{bk.cons=true;try{return !/data-t=\"ord\"/.test(bkMenu([[\"home\",\"x\"],[\"stk\",\"y\"]]))}finally{bk.cons=false}})()"))
    ok("no page errors",not er,"; ".join(er[:3]));b.close()
print(f"{n[0]} passed, {n[1]} failed");sys.exit(1 if n[1] else 0)
