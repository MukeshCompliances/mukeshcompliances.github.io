"""Log-in life of a tab, with the REAL Firebase sign-in library (its server is mocked) and a fake database.
Needs: npm i firebase@10.12.2 in a folder outside the repo -> FB=<that folder>/node_modules/firebase ; run: xvfb-run -a python3 _dev/tests/session_test.py
SITE=<folder> tests another copy of the site (for example the old one, to see the tests fail there)."""
import os,sys,json,time,base64,tempfile,threading,http.server,functools
from playwright.sync_api import sync_playwright
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",".."));SITE=os.environ.get("SITE",R);FB=os.environ["FB"]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):   # the page and the libraries come from here, so a tab the browser re-opens by itself (before the test is attached) works too
        q=self.path.split("?")[0]
        if q.startswith("/__fb/"):b=(FSJS if "firestore" in q else open(FB+"/"+q[6:]).read()).encode();t="application/javascript"
        elif q in("/","/index.html"):b=open(os.path.join(SITE,"index.html"),"rb").read().replace(b"https://www.gstatic.com/firebasejs/10.12.2/",b"/__fb/");t="text/html; charset=utf-8"
        else:return super().do_GET()
        self.send_response(200);self.send_header("Content-Type",t);self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
    def send_error(self,code,*a,**k):   # like GitHub Pages: unknown path -> 404.html
        b=open(os.path.join(SITE,"404.html"),"rb").read();self.send_response(404);self.send_header("Content-Type","text/html");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=SITE));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL="http://localhost:%d/"%srv.server_port
