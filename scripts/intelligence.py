import os,json,urllib.request,urllib.error,datetime,html
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
OUT=Path('assets/nexus/intelligence'); OUT.mkdir(parents=True,exist_ok=True)
OWNER='VOXX-DIGITAL'
PROJECTS=[('VOXX SMART ENGINE','https://voxx.in'),('VOXX KEY','https://voxxadminconsole.netlify.app'),('SISIREY.VOX','https://portfoliovox.vercel.app'),('LOVORA MEOW','https://lovorameowbysisirey.vercel.app'),('RATAN CHINESE','https://ratanchinese.vercel.app')]
def api(path):
    headers={'User-Agent':'VOXX-Portfolio','Accept':'application/vnd.github+json'}
    if os.getenv('GH_TOKEN'): headers['Authorization']='Bearer '+os.environ['GH_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com'+path,headers=headers),timeout=20) as r: return json.load(r)
def check(p):
    try:
        with urllib.request.urlopen(urllib.request.Request(p[1],headers={'User-Agent':'VOXX-Portfolio availability check'}),timeout=15) as r: return p[0],f'HTTP {r.status} · reachable','#79dfbd'
    except urllib.error.HTTPError as e: return p[0],f'HTTP {e.code} · check required','#f2bc79'
    except Exception: return p[0],'Unreachable from runner','#f2bc79'
def panel(name,title,rows,stamp):
    h=100+len(rows)*43
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}"><rect x="2" y="2" width="896" height="{h-4}" rx="18" fill="#14121e" stroke="#7855b5"/><g font-family="Arial,sans-serif"><text x="30" y="40" fill="#d5baff" font-size="25" font-weight="bold">{html.escape(title)}</text>']
    for i,(a,b,c) in enumerate(rows):
        y=78+i*43;s.append(f'<text x="30" y="{y}" fill="#e8e5ef" font-size="19">{html.escape(str(a))}</text><text x="870" y="{y}" text-anchor="end" fill="{c}" font-size="18">{html.escape(str(b))}</text><path d="M30 {y+13} H870" stroke="#30283e"/>')
    s.append(f'<text x="30" y="{h-15}" fill="#a9a3b7" font-size="13">{html.escape(stamp)}</text></g></svg>'); (OUT/name).write_text(''.join(s))
def main():
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('Checked %Y-%m-%d %H:%M UTC')
    with ThreadPoolExecutor(max_workers=5) as pool: status=list(pool.map(check,PROJECTS))
    panel('status.svg','DEPLOYMENT AVAILABILITY',status,stamp+' · HTTP reachability only')
    try:
        repos=[]
        for page in range(1,101):
            batch=api(f'/users/{OWNER}/repos?per_page=100&page={page}'); repos+=batch
            if len(batch)<100: break
        rows=[('Public repositories',len(repos),'#c7a6ff'),('Public stars',sum(r['stargazers_count'] for r in repos),'#f2bc79'),('Public forks',sum(r['forks_count'] for r in repos),'#79dfbd'),('Primary languages',len({r['language'] for r in repos if r['language']}),'#80caff')]
        panel('metrics.svg','ENGINEERING METRICS',rows,stamp)
        recent=sorted(repos,key=lambda r:r['pushed_at'] or '',reverse=True)[:5]
        panel('updates.svg','RECENT REPOSITORY UPDATES',[(r['name'][:45],(r['pushed_at'] or 'Unknown')[:10],'#c7a6ff') for r in recent] or [('No public repositories','—','#aaa')],stamp+' · last push, not release date')
    except Exception as e:
        print('GitHub API unavailable:',type(e).__name__)
        for f,t in [('metrics.svg','ENGINEERING METRICS'),('updates.svg','RECENT REPOSITORY UPDATES')]:
            if not (OUT/f).exists(): panel(f,t,[('Data unavailable','Retry next run','#f2bc79')],stamp)
if __name__=='__main__': main()
