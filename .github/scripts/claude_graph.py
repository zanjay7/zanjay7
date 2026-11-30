"""Builds assets/cc-graph.svg: a Claude Code style contribution graph.
Run by GitHub Actions with GITHUB_TOKEN. Set FAKE=1 to preview with random data."""
import json, os, random, urllib.request, html, datetime as dt

USER = os.environ.get("GH_USER", "zanjay7")
OUT = os.environ.get("OUT", "assets/cc-graph.svg")
LEVEL = {"NONE":0,"FIRST_QUARTILE":1,"SECOND_QUARTILE":2,"THIRD_QUARTILE":3,"FOURTH_QUARTILE":4}
COLORS = ["#26231f","#5a3427","#8c4b33","#c0613f","#e8956f"]
BG,LINE,TXT,DIM,OR,BLU,GRN = "#161513","#2c2926","#ece9e4","#8c8780","#d97757","#7dc4ff","#7ee0a4"
MONO = "'SF Mono','Cascadia Code','Fira Code',Consolas,'DejaVu Sans Mono','Courier New',monospace"

def fetch():
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query":q,"variables":{"u":USER}}).encode(),
        headers={"Authorization":"bearer "+os.environ["GITHUB_TOKEN"],"Content-Type":"application/json"})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], cal["weeks"]

def fake():
    random.seed(5); weeks=[]; d=dt.date.today()-dt.timedelta(days=364+dt.date.today().weekday()+1)
    tot=0
    for w in range(53):
        days=[]
        for i in range(7):
            n=random.choice([0,0,0,1,2,3,5,8]); tot+=n; lv=0 if n==0 else 1 if n<2 else 2 if n<4 else 3 if n<6 else 4
            days.append({"date":(d+dt.timedelta(days=w*7+i)).isoformat(),"contributionCount":n,"contributionLevel":list(LEVEL)[lv]})
        weeks.append({"contributionDays":days})
    return tot, weeks

def placeholder():
    d=dt.date.today()-dt.timedelta(days=364+dt.date.today().weekday()+1)
    weeks=[{"contributionDays":[{"date":(d+dt.timedelta(days=w*7+i)).isoformat(),"contributionCount":0,"contributionLevel":"NONE"} for i in range(7)]} for w in range(53)]
    return None, weeks

def e(s): return html.escape(str(s), quote=False)
T=24.0
def anim(t0):
    a=t0/T; b=(t0+0.3)/T
    return f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" keyTimes="0;{a:.4f};{b:.4f};0.95;1" values="0;0;1;1;0"/>'

def streaks(weeks):
    days=[d for w in weeks for d in w["contributionDays"]]
    today=dt.date.today().isoformat()
    days=[d for d in days if d["date"]<=today]
    best=cur=0
    for d in days:
        cur=cur+1 if d["contributionCount"]>0 else 0
        best=max(best,cur)
    cur=0
    for d in reversed(days):
        if d["contributionCount"]>0: cur+=1
        elif d["date"]==today: continue
        else: break
    busiest=max((d["contributionCount"] for d in days), default=0)
    return cur,best,busiest

