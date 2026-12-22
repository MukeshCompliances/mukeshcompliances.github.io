"""Books of all states: what is shown when a read fails, is slow, or the books sit under another client id. Made-up data only.
Run: FB=<firebase folder> python3 _dev/tests/books_open_test.py [folder for pictures]   (SITE=<old copy> shows the old behaviour failing)"""
import os,sys
here=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(here,"session_test.py"),encoding="utf8").read().rsplit("\nwith sync_playwright",1)[0]
exec(compile(src,os.path.join(here,"session_test.py"),"exec"));pic=sys.argv[1] if len(sys.argv)>1 else None
# reads of the books can be made to fail (window.__bad = pattern of paths, window.__code = error code)
HOOK="""(()=>{const bad=p=>{try{const b=localStorage.getItem('__bad');return b&&new RegExp(b).test(p)}catch(e){return false}},E=()=>({code:localStorage.getItem('__code')||'unavailable'});
 const fs=firebase.firestore();const wrap=(o,p)=>{const g=o.get,s=o.onSnapshot;o.get=async(...a)=>{if(localStorage.getItem('__hang')&&/bk_/.test(p))return new Promise(()=>{});if(bad(p))throw E();return g.apply(o,a)};o.onSnapshot=(...z)=>{const F=z.filter(x=>typeof x==='function');if(localStorage.getItem('__hang')&&/bk_/.test(p))return()=>{};if(bad(p)){setTimeout(()=>F[1]&&F[1](E()),0);return()=>{}}return s.apply(o,z)};return o};
 const C=fs.collection;const col=(c,p)=>{const w=c.where;c.where=(f,op,v)=>{const q=op==='in'?w(f,'==',v[0]):w(f,op,v);return col(q,p+'?'+f+'='+v)};const d=c.doc;c.doc=id=>wrap(d(id),p+'/'+id);return wrap(c,p)};fs.collection=p=>col(C(p),p)})();"""
FSJS=FSJS+HOOK
H="06AAACX1234A1Z1";M="27AAACX1234A1ZX"
def book(g,amt):return {"pid":"x","name":"SAMPLE TRADERS","gstin":g,"st":g[:2],"fy0":2026,"L":{"cash":{"n":"Cash","g":"cash","op":{"2026":amt}},"cap":{"n":"Capital","g":"cap","op":{"2026":-amt}}}}
def store(a,b):
    S={'config/app':{'owner':'U1'},'users/U1':{'firm':'U1'},'firms/U1':{'name':'Test Firm','owner':'U1','status':'active'},'firms/U1/members/U1':{'role':'admin'},'firms/U1/settings/onboard':{'hidden':True},
       'firms/U1/parties/P0':{'name':'SAMPLE TRADERS','entity':'pvt','gsts':[{'gstin':H},{'gstin':M}],'docs':[]}}
    if a:S['firms/U1/bk_books/'+a]=book(H,1000)
    if b:S['firms/U1/bk_books/'+b]=book(M,500)
    return S
# the direct road: a small stand-in for Firestore's REST answers, reading the same made-up store
REST={"mode":"","S":{}}
def enc(v):
    if v is None:return {"nullValue":None}
    if isinstance(v,bool):return {"booleanValue":v}
    if isinstance(v,int):return {"integerValue":str(v)}
    if isinstance(v,float):return {"doubleValue":v}
    if isinstance(v,dict):return {"mapValue":{"fields":{k:enc(x) for k,x in v.items()}}}
    if isinstance(v,list):return {"arrayValue":{"values":[enc(x) for x in v]}}
    return {"stringValue":v}
