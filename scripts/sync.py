#!/usr/bin/env python3
"""Refresh public portfolio statistics; failed sources leave their prior snapshot untouched."""
import html
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urlencode, quote, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
USER = 'mahbub-hasan-abid'
ORCID = '0009-0004-5892-1803'
CF = 'mahbub_hasan_abid'
PROFILE = f'https://orcid.org/{ORCID}'
OVERRIDES = json.loads((ROOT/'scripts/repository-overrides.json').read_text())
GROUPS = ['Mobile & desktop', 'Web & developer tools', 'AI, research & coursework', 'Profiles & learning resources']
E = lambda value: html.escape(str(value), quote=True)

def get_json(url, headers=None):
    req = Request(url, headers={'User-Agent':'MahbubPortfolioSync/1.0','Accept':'application/json', **(headers or {})})
    with urlopen(req, timeout=30) as response:
        return json.load(response)

def replace(s, key, value):
    pattern = r'<!--SYNC:'+key+r'-->.*?<!--/SYNC:'+key+r'-->'
    result,n = re.subn(pattern, lambda _: f'<!--SYNC:{key}-->{value}<!--/SYNC:{key}-->',s,flags=re.S)
    if n != 1: raise ValueError(f'Missing or duplicate marker {key}')
    return result

def github_repos():
    headers = {'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    repos=[]
    for page in range(1,101):
        items=get_json(f'https://api.github.com/users/{USER}/repos?'+urlencode({'per_page':100,'page':page,'sort':'full_name','type':'owner'}),headers)
        if not isinstance(items,list): raise ValueError('Invalid GitHub response')
        repos.extend(items)
        if len(items)<100: break
    else: raise ValueError('GitHub pagination limit reached')
    if not repos: raise ValueError('Empty GitHub result; keep existing directory')
    return repos

def group_for(repo):
    name=repo['name']
    if name in OVERRIDES: return OVERRIDES[name]['group']
    language=(repo.get('language') or '').lower()
    keywords=' '.join([name,repo.get('description') or '',*repo.get('topics',[])]).lower()
    if name.lower()==USER or repo.get('fork') or 'portfolio' in keywords: return 3
    if language in {'dart','kotlin','swift','objective-c'} or any(x in keywords for x in ['flutter','android','mobile app','desktop app']): return 0
    if any(x in keywords for x in ['machine learning','deep learning','research','cryptography','computer vision','coursework','data science']): return 2
    if language in {'javascript','typescript','html','css','php'} or any(x in keywords for x in ['web','extension','backend']): return 1
    if language in {'python','c','c++','java','jupyter notebook'}: return 2
    return 3

def render_github(repos):
    groups=[[] for _ in GROUPS];seen=set()
    for r in repos:
        if r.get('private') is not False or r.get('owner',{}).get('login','').lower()!=USER: continue
        name=r['name']
        if name in seen: continue
        seen.add(name)
        card=f'<article class="repo-card"><div class="repo-meta"><span>{E(r.get("language") or "Repository")}</span>'
        card+=f'<span>★ {int(r["stargazers_count"])}</span><span>Forks {int(r["forks_count"])}</span></div>'
        url=f'https://github.com/{USER}/{quote(name,safe="")}'
        desc=r.get('description') or OVERRIDES.get(name,{}).get('description') or ''
        card+=f'<h4><a href="{E(url)}">{E(name)}</a></h4>'
        if desc: card+=f'<p>{E(desc)}</p>'
        card+=f'<a class="text-link" href="{E(url)}">GitHub ↗</a></article>'
        groups[group_for(r)].append((name.lower(),card))
    count=len(seen)
    if not count: raise ValueError('No public owned repositories returned')
    result=''
    for i,group in enumerate(groups):
        cards=''.join(c for _,c in sorted(group))
        result+=f'<section class="repo-group" data-group="{i}"><h3>{E(GROUPS[i])} <span class="repo-group-count">{len(group)}</span></h3><div class="repo-grid">{cards}</div></section>'
    return result,count

def sync_github(index,resume):
    block,n=render_github(github_repos())
    index=replace(index,'REPOS',block)
    index=replace(index,'REPO_SUMMARY',f'{n} public repositories spanning software development, research, coursework and learning resources.')
    index=replace(index,'REPO_COUNT',str(n))
    index=replace(index,'REPO_STATUS',f'Showing {n} of {n} repositories')
    resume=replace(resume,'REPO_COUNT',str(n))
    print(f'GitHub: {n} public repositories')
    return index,resume

def value(obj):
    return obj.get('value','') if isinstance(obj,dict) else ''

def normalized_title(s):
    return re.sub(r'[^a-z0-9]+','',s.lower())

def normalize_doi(s):
    return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)','',s.strip(),flags=re.I).lower()

def doi_from(items):
    for e in items or []:
        if e.get('external-id-type','').lower()=='doi' and str(e.get('external-id-relationship','self')).lower()=='self':
            doi=normalize_doi(e.get('external-id-value',''))
            if doi.startswith('10.') and '/' in doi and not any(x.isspace() for x in doi): return doi
    return ''

