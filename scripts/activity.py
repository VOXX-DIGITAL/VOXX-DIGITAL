import os,json,urllib.request,datetime,html
from pathlib import Path
root=Path('assets/nexus'); user=os.environ['GITHUB_REPOSITORY_OWNER']; token=os.environ['GH_TOKEN']
def req(url,data=None):
 r=urllib.request.Request(url,data=json.dumps(data).encode() if data else None,headers={'Authorization':'Bearer '+token,'User-Agent':'voxx-nexus','Content-Type':'application/json'});return json.load(urllib.request.urlopen(r))
q='query($u:String!){user(login:$u){followers{totalCount} repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday date}}}}}}'
r=req('https://api.github.com/graphql',{'query':q,'variables':{'u':user}})['data']['user']; cal=r['contributionsCollection']['contributionCalendar']; repos=[]; page=1
while True:
 batch=req(f'https://api.github.com/users/{user}/repos?per_page=100&page={page}');repos+=batch
 if len(batch)<100:break
 page+=1
langs={}
for repo in repos:
 if repo['fork']:continue
 for k,v in req(repo['languages_url']).items():langs[k]=langs.get(k,0)+v
def text(x,y,s,size=22,color='#dbeafe'):return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{color}">{html.escape(str(s))}</text>'
def save(n,h,b): (root/(n+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {h}" width="800" height="{h}"><rect width="800" height="{h}" rx="20" fill="#10182b"/>{b}</svg>')
save('stats',150,text(25,35,'PUBLIC GITHUB SIGNAL',24,'#22d3ee')+text(25,85,f"{r['repositories']['totalCount']} public repositories   /   {r['followers']['totalCount']} followers",25)+text(25,120,f"{cal['totalContributions']} contributions in calendar",23))
b=text(25,35,'LANGUAGES BY REPOSITORY BYTES',23,'#a78bfa'); total=sum(langs.values()); top=sorted(langs.items(),key=lambda x:-x[1])[:8]
for i,(k,v) in enumerate(top):
 y=65+i*40;b+=text(25,y+17,k,18)+f'<rect x="210" y="{y}" width="{450*v/total:.1f}" height="20" rx="5" fill="#22d3ee"/>'+text(680,y+17,f'{100*v/total:.1f}%',17)
if not top:b+=text(25,80,'No public language data yet.')
save('languages',max(115,85+40*len(top)),b)
b=text(25,35,'3D CONTRIBUTION CALENDAR',24,'#34d399')
for i,w in enumerate(cal['weeks']):
 for d in w['contributionDays']:
  n=d['contributionCount']; j=d['weekday'];x=30+i*13+j*3;y=175+j*13-i*.8;h=min(70,n*5);c='#22d3ee' if n else '#27344b';b+=f'<path d="M{x} {y-h}l8 -4 8 4 -8 4z" fill="{c}"/><path d="M{x} {y-h}v{h+5}l8 4v-{h+5}z" fill="#235a83"/><path d="M{x+16} {y-h}v{h+5}l-8 4v-{h+5}z" fill="#5143a3"/>'
save('calendar',285,b)
