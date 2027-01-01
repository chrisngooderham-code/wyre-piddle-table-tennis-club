"""Validate editor-managed data before a deployment. No network or dependencies."""
import json, re
from pathlib import Path
from datetime import date, time
from decimal import Decimal
from urllib.parse import urlsplit
ROOT=Path(__file__).parent
def read(name):
    return json.loads((ROOT/'content'/f'{name}.json').read_text(encoding='utf-8'))
def check(ok, message):
    if not ok:
        raise ValueError(message)
def string(value, label):
    check(isinstance(value,str) and bool(value.strip()), f'{label} must not be empty')
def photo(value,label):
    if not value:
        return
    check(isinstance(value,str) and re.fullmatch(r'assets/[\w.-]+\.(?:jpe?g|png|webp|gif)',value,re.I), f'{label}: invalid photo filename')
    check((ROOT/'docs'/value).is_file(),f'{label}: missing photo {value}')
def link(value):
    string(value,'Link')
    u=urlsplit(value)
    check((u.scheme in ('https','http') and bool(u.netloc)) or (not u.scheme and not u.netloc and not value.startswith(('/', '\\')) and not '..' in u.path.split('/') and '\\' not in value), f'Unsafe link: {value}')
def main():
    news=read('news'); seen=set()
    check(isinstance(news,list),'News must be a list')
    for n in news:
        slug=n['slug']; check(isinstance(slug,str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug) and slug not in seen,'Duplicate or invalid news URL')
        seen.add(slug)
        for k in ('title','category','summary'): string(n[k],f'{slug}: {k}')
        check(isinstance(n['body'],list) and len(n['body'])>0,f'{slug}: add article text')
        for p in n['body']: string(p,'Article paragraph')
        if n['date']: date.fromisoformat(n['date'])
        else:
            string(n.get('display_date'),'Display date'); date.fromisoformat(n['sort_date']+'-01-01' if len(n['sort_date'])==4 else n['sort_date'])
        photo(n.get('image'),slug)
        if n.get('image_max_width'): check(isinstance(n['image_max_width'],int) and 100<=n['image_max_width']<=1200,'Invalid photo width')
        for f in n.get('gallery',[]): photo(f['image'],slug); string(f['caption'],'Caption')
        if n.get('link'): link(n['link']); string(n['linkLabel'],'Link label')
        for l in n.get('links',[]): link(l['url']); string(l['label'],'Link label')
    check({'cgi-kit-sponsor','remembering-ray-griffiths-2023'}<=seen,'Keep the two articles linked from permanent pages')
    honours=read('honours')
    for key in ('ray_griffiths_memorial_cup','novice_singles'):
        years=set()
        for h in honours[key]:
            y=h['year']; check(type(y) is int and 1900<=y<=2100 and y not in years,'Invalid or duplicate competition year'); years.add(y)
            string(h['winner'],'Winner')
            photo(h.get('image'),'Winner photo'); photo(h.get('runner_up_image'),'Runner-up photo')
            check(not h.get('runner_up_image') or bool(h.get('runner_up')),'Add runner-up names')
    teams=read('teams')
    for g in teams:
        string(g['division'],'Division')
        for t in g['teams']:
            for k in ('name','leagueName','captain','night','venue'): string(t[k],f'Team {k}')
            check(t['venue'] in ('Wyre Piddle Village Hall','Pinvin Memorial Hall'),'Select a match venue')
    s=read('settings')
    times=[s[k] for k in ('session_start','coaching_end','session_end')]
    for t in times: check(bool(re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',t)),'Enter a valid time')
    check(times[0]<times[1]<times[2],'Session times must be in order')
    for k in ('session_fee','monthly_fee'):
        v=s[k]; check(bool(re.fullmatch(r'\d{1,4}(?:\.\d{1,2})?',v)),f'Invalid fee: {k}')
    check(bool(re.fullmatch(r'20\d{2}/\d{2}',s['league_season'])),'Use season format 2026/27')
    print('Content validation passed.')
if __name__=='__main__': main()