def orcid_works():
    headers = {'Accept':'application/vnd.orcid+json'}
    token=os.environ.get('ORCID_READ_TOKEN')
    if token: headers['Authorization']='Bearer '+token
    data=get_json(f'https://pub.orcid.org/v3.0/{ORCID}/works',headers)
    groups=data.get('group')
    if not isinstance(groups,list) or not groups: raise ValueError('Empty/unavailable ORCID works')
    works=[]
    for group in groups:
        summaries=group.get('work-summary',[])
        for w in summaries:
            if str(w.get('visibility') or 'PUBLIC').upper()!='PUBLIC': continue
            title=value((w.get('title') or {}).get('title'))
            if not title: continue
            doi=doi_from((w.get('external-ids') or {}).get('external-id',[])) or doi_from((group.get('external-ids') or {}).get('external-id',[]))
            year=value((w.get('publication-date') or {}).get('year'))
            kind=w.get('type','work').replace('-',' ').title()
            # Use only official DOI or ORCID record links, not arbitrary external links.
            url='https://doi.org/'+quote(doi,safe='/():.-_') if doi else PROFILE
            works.append({'title':title,'doi':doi,'year':year,'kind':kind,'url':url,'venue':value(w.get('journal-title'))})
            break
    if not works: raise ValueError('No readable ORCID work summaries')
    return works

def sync_orcid(index,resume):
    # Manual publications are the source of truth; append additional public works without duplicates.
    baseline=re.sub(r'<!--SYNC:ORCID_WORKS-->.*?<!--/SYNC:ORCID_WORKS-->','',index,flags=re.S)
    section=baseline.split('id="research"',1)[1].split('id="projects"',1)[0]
    known_dois={normalize_doi(html.unescape(x)) for x in re.findall(r'href="(https://doi\.org/[^"]+)"',section)}
    known_titles={normalized_title(html.unescape(x)) for x in re.findall(r'<h3>(.*?)</h3>',section,re.S)}
    base_count=len(known_titles)
    works=[]
    for w in sorted(orcid_works(),key=lambda w:(w['year'],w['title']),reverse=True):
        title=normalized_title(w['title'])
        if (w['doi'] and w['doi'] in known_dois) or title in known_titles: continue
        known_titles.add(title)
        if w['doi']:known_dois.add(w['doi'])
        works.append(w)
    cards=[]; rows=[]
    for i,w in enumerate(works,base_count+1):
        meta=' · '.join(x for x in [w['kind'],w['year']] if x)
        cards.append(f'<article class="pub"><div class="pub-num">{i:02}</div><div><div class="pub-meta">{E(meta)}</div><h3>{E(w["title"])}</h3><p>{E(w["venue"] or "ORCID record")}</p></div><a class="pub-link" href="{E(w["url"])}">{"DOI" if w["doi"] else "ORCID"} ↗</a></article>')
        rows.append(f'<li><a href="{E(w["url"])}">{E(w["title"])}</a> ({E(meta)})</li>')
    index=replace(index,'ORCID_WORKS',''.join(cards))
    resume=replace(resume,'RESUME_WORKS',''.join(rows))
    n=base_count+len(works)
    label='Research works' if works else 'IEEE publications'
    index=replace(index,'HERO_PUBLICATIONS',f'<strong>{n}</strong><span>{label}</span>')
    index=replace(index,'RESEARCH_COUNT',f'<strong>{n:02}</strong><span>{"Listed works" if works else "IEEE Xplore"}</span>')
    resume=replace(resume,'RESUME_PUBLICATIONS',f'{n} listed research works' if works else 'five IEEE conference publications')
    if works:
        index=index.replace('<span class="pill">Latest</span>','')
        resume=resume.replace('Research Publications (IEEE, 2026)','Research Publications &amp; Works')
    print(f'ORCID: {len(works)} additional public works, deduplicated against the curated list')
    return index,resume

def cf_call(method,params):
    data=get_json(f'https://codeforces.com/api/{method}?'+urlencode(params))
    if data.get('status')!='OK': raise ValueError('Codeforces API request failed')
    return data['result']

def codeforces_stats():
    user=cf_call('user.info',{'handles':CF})[0]
    solved=set();page_size=1000
    for start in range(1,100001,page_size):
        time.sleep(2.1)
        submissions=cf_call('user.status',{'handle':CF,'from':start,'count':page_size})
        if not isinstance(submissions,list): raise ValueError('Invalid submissions response')
        for sub in submissions:
            if sub.get('verdict')!='OK':continue
            p=sub.get('problem',{})
            if p.get('contestId') is not None and p.get('index'):solved.add((p['contestId'],p['index']))
            elif p.get('name'):solved.add(('other',p['name']))
        if len(submissions)<page_size:break
    else: raise ValueError('Incomplete Codeforces pagination')
    if not solved: raise ValueError('No solved problems returned')
    return len(solved),int(user['rating']),int(user['maxRating']),user.get('maxRank','')

def sync_codeforces(index,resume):
    n,r,best,rank=codeforces_stats()
    text=f'Codeforces: {n} unique problems solved; current rating {r}; peak rating {best} ({rank.title()}).'
    index=replace(index,'CODEFORCES',E(text));resume=replace(resume,'RESUME_CODEFORCES',E(text))
    print(f'Codeforces: {n} unique accepted problems, rating {r}')
    return index,resume

def main():
    ip=ROOT/'index.html';rp=ROOT/'resume.html'
    index=ip.read_text();resume=rp.read_text();errors=0
    for source,fn in [('GitHub',sync_github),('ORCID',sync_orcid),('Codeforces',sync_codeforces)]:
        try:
            index,resume=fn(index,resume)
        except Exception as exc:
            errors+=1
            # Do not print request headers or secret tokens.
            print(f'::warning::{source} refresh failed ({type(exc).__name__}); keeping last saved snapshot.')
    ip.write_text(index);rp.write_text(resume)
    print(f'Sync finished; {errors} source(s) unavailable.')
if __name__=='__main__':main()