def dec(v):return int(v["integerValue"]) if "integerValue" in v else v["stringValue"] if "stringValue" in v else [dec(x) for x in v["arrayValue"]["values"]]
def rest(r):
    from urllib.parse import unquote
    h={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Headers":"*"};q=r.request
    if q.method=="OPTIONS":return r.fulfill(status=200,headers=h)
    if REST["mode"]=="block":return r.abort()
    if REST["mode"]:return r.fulfill(status=int(REST["mode"]),headers=h,body="{}")
    assert q.headers.get("authorization","").startswith("Bearer ");P=unquote(q.url.split("/documents/")[1])
    if P.endswith(":runQuery"):
        sq=json.loads(q.post_data)["structuredQuery"];c=P[:-9]+"/"+sq["from"][0]["collectionId"]+"/";w=sq.get("where");W=[] if not w else [f["fieldFilter"] for f in w["compositeFilter"]["filters"]] if "compositeFilter" in w else [w["fieldFilter"]]
        fit=lambda d:all((d.get(f["field"]["fieldPath"]) in dec(f["value"])) if f["op"]=="IN" else d.get(f["field"]["fieldPath"])==dec(f["value"]) for f in W)
        return r.fulfill(status=200,headers=h,body=json.dumps([{"document":{"name":"x/"+k,"fields":enc(d)["mapValue"]["fields"]}} for k,d in REST["S"].items() if k.startswith(c) and "/" not in k[len(c):] and fit(d)] or [{"readTime":"x"}]))
    d=REST["S"].get(P);return r.fulfill(status=200 if d else 404,headers=h,body=json.dumps({"name":P,"fields":enc(d)["mapValue"]["fields"]} if d else {}))
with sync_playwright() as p:
    b=p.chromium.launch()
    def run(st,bad="",code="unavailable",hang="",mode="same",pid="P0~ALL",look="new"):
        REST["S"]=st;REST["mode"]={"unavailable":"503","resource-exhausted":"429","permission-denied":"403"}[code] if mode=="same" and bad else "" if mode=="same" else mode
        c=b.new_context(viewport={"width":1366,"height":700});c.route("**/*",route);c.route("https://firestore.googleapis.com/**",rest);calm(c);c.add_init_script("if(!sessionStorage.getItem('__fakestore')){sessionStorage.setItem('__fakestore',%s);localStorage.setItem('__bad',%s);localStorage.setItem('__code',%s);if(%s)localStorage.setItem('__hang','1')}"%(json.dumps(json.dumps(st)),json.dumps(bad),json.dumps(code),json.dumps(hang)))
        pg=c.new_page();pg.er=[];pg.on("pageerror",lambda e:pg.er.append(str(e)));login(pg,"?look="+look);pg.wait_for_timeout(1200);pg.evaluate("document.querySelectorAll('#wnCard').forEach(e=>e.remove());setPart('bk');bkOpen('"+pid+"',2026)");pg.wait_for_timeout(7500 if hang else 3800);return pg
    T=lambda pg:pg.inner_text("#bk");cash=lambda pg:pg.evaluate("bk.book&&Object.values(bk.book.L).filter(l=>l.n==='Cash').reduce((s,l)=>s+l.op[2026],0)");shot=lambda pg,n:pic and pg.screenshot(path=pic+"/"+n+".png")
    pg=run(store("P0","P0~"+M));ok("both states open and add up",cash(pg)==1500 and "not been started" not in T(pg) and not pg.query_selector("#bkPart"))
    # a later refresh fails: the good figures stay
    REST["mode"]="503";pg.evaluate("localStorage.setItem('__bad','bk_books|bk_vm');bkOpen('P0~ALL',2026)");pg.wait_for_timeout(3800);ok("a failed refresh keeps the good figures and says so",cash(pg)==1500 and "earlier ones" in T(pg));ok("no page errors",not pg.er)
    pg=run(store("P0","P0~"+M),"bk_books|bk_vm","resource-exhausted");x=T(pg);ok("failed read: never 'not started'","not been started" not in x and "could not be opened" in x);ok("daily limit explained","limit is used up" in x);shot(pg,"limit")
    REST["mode"]="";pg.evaluate("localStorage.setItem('__bad','')");pg.click("#bkAgain");pg.wait_for_timeout(1200);ok("Try again opens the books",cash(pg)==1500)
    pg=run(store("P0","P0~"+M),"bk_books/P0~"+M+"$");ok("one state unread: warned, not silently smaller",cash(pg)==1000 and "incomplete" in T(pg) and M in pg.inner_text("#bkPart"))
    pg=run(store("P0","P0~"+M),"bk_vm.*P0~"+M);ok("vouchers of one state unread: warned","incomplete" in T(pg) and "vouchers" in pg.inner_text("#bkPart"))
    pg=run(store("P0","P0~"+M),"bk_books/P0$","permission-denied");pg.evaluate("bkOpen('P0',2026)");pg.wait_for_timeout(400);ok("single state: refusal explained, no Start button","not allowed" in T(pg) and not pg.query_selector("#bkStart"))
    pg=run(store("OLD1","OLD2"));ok("books under an older client id are found by GSTIN",cash(pg)==1500);pg.evaluate("bkOpen('P0',2026)");pg.wait_for_timeout(600);ok("single state: existing books offered",pg.locator(".bkFo").count()==2);shot(pg,"found")
    pg.click(".bkFo >> nth=0");pg.wait_for_timeout(500);ok("... and one press opens them",cash(pg)==1000)
    pg=run(store("",""));x=T(pg);ok("really no books: said so, with the reason","not been started" in x and "no books in this ID" in x);ok("no page errors (2)",not pg.er)
    def full():
        S=store("P0","P0~"+M);S["firms/U1/bk_vm/P0_2026_05"]={"pid":"P0","fy":2026,"ym":"2026-05","v":{"v1":{"d":"2026-05-02","t":"jrnl","no":"1","ln":[{"l":"cash","a":25.5},{"l":"cap","a":-25.5}],"at":"x"}}};S["firms/U1/bk_vm/OTHER_2026_05"]={"pid":"OTHER","fy":2026,"v":{"z":{"d":"2026-05-02","t":"jrnl","ln":[]}}};return S
    pg=run(full(),hang="1",pid="P0");ok("live connection hangs: one state's book and vouchers still open",cash(pg)==1000 and pg.evaluate("bkV().length===1&&bkV()[0].ln[0].a===25.5"));ok("... and it says so","fetched directly" in T(pg));shot(pg,"direct")
    pg=run(full(),hang="1");ok("live connection hangs: all states still open",cash(pg)==1500 and "fetched directly" in T(pg) and not pg.query_selector("#bkPart"))
    pg=run(full(),hang="1",pid="P0",look="old");ok("same in the old look",cash(pg)==1000);ok("no page errors (3)",not pg.er)
    pg=run(full(),hang="1",mode="block",pid="P0");ok("both roads blocked: says browser / network","not letting the site reach" in T(pg) and "[blocked]" in T(pg));shot(pg,"blocked")
    pg=run(full(),hang="1",mode="429",pid="P0");ok("limit used up behind a hanging connection: said so","limit is used up" in T(pg))
    pg=run(store("",""),hang="1",pid="P0");ok("really no book, connection hangs: clear answer","not been started" in T(pg) and "no books in this ID" in T(pg))
    pg=run(full(),pid="P0");ok("normal connection: no note",cash(pg)==1000 and "fetched directly" not in T(pg));pg.wait_for_timeout(1500);ok("... also after the 4 seconds","fetched directly" not in T(pg) and not pg.er)
print(("%d FAILED"%len(bad)) if bad else "0 failed");os._exit(1 if bad else 0)