def build(total, weeks, note=None):
    cur,best,busiest=streaks(weeks)
    W=1000; gx,gy,pitch,cell=90,196,15,12; H=gy+7*pitch+78
    plen=len("gh contrib --last-year")
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub contribution graph for {USER}"><title>GitHub contribution graph for {USER}</title>']
    s.append(f'<defs><clipPath id="cp"><rect x="62" y="54" width="0" height="30"><animate attributeName="width" dur="{T}s" repeatCount="indefinite" keyTimes="0;{0.3/T:.4f};{1.6/T:.4f};0.95;1" values="0;0;{plen*11+10};{plen*11+10};0"/></rect></clipPath></defs>')
    s.append(f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{LINE}"/>')
    s.append(f'<rect width="{W}" height="34" rx="14" fill="#1f1d1b"/><rect y="20" width="{W}" height="14" fill="#1f1d1b"/>')
    for i,c in enumerate(["#ff5f57","#febc2e","#28c840"]): s.append(f'<circle cx="{22+i*18}" cy="17" r="5" fill="{c}"/>')
    s.append(f'<g font-family="{MONO}"><text x="500" y="22" text-anchor="middle" font-size="12" fill="{DIM}">zanjay7 — contributions</text>')
    s.append(f'<text x="40" y="78" font-size="17" fill="{OR}">&gt;</text><text x="62" y="78" font-size="17" fill="{TXT}" clip-path="url(#cp)">gh contrib --last-year</text>')
    s.append(f'<text x="40" y="118" font-size="15"><tspan fill="{GRN}">●</tspan> <tspan font-weight="700" fill="{TXT}">Bash</tspan><tspan fill="{DIM}">(gh api graphql)</tspan>{anim(2.0)}</text>')
    s.append(f'<text x="42" y="142" font-size="15" fill="{DIM}">⎿{anim(2.5)}</text>')
    if total is None:
        s.append(f'<text x="62" y="142" font-size="15" fill="{DIM}">waiting for the first workflow run…{anim(2.5)}</text>')
    else:
        s.append(f'<text x="62" y="142" font-size="15" fill="{TXT}" xml:space="preserve"><tspan fill="{BLU}" font-weight="700">{total:,}</tspan> contributions in the last year{anim(2.5)}</text>')
        s.append(f'<text x="62" y="166" font-size="15" fill="{DIM}" xml:space="preserve">current streak <tspan fill="{OR}">{cur}d</tspan>  ·  longest streak <tspan fill="{OR}">{best}d</tspan>  ·  busiest day <tspan fill="{OR}">{busiest}</tspan>{anim(2.9)}</text>')
    # day labels
    for r,name in ((1,"Mon"),(3,"Wed"),(5,"Fri")):
        s.append(f'<text x="42" y="{gy+r*pitch+10}" font-size="11" fill="{DIM}">{name}{anim(3.2)}</text>')
    last_month=None
    for c,wk in enumerate(weeks):
        days=wk["contributionDays"]
        t0=3.3+c*0.045
        m=dt.date.fromisoformat(days[0]["date"]).strftime("%b")
        nxt=dt.date.fromisoformat(weeks[c+1]["contributionDays"][0]["date"]).strftime("%b") if c+1<len(weeks) else m
        if m!=last_month and c<len(weeks)-2 and not (c==0 and nxt!=m):
            s.append(f'<text x="{gx+c*pitch}" y="{gy-10}" font-size="11" fill="{DIM}">{m}{anim(t0)}</text>')
        last_month=m
        s.append(f'<g>{anim(t0)}')
        for r,day in enumerate(days):
            lv=LEVEL.get(day["contributionLevel"],0)
            s.append(f'<rect x="{gx+c*pitch}" y="{gy+r*pitch}" width="{cell}" height="{cell}" rx="2" fill="{COLORS[lv]}"><title>{day["contributionCount"]} on {day["date"]}</title></rect>')
        s.append('</g>')
    # today pulse
    last=weeks[-1]["contributionDays"]; li=len(last)-1
    s.append(f'<rect x="{gx+(len(weeks)-1)*pitch-1}" y="{gy+li*pitch-1}" width="{cell+2}" height="{cell+2}" rx="3" fill="none" stroke="{OR}"><animate attributeName="opacity" values="0.2;1;0.2" dur="1.8s" repeatCount="indefinite"/></rect>')
    # legend
    ly=gy+7*pitch+34
    s.append(f'<text x="{gx}" y="{ly+10}" font-size="12" fill="{DIM}">less</text>')
    for i,col in enumerate(COLORS): s.append(f'<rect x="{gx+36+i*18}" y="{ly}" width="12" height="12" rx="2" fill="{col}"/>')
    s.append(f'<text x="{gx+36+5*18+4}" y="{ly+10}" font-size="12" fill="{DIM}">more</text>')
    s.append(f'<text x="{W-40}" y="{ly+10}" text-anchor="end" font-size="12" fill="{DIM}">updated {dt.date.today().isoformat()}</text>')
    s.append('</g></svg>')
    return "".join(s)

if __name__=="__main__":
    if os.environ.get("FAKE"): data=fake()
    elif os.environ.get("PLACEHOLDER"): data=placeholder()
    else: data=fetch()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    open(OUT,"w").write(build(*data)); print("wrote",OUT)
