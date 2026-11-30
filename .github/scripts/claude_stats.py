"""Builds assets/cc-stats.svg: stats, top languages and streak in a Claude Code style panel.
Run by GitHub Actions with GITHUB_TOKEN. FAKE=1 previews with sample data, PLACEHOLDER=1 writes a blank starter."""
import json, os, urllib.request, html, datetime as dt

USER = os.environ.get("GH_USER", "zanjay7")
OUT = os.environ.get("OUT", "assets/cc-stats.svg")
BG,LINE,TXT,DIM,OR,BLU,GRN,VIO = "#161513","#2c2926","#ece9e4","#8c8780","#d97757","#7dc4ff","#7ee0a4","#b69cff"
TRACK="#26231f"
MONO = "'SF Mono','Cascadia Code','Fira Code',Consolas,'DejaVu Sans Mono','Courier New',monospace"
T = 24.0

QUERY = """query($u:String!){user(login:$u){
 followers{totalCount}
 repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
   totalCount
   nodes{stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 contributionsCollection{
   totalCommitContributions totalPullRequestContributions totalIssueContributions
   contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query":QUERY,"variables":{"u":USER}}).encode(),
        headers={"Authorization":"bearer "+os.environ["GITHUB_TOKEN"],"Content-Type":"application/json"})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    cc = u["contributionsCollection"]; repos = u["repositories"]
    langs = {}
    for r in repos["nodes"]:
        for ed in r["languages"]["edges"]:
            langs[ed["node"]["name"]] = langs.get(ed["node"]["name"],0)+ed["size"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return {
        "stars": sum(r["stargazerCount"] for r in repos["nodes"]),
        "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"], "repos": repos["totalCount"],
        "followers": u["followers"]["totalCount"], "langs": langs,
        "days": days, "total": cc["contributionCalendar"]["totalContributions"]}

def fake():
    import random; random.seed(2)
    d0 = dt.date.today()-dt.timedelta(days=364)
    days = [{"date":(d0+dt.timedelta(days=i)).isoformat(),"contributionCount":random.choice([0,0,1,2,3,5,8])} for i in range(365)]
    return {"stars":14,"commits":342,"prs":9,"issues":3,"repos":17,"followers":21,
            "langs":{"Python":482,"JavaScript":221,"HTML":140,"CSS":96,"C":40,"Shell":21},"days":days,"total":926}

def e(s): return html.escape(str(s), quote=False)
def anim(t0):
    a=t0/T; b=(t0+0.3)/T
    return f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" keyTimes="0;{a:.4f};{b:.4f};0.95;1" values="0;0;1;1;0"/>'

def streaks(days):
    today = dt.date.today().isoformat()
    days = [d for d in days if d["date"] <= today]
    best = cur = 0
    for d in days:
        cur = cur+1 if d["contributionCount"]>0 else 0
        best = max(best,cur)
    cur = 0
    for d in reversed(days):
        if d["contributionCount"]>0: cur += 1
        elif d["date"]==today: continue
        else: break
    return cur, best, days[-30:]

def build(data):
    W=1000
    placeholder = data is None
    H = 250 if placeholder else 532
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub stats, top languages and streak for {USER}"><title>GitHub stats, top languages and streak for {USER}</title>']
    plen=len("gh stats --user "+USER)
    s.append(f'<defs><clipPath id="cp"><rect x="62" y="54" width="0" height="30"><animate attributeName="width" dur="{T}s" repeatCount="indefinite" keyTimes="0;{0.3/T:.4f};{1.8/T:.4f};0.95;1" values="0;0;{plen*11+10};{plen*11+10};0"/></rect></clipPath></defs>')
    s.append(f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{LINE}"/>')
    s.append(f'<rect width="{W}" height="34" rx="14" fill="#1f1d1b"/><rect y="20" width="{W}" height="14" fill="#1f1d1b"/>')
    for i,c in enumerate(["#ff5f57","#febc2e","#28c840"]): s.append(f'<circle cx="{22+i*18}" cy="17" r="5" fill="{c}"/>')
    s.append(f'<g font-family="{MONO}" font-size="15"><text x="500" y="22" text-anchor="middle" font-size="12" fill="{DIM}">zanjay7 — stats</text>')
    s.append(f'<text x="40" y="78" font-size="17" fill="{OR}">&gt;</text><text x="62" y="78" font-size="17" fill="{TXT}" clip-path="url(#cp)">gh stats --user {USER}</text>')
    def head(y,t,title,arg): s.append(f'<text x="40" y="{y}" xml:space="preserve"><tspan fill="{GRN}">●</tspan> <tspan font-weight="700" fill="{TXT}">{title}</tspan><tspan fill="{DIM}">({e(arg)})</tspan>{anim(t)}</text>')
    def conn(y,t): s.append(f'<text x="42" y="{y}" fill="{DIM}">⎿{anim(t)}</text>')
    head(118,2.0,"Bash","gh api users/"+USER)
    conn(142,2.5)
    if placeholder:
        s.append(f'<text x="62" y="142" fill="{DIM}">waiting for the first workflow run…{anim(2.5)}</text>')
        s.append('</g></svg>'); return "".join(s)
    items=[("stars",data["stars"]),("commits",data["commits"]),("pull requests",data["prs"]),("issues",data["issues"]),("repos",data["repos"]),("followers",data["followers"])]
    for i,(k,v) in enumerate(items):
        x=62+(i%3)*290; y=142+(i//3)*24
        s.append(f'<text x="{x}" y="{y}" fill="{DIM}">{k} <tspan fill="{BLU}" font-weight="700">{v:,}</tspan>{anim(2.5+i*0.25)}</text>')
    s.append(f'<text x="62" y="190" font-size="12" fill="{DIM}">commits, PRs and issues count the last 12 months{anim(4.2)}</text>')
    # languages
    head(226,4.6,"Read","languages.json")
    conn(250,5.0)
    langs=sorted(data["langs"].items(), key=lambda kv:-kv[1])[:6]; tot=sum(data["langs"].values()) or 1
    if not langs: s.append(f'<text x="62" y="250" fill="{DIM}">no language data yet{anim(5.0)}</text>')
    for i,(name,size) in enumerate(langs):
        y=250+i*24; pct=size/tot*100; bw=max(3,int(260*pct/100)); t=5.0+i*0.35
        s.append(f'<text x="62" y="{y}" fill="{TXT}">{e(name)}{anim(t)}</text>')
        s.append(f'<rect x="190" y="{y-11}" width="260" height="12" rx="2" fill="{TRACK}">{anim(t)}</rect>')
        s.append(f'<rect x="190" y="{y-11}" width="{bw}" height="12" rx="2" fill="{OR}"><animate attributeName="width" dur="{T}s" repeatCount="indefinite" keyTimes="0;{t/T:.4f};{(t+0.9)/T:.4f};0.95;1" values="0;0;{bw};{bw};0"/></rect>')
        s.append(f'<text x="466" y="{y}" fill="{DIM}">{pct:.1f}%{anim(t)}</text>')
    # streak
    y0=250+max(len(langs),1)*24+18
    head(y0,8.4,"Bash","gh streak")
    cur,best,last=streaks(data["days"])
    conn(y0+24,8.9)
    s.append(f'<text x="62" y="{y0+24}" fill="{TXT}" xml:space="preserve">current <tspan fill="{OR}" font-weight="700">{cur}d</tspan>  ·  longest <tspan fill="{OR}" font-weight="700">{best}d</tspan>  ·  <tspan fill="{BLU}" font-weight="700">{data["total"]:,}</tspan> contributions in the last year{anim(8.9)}</text>')
    mx=max([d["contributionCount"] for d in last]+[1]); by=y0+78
    s.append(f'<text x="62" y="{y0+54}" fill="{DIM}">last 30 days{anim(9.4)}</text>')
    for i,d in enumerate(last):
        h=max(3,int(34*d["contributionCount"]/mx)); col=OR if d["contributionCount"]>0 else TRACK
        s.append(f'<rect x="{62+i*16}" y="{by-h}" width="11" height="{h}" rx="2" fill="{col}"><title>{d["contributionCount"]} on {d["date"]}</title>{anim(9.6+i*0.04)}</rect>')
    s.append(f'<text x="{W-40}" y="{H-14}" text-anchor="end" font-size="12" fill="{DIM}">updated {dt.date.today().isoformat()}</text>')
    s.append('</g></svg>')
    return "".join(s)

if __name__=="__main__":
    data = fake() if os.environ.get("FAKE") else None if os.environ.get("PLACEHOLDER") else fetch()
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    open(OUT,"w").write(build(data)); print("wrote",OUT)
