"""Generate monochrome SVG cards from public GitHub data; no third-party packages."""
import os, json, urllib.request, urllib.parse, collections, datetime, pathlib, html
from zoneinfo import ZoneInfo
ROOT=pathlib.Path(__file__).resolve().parents[1]/'assets'; ROOT.mkdir(exist_ok=True)
USER=os.environ.get('PROFILE_USER','barbaraakk'); TOKEN=os.environ.get('GITHUB_TOKEN','')
def api(path):
 req=urllib.request.Request('https://api.github.com/'+path,headers={'Accept':'application/vnd.github+json','User-Agent':'profile-readme-stats',**({'Authorization':'Bearer '+TOKEN} if TOKEN else {})})
 with urllib.request.urlopen(req,timeout=45) as r:return json.load(r)
def pages(path):
 result=[]
 for i in range(1,101):
  batch=api(path+('&' if '?' in path else '?')+f'per_page=100&page={i}');result.extend(batch)
  if len(batch)<100:break
 return result
def svg(name,w,h,parts,bg='#000000'):
 (ROOT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" rx="5" fill="{bg}"/>'+''.join(parts)+'</svg>',encoding='utf-8')
def text(x,y,s,size=13,color='#d0d0d0',bold=False,anchor='start',mono=False):
 return f'<text x="{x}" y="{y}" font-family="{ "monospace" if mono else "Arial,sans-serif"}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{html.escape(str(s))}</text>'
def render(stars=None,commits=None,prs=None,issues=None,langs=None,bins=None,repo_count=None):
 fmt=lambda n:'—' if n is None else f'{n:,}'
 parts=[text(18,28,"Bárbara's GitHub Stats",16,'#eeeeee',True)]
 for i,(k,v) in enumerate([('Total Stars Earned',stars),('Commits (public owned repos, 1y)',commits),('Public Pull Requests',prs),('Public Issues',issues),('Public repositories',repo_count)]):
  parts.extend([text(18,53+i*23,k,12),text(390,53+i*23,fmt(v),13,'#eeeeee',True,'end')])
 svg('github-stats.svg',410,178,parts)
 parts=[text(18,28,'Most Used Languages',16,'#eeeeee',True)]
 if langs:
  pairs=langs.most_common(6);total=sum(langs.values());remaining=total-sum(v for _,v in pairs)
  if remaining:pairs.append(('Other',remaining))
  colors=['#eeeeee','#bdbdbd','#969696','#747474','#555555','#3d3d3d','#292929'];x=18
  for i,(k,v) in enumerate(pairs):
   width=294*v/total;parts.append(f'<rect x="{x}" y="45" width="{width}" height="8" fill="{colors[i]}"/>');x+=width
   col=i//4; row=i%4; xx=18+col*155;yy=77+row*23
   parts.extend([f'<circle cx="{xx+4}" cy="{yy-4}" r="4" fill="{colors[i]}"/>',text(xx+14,yy,k,10),text(xx+145,yy,f'{100*v/total:.1f}%',10,'#cccccc',False,'end')])
 else:parts.append(text(18,83,'Awaiting first update',13))
 svg('top-languages.svg',330,178,parts)
 parts=[];total=sum(bins or [])
 for i,label in enumerate(['Morning','Daytime','Evening','Night']):
  n=bins[i] if bins is not None else None;pct=n/total if total and n is not None else 0;y=17+i*17
  parts.extend([text(8,y,label,11,mono=True),text(151,y,fmt(n)+' commits',10,anchor='end',mono=True)])
  for j in range(20):parts.append(f'<rect x="{163+j*8}" y="{y-9}" width="7" height="10" fill="{ "#dddddd" if j<round(pct*20) else "#34383e"}"/>')
  parts.append(text(395,y,'— %' if n is None else f'{pct*100:.1f}%',10,anchor='end',mono=True))
 svg('coding-activity.svg',405,78,parts,'#161b22')
def main():
 repos=pages(f'users/{USER}/repos?type=owner');repos=[r for r in repos if not r.get('private') and not r.get('fork')]
 langs=collections.Counter(); bins=[0]*4; seen=set();since=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=365)).isoformat().replace('+00:00','Z');tz=ZoneInfo('America/Sao_Paulo')
 for r in repos:
  full=r['full_name'];langs.update(api(f'repos/{full}/languages'))
  if not r.get('size'):continue
  for c in pages(f'repos/{full}/commits?'+urllib.parse.urlencode({'author':USER,'since':since})):
   if c['sha'] in seen:continue
   seen.add(c['sha']);hour=datetime.datetime.fromisoformat(c['commit']['author']['date'].replace('Z','+00:00')).astimezone(tz).hour
   bins[0 if 6<=hour<12 else 1 if 12<=hour<18 else 2 if 18<=hour<24 else 3]+=1
 def count(kind):return api('search/issues?'+urllib.parse.urlencode({'q':f'author:{USER} is:{kind} is:public'}))['total_count']
 render(sum(r['stargazers_count'] for r in repos),len(seen),count('pr'),count('issue'),langs,bins,len(repos))
if __name__=='__main__':
 import sys
 if '--placeholder' in sys.argv:render()
 else:main()
