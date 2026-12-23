"""Law updates on the built site: only what concerns the firm's clients is shown first; a question is answered once and remembered. Made-up data only.
Run: FB=<firebase folder> python3 _dev/tests/law_match_test.py [folder for pictures]"""
import os,sys
here=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(here,"books_open_test.py"),encoding="utf8").read().split("\nwith sync_playwright",1)[0]
exec(compile(src,os.path.join(here,"books_open_test.py"),"exec"));pic=sys.argv[1] if len(sys.argv)>1 else None
S=store("P0","P0~"+M);S['firms/U1/parties/P0'].update({'tan':True,'pf':True,'iec':'X','prof':{'acts':['trade','import'],'to':'o10','emp':12,'locs':[{'st':'06','emp':10},{'st':'27','emp':2}]}})
S['firms/U1/bk_books/P0~'+M]['I']={'a':{'n':'Test Gas','hsn':'29034200'}}
S['firms/U1/parties/P1']={'name':'SMALL SERVICES','entity':'prop','gsts':[],'docs':[],'prof':{'acts':['service'],'to':'u1','emp':2}}
L=json.load(open(os.path.join(here,"..","..","law_updates.json"),encoding="utf8"))
with sync_playwright() as p:
    b=p.chromium.launch()
    for nm,w,h in(("computer",1366,900),("phone",390,844)):
        REST["S"]=S;REST["mode"]="";c=b.new_context(viewport={"width":w,"height":h});c.route("**/*",route);c.route("https://firestore.googleapis.com/**",rest);calm(c)
        c.add_init_script("if(!sessionStorage.getItem('__fakestore'))sessionStorage.setItem('__fakestore',%s)"%json.dumps(json.dumps(S)))
        pg=c.new_page();er=[];pg.on("pageerror",lambda e:er.append(str(e)));login(pg);pg.wait_for_timeout(2500)
        pg.evaluate("document.querySelectorAll('#wnCard').forEach(e=>e.remove());show('lu')");pg.wait_for_timeout(1500)
        n=lambda f:int(pg.inner_text("#luFits button[data-f='%s'] b"%f));rows=lambda:pg.locator("#lu .luRow").count()
        ok(nm+": every update of the file reached the firm",n("")==len(L));ok(nm+": relevant + not relevant = all",n("rel")+n("no")==n(""));ok(nm+": opens on the relevant ones",rows()==n("rel") and 0<n("rel")<n(""))
        T=pg.inner_text("#lu");ok(nm+": raw sugar not among them","sugar" not in T.lower());ok(nm+": page not wider than the screen",pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1"))
        if pic:pg.screenshot(path=pic+"/law_"+nm+".png")
        k=n("chk");pg.evaluate("luOpen('customs-add-36-37-2026-hfc-china')");pg.wait_for_timeout(400);x=pg.inner_text("#luFitBox");ok(nm+": goods from the Maharashtra book are recognised","Test Gas" in x and "29034200" in x)
        if pic:pg.locator("#luFitBox").scroll_into_view_if_needed();pg.screenshot(path=pic+"/ask_"+nm+".png")
        pg.click("#luFitBox .luAnsB[data-v=no]");pg.wait_for_timeout(500);ok(nm+": the answer is saved on the client",pg.evaluate("(parties.find(p=>p.id==='P0').lawAns||{})['c:imp:china']")=="no" and "no" in json.dumps(json.loads(pg.evaluate("sessionStorage.getItem('__fakestore')"))['firms/U1/parties/P0'].get('lawAns')))
        pg.evaluate("closeSheet();renderLu()");pg.wait_for_timeout(200);ok(nm+": and it is not asked again",n("chk")==k-1)
        pg.evaluate("openBizForm('P0')");pg.wait_for_timeout(300);pg.fill("#bzHsn","8544 42, 1701");pg.click("#bzSave");pg.wait_for_timeout(500);ok(nm+": HSN in the profile is used, earlier answers stay",pg.evaluate("(()=>{const p=parties.find(x=>x.id==='P0');return p.prof.hsn&&p.lawAns['c:imp:china']==='no'&&lawFit(luItems.find(u=>u.id==='dgft-pn-44-raw-sugar-rc-jul-2027'),p).st!=='no'})()"))
        ok(nm+": no page errors",not er);print(er[:3]) if er else None;c.close()
print(len(bad),"failed");sys.exit(1 if bad else 0)