b64=lambda o:base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip("=")
def jwt():n=int(time.time());return b64({"alg":"none"})+"."+b64({"user_id":"U1","sub":"U1","email":"owner2@example.com","email_verified":True,"iat":n,"exp":n+3600,"auth_time":n})+".x"
fake=open(R+"/_dev/tests/site/fakefb.js").read().replace("if(window.firebase)return;","")
FSJS="(()=>{const real=window.firebase;\n"+fake+"\nconst ff=window.firebase.firestore;window.firebase=real;real.firestore=ff})();"
SEED="if(!sessionStorage.getItem('__fakestore'))sessionStorage.setItem('__fakestore',JSON.stringify({'config/app':{owner:'U1'},'users/U1':{firm:'U1'},'firms/U1':{name:'Test Firm',owner:'U1',status:'active'},'firms/U1/members/U1':{role:'admin'},'firms/U1/settings/onboard':{hidden:true},'brands/abc':{fid:'U1',name:'Test Firm'}}))"
def route(r):
    u=r.request.url;h={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Headers":"*"}
    if u.startswith(URL):return r.continue_()
    if r.request.method=="OPTIONS":return r.fulfill(status=200,headers=h)
    js=lambda o:r.fulfill(status=200,headers=h,content_type="application/json",body=json.dumps(o))
    if "signInWithPassword" in u:return js({"localId":"U1","email":"owner2@example.com","idToken":jwt(),"refreshToken":"r","expiresIn":"3600"})
    if "accounts:lookup" in u:return js({"users":[{"localId":"U1","email":"owner2@example.com","emailVerified":True,"providerUserInfo":[{"providerId":"password","rawId":"x","email":"owner2@example.com"}]}]})
    if "securetoken" in u:return js({"access_token":jwt(),"id_token":jwt(),"refresh_token":"r","expires_in":"3600","user_id":"U1"})
    r.abort()
bad=[]
def ok(name,c):print("✔" if c else "✖",name);c or bad.append(name)
def state(pg):
    for _ in range(80):
        try:
            s=pg.evaluate("(()=>{const g=document.getElementById('siteGate');if(!g)return '';if(getComputedStyle(g).display==='none')return 'in';return document.getElementById('sgForm').style.display==='block'?'login':''})()")
        except Exception:s=""
        if s:
            pg.wait_for_timeout(500)
            try:return "in" if pg.evaluate("getComputedStyle(document.getElementById('siteGate')).display")=="none" else "login"
            except Exception:pass
        pg.wait_for_timeout(150)
    return "?"
def login(pg,path=""):
    pg.goto(URL+path)
    if state(pg)!="login":return
    pg.fill("#sgId","owner2@example.com");pg.fill("#sgPw","secret1");pg.click("#sgIn")
    pg.wait_for_function("getComputedStyle(document.getElementById('siteGate')).display==='none'")
def calm(c):  # the "4 reloads in a minute" rule is not what is tested here
    c.add_init_script("try{localStorage.removeItem('__site_rl')}catch(e){}")
def openb(p,d,*a):
    c=p.chromium.launch_persistent_context(d,headless=False,args=list(a));c.route("**/*",route);c.add_init_script(SEED);calm(c);return c
with sync_playwright() as p:
    d=tempfile.mkdtemp();c=openb(p,d);pg=c.pages[0];er=[];note=lambda e:"Access is denied for this document" in str(e.error) or er.append(str(e.error));c.on("weberror",note)  # about:blank has no storage
    login(pg);ok("password login opens the app",state(pg)=="in")
    pg.reload();ok("refresh keeps the login",state(pg)=="in")
    pg.evaluate("setTimeout(()=>location.replace('/?v=123'))");pg.wait_for_timeout(1500);ok("the app's own update reload keeps the login",state(pg)=="in")
    n=c.new_page();n.goto(URL);ok("a new tab asks for the password",state(n)=="login")
    login(n);ok("second tab signed in",state(n)=="in" and state(pg)=="in")
    n.evaluate("window.__site.signOut()");n.wait_for_timeout(2000);ok("log out in one tab logs out the other tab",state(n)=="login" and state(pg)=="login")
    n.close();login(pg)
    with c.expect_page() as e:pg.evaluate("void window.open('/')")
    ok("a copied tab asks for the password",state(e.value)=="login");ok("... and the first tab stays in",state(pg)=="in");e.value.close()
    pg.goto("about:blank");pg.wait_for_timeout(4000);pg.goto(URL);ok("leaving the site and coming back asks for the password",state(pg)=="login")
    # portal address: refresh goes through 404.html
    login(pg,"abc");pg.reload();ok("refresh on a client portal keeps the login",state(pg)=="in" and pg.url.endswith("/abc"))
    # computer slept 3 hours: the first mouse move must not revive the login
    pg.evaluate("(()=>{const o=Date.now;Date.now=()=>o()+3*36e5;window.dispatchEvent(new Event('mousemove'))})()");pg.wait_for_timeout(2500);ok("after a 3 hour sleep the first mouse move logs out",state(pg)=="login")
    pg.evaluate("localStorage.removeItem('__site_last')")
    # active user is not thrown out
    login(pg);pg.evaluate("(()=>{const o=Date.now;Date.now=()=>o()+15*6e4;window.dispatchEvent(new Event('mousemove'));Date.now=()=>o()+30*6e4;window.dispatchEvent(new Event('mousemove'))})()");pg.wait_for_timeout(1500);ok("a working user stays in past 20 minutes",state(pg)=="in")
    pg.evaluate("localStorage.removeItem('__site_last')")
    # the browser is closed and opened again with its old tabs, for the main site and for a portal
    for path in("","abc"):
        login(pg,path);pg.wait_for_timeout(1500);c.close();time.sleep(1)
        c=openb(p,d,"--restore-last-session");c.on("weberror",note);time.sleep(3)
        t=[x for x in c.pages if x.url.startswith(URL)];pg=t[0] if t else None
        if not pg:ok("browser gave the old tab back /"+path,False);pg=c.pages[0];continue
        pg.wait_for_timeout(500)
        print("   (session data given back by the browser:",pg.evaluate("sessionStorage.length>1"),")");st=state(pg);ok("browser closed and re-opened: old tab asks for the password /"+path+" ["+st+"]",st=="login")
        ok("... and says why /"+path,"टैब बंद" in pg.inner_text("#sgErr"))
        login(pg,path);ok("... and signing in again works /"+path,state(pg)=="in")
    # the Tally agent profile must stay signed in
    c.close();d=tempfile.mkdtemp();c=openb(p,d);pg=c.pages[0];login(pg,"?sync=1");pg.wait_for_timeout(1500);c.close();c=openb(p,d);pg=c.pages[0];pg.goto(URL+"?sync=1");ok("Tally auto-sync window stays signed in after a restart",state(pg)=="in")
    c.close();ok("no page errors",not er);er and print(er[:3])
print(("%d FAILED"%len(bad)) if bad else "0 failed");os._exit(1 if bad else 0)
