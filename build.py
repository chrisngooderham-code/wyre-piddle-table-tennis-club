import json,html,argparse,pathlib,re
from datetime import date
from urllib.parse import urlencode, urlsplit
ROOT=pathlib.Path(__file__).parent
OUT=ROOT/'docs'
OUT.mkdir(exist_ok=True)
esc=html.escape
club='Wyre Piddle Table Tennis Club'
email='wyrepiddletabletennis@gmail.com'
tte='https://wyrepiddlettc.ttclubs.co.uk/'
league='https://www.tabletennis365.com/Worcester_TTL/'
official='https://worcester.ttleagues.com/'
fb='https://facebook.com/WyrePiddleTableTennisClub'
args=argparse.ArgumentParser()
args.add_argument('--domain',default='https://wyrepiddletabletennisclub.co.uk',help='Final public origin, e.g. https://wyrepiddlettc.co.uk')
domain=args.parse_args().domain.rstrip('/')
news=sorted(json.loads((ROOT/'content/news.json').read_text(encoding='utf-8')), key=lambda n:n.get('date') or n.get('sort_date',''), reverse=True)
teams=json.loads((ROOT/'content/teams.json').read_text(encoding='utf-8'))
honours=json.loads((ROOT/'content/honours.json').read_text(encoding='utf-8'))
settings=json.loads((ROOT/'content/settings.json').read_text(encoding='utf-8'))
def time_range(start,end):
 def fmt(t):
  h,m=map(int,t.split(':'))
  return str(h%12 or 12)+(':'+str(m).zfill(2) if m else ''), 'am' if h<12 else 'pm'
 sa,ap=fmt(start); sb,bp=fmt(end)
 return sa+(ap if ap!=bp else '')+'–'+sb+bp
practice_time=esc(time_range(settings['session_start'],settings['session_end']))
coach_time=esc(time_range(settings['session_start'],settings['coaching_end']))
social_time=esc(time_range(settings['coaching_end'],settings['session_end']))
session_fee=esc(settings['session_fee'])
monthly_fee=esc(settings['monthly_fee'])
season=esc(settings['league_season'])
team_count=sum(len(g['teams']) for g in teams)
team_count_word={0:'no',1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',7:'seven',8:'eight',9:'nine',10:'ten',11:'eleven',12:'twelve'}.get(team_count,str(team_count))
team_noun='team' if team_count==1 else 'teams'
team_count_label=team_count_word+' '+team_noun
nav=[('index.html','Home'),('play.html','Come & play'),('coaching.html','Coaching'),('teams.html','League teams'),('news.html','News'),('history.html','History'),('club.html','Club info'),('contact.html','Contact')]
pages=[]
def a(url,label,cls='',download=False):
 external=urlsplit(url).scheme in ('http','https') and urlsplit(url).netloc.lower() not in {urlsplit(domain).netloc.lower(),'wyrepiddletabletennisclub.co.uk','www.wyrepiddletabletennisclub.co.uk'}
 return f'<a href="{esc(url,quote=True)}"'+(f' class="{cls}"' if cls else '')+(' download' if download else '')+(' target="_blank" rel="noopener noreferrer"' if external else '')+f'>{esc(label)}</a>' 
def btn(url,label,kind=''):return a(url,label,'button'+(' '+kind if kind else ''))
def header(active):
 links=''.join(f'<li><a href="{url}"'+(' aria-current="page"' if url==active else '')+f'>{esc(label)}</a></li>' for url,label in nav)
 return f'''<a class="skip" href="#main">Skip to content</a><div class="topline"><div class="container"><span>Serving Wyre Piddle, Pinvin &amp; Pershore · Established 1981</span>{a(fb,"Find us on Facebook")}</div></div><header class="site-header"><div class="container nav-inner"><a class="brand" href="index.html" aria-label="{club} – home"><img src="assets/club-logo.jpg" alt="{club} logo" width="112" height="75"><span class="brand-label">Wyre Piddle<span>TABLE TENNIS CLUB</span></span></a><button class="nav-button" aria-expanded="false" aria-controls="navigation">Menu</button><nav aria-label="Main navigation"><ul class="nav-links" id="navigation">{links}</ul></nav></div></header>'''
def footer():
 return f'''<footer class="footer"><div class="container"><div class="footer-grid"><div><div class="footer-brand">{club}</div><p>Founded in Wyre Piddle on 2 November 1981.<br>Playing in Wyre Piddle, Pinvin and Pershore.</p><p><a href="mailto:{email}">{email}</a></p></div><div><h3>Playing at the club</h3><ul><li>{a('play.html','Sunday sessions')}</li><li>{a('teams.html','Teams & results')}</li><li>{a('coaching.html','TT Awards Pathway')}</li><li>{a('venues.html','Our venues')}</li></ul></div><div><h3>Club information</h3><ul><li>{a('club.html','Membership & policies')}</li><li>{a('history.html','History & honours')}</li><li>{a(fb,'Facebook')}</li><li>{a(tte,'Table Tennis England club profile')}</li></ul></div></div><div class="footer-bottom"><span>© {date.today().year} {club}</span><span>Club kit sponsor: <b>CGI</b></span></div></div></footer>'''
def page(file,title,description,body,active=None,structured=None,share_image=None,share_alt=None):
 pages.append(file)
 # Give Google a clear site name and a descriptive, page-specific title.
 full=club+' | Pershore, Worcestershire' if file=='index.html' else title+' | Wyre Piddle TTC'
 url=domain+'/'+('' if file=='index.html' else file)
 canonical=f'<link rel="canonical" href="{esc(url)}">' if domain else ''
 share_image=share_image or 'assets/practice.jpg'
 share_alt=share_alt or 'Wyre Piddle Table Tennis Club members playing table tennis'
 share_url=f'{domain}/{share_image}'
 share_type='article' if structured else 'website'
 graph=[]
 if domain:
  org_id=domain+'/#club'
  site_id=domain+'/#website'
  page_id=url+'#webpage'
  if file=='index.html':
   graph.extend([
    {'@type':['Organization','SportsOrganization'],'@id':org_id,'name':club,'alternateName':'Wyre Piddle TTC','url':domain+'/','logo':domain+'/assets/club-logo.jpg','email':email,'sport':'Table tennis','foundingDate':'1981-11-02','areaServed':['Wyre Piddle','Pinvin','Pershore','Worcestershire'],'sameAs':[fb,tte]},
    {'@type':'WebSite','@id':site_id,'url':domain+'/','name':club,'alternateName':'Wyre Piddle TTC','inLanguage':'en-GB','publisher':{'@id':org_id}}
   ])
  page_type={'contact.html':'ContactPage','history.html':'AboutPage','news.html':'CollectionPage'}.get(file,'WebPage')
  webpage={'@type':page_type,'@id':page_id,'name':full,'description':description,'url':url,'inLanguage':'en-GB','isPartOf':{'@id':site_id},'about':{'@id':org_id}}
  if structured:
   article=dict(structured)
   article.pop('@context',None)
   article.update({'@type':'Article','@id':url+'#article','url':url,'mainEntityOfPage':{'@id':page_id},'publisher':{'@id':org_id},'author':{'@type':'Organization','@id':org_id,'name':club,'url':domain+'/'},'inLanguage':'en-GB'})
   if share_image!='assets/practice.jpg': article['image']=share_url
   webpage['mainEntity']={'@id':article['@id']}
   graph.append(article)
  graph.append(webpage)
 social=f'<meta property="og:site_name" content="{esc(club,quote=True)}"><meta property="og:locale" content="en_GB"><meta property="og:url" content="{esc(url,quote=True)}"><meta property="og:image" content="{esc(share_url,quote=True)}"><meta property="og:image:alt" content="{esc(share_alt,quote=True)}"><meta name="twitter:card" content="summary_large_image">' if domain else ''
 schema=f'<script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@graph':graph}).replace(chr(60),chr(92)+"u003c")}</script>' if graph else ''
 (OUT/file).write_text(f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(full)}</title><meta name="description" content="{esc(description,quote=True)}"><meta property="og:title" content="{esc(full,quote=True)}"><meta property="og:description" content="{esc(description,quote=True)}"><meta property="og:type" content="{share_type}">{social}{canonical}<link rel="icon" href="assets/club-logo.jpg"><link rel="stylesheet" href="assets/style.css?v=20270101-awards">{schema}</head><body>{header(active or file)}<main id="main">{body}</main>{footer()}<script defer src="assets/site.js"></script></body></html>''',encoding='utf-8')

def hero(title,desc,over='',actions=''):
 return f'<section class="page-hero"><div class="container">'+(f'<div class="eyebrow">{esc(over)}</div>' if over else '')+f'<h1>{esc(title)}</h1><p>{esc(desc)}</p>'+ (f'<div class="actions">{actions}</div>' if actions else '')+'</div></section>'
def section(body,cls=''):return f'<section class="section {cls}"><div class="container">{body}</div></section>'
def sh(title,desc='',action=''):return f'<div class="section-head"><div><h2>{esc(title)}</h2>'+ (f'<p>{esc(desc)}</p>' if desc else '')+f'</div>{action}</div>'
def card(title,desc,link,label,img=None,alt=None,visual=''):
 pic=f'<img src="{esc(img)}" alt="{esc(alt or "")}" loading="lazy">' if img else visual
 return f'<article class="card">{pic}<div class="card-body"><h3>{esc(title)}</h3><p>{esc(desc)}</p>{a(link,label,"plain-link")}</div></article>'
def date_label(d):return date.fromisoformat(d).strftime('%d %B %Y').lstrip('0') if d else 'Club update'
def news_date_label(n):return n.get('display_date') or date_label(n.get('date'))
def ncard(n):
 img_style=' style="object-fit:contain;background:var(--soft)"' if n.get("image_max_width") else ''
 img=f'<img src="{esc(n["image"])}" alt="{esc(n.get("alt",""))}" loading="lazy"{img_style}>' if n.get('image') else ''
 return f'<article class="card news-card {"has-image" if img else ""}{" portrait-cover" if n.get("gallery") and not n.get("wide_gallery") else ""}" data-news data-category="{esc(n["category"])}">{img}<div class="card-body"><div class="meta">{esc(news_date_label(n))} · {esc(n["category"])}</div><h3>{a("news-"+n["slug"]+".html",n["title"])}</h3><p>{esc(n["summary"])}</p>{a("news-"+n["slug"]+".html","Read more","plain-link")}</div></article>'
PATHWAY_AWARDS=[
 ('bronze','Bronze','A confident foundation. Players demonstrate core strokes, movement and control across a balanced assessment.'),
 ('silver','Silver','Growing consistency and range. Players connect skills with stronger placement, decision-making and recovery.'),
 ('gold','Gold','A rounded, capable game. Players show technical quality and dependable execution across more demanding tasks.'),
 ('platinum','Platinum','The highest pathway standard, recognising advanced ability, consistency and complete all-round performance.')
]
MILESTONE_AWARDS=[
 ('back-spin','Back Spin','Backspin serves','Develop purposeful backspin and the confidence to make the serve work for the player.'),
 ('side-spin','Side Spin','Sidespin serves','Shape the ball with sidespin, adding variation and new tactical possibilities to the service game.'),
 ('smash-speed','Smash Speed','Forehand smashes','Celebrate controlled power: build the timing, technique and confidence needed to finish the point.'),
 ('top-spin','Top Spin','Topspin loops','Demonstrate a reliable topspin loop and learn to turn rotation into a consistent attacking weapon.')
]
def award_badge(slug,name,size=320):
 return f'<img src="assets/ttap-badge-{esc(slug)}.webp" alt="{esc(name)} award badge" width="{size}" height="{size}" loading="lazy">'
award_visual='<div class="award-visual"><div class="ttap-mini-badges">'+''.join(award_badge(slug,name,70) for slug,name,_ in PATHWAY_AWARDS)+'</div><strong>Table Tennis<br>Awards Pathway</strong></div>'
def awards_grid(items,milestones=False):
 cards=[]
 for i,item in enumerate(items,1):
  slug,name=item[:2]
  sub=item[2] if milestones else f'Pathway level {i}'
  desc=item[3] if milestones else item[2]
  cards.append(f'<article class="ttap-award">{award_badge(slug,name)}<div><h4>{esc(name)}</h4><p class="ttap-award-level">{esc(sub)}</p><p>{esc(desc)}</p></div></article>')
 return '<div class="ttap-grid">'+''.join(cards)+'</div>'

home=f'''<section class="hero"><div class="hero-copy"><div class="eyebrow">Find your game</div><h1>Wyre Piddle Table Tennis Club</h1><p>From your first rally to competitive league table tennis, join a friendly club for all ages and abilities in Pershore, Wyre Piddle and Pinvin, Worcestershire.</p><div class="actions">{btn('play.html','Come & play')}{btn('teams.html','Teams & results','ghost')}</div></div><div class="hero-image"><img src="assets/pershore-practice-2024-action.webp" alt="Wyre Piddle club members of different ages playing table tennis at Pershore Leisure Centre" fetchpriority="high"></div></section>
<div class="session-strip"><div class="container"><div class="slot"><b>Sunday sessions</b><small>Pershore Leisure Centre</small></div><div class="slot"><b>{coach_time}</b><small>Coach-led practice</small></div><div class="slot"><b>{social_time}</b><small>Social mix-in</small></div><div class="slot"><b>£{session_fee} / session</b><small>or £{monthly_fee} / month</small></div></div></div>'''
home+=section(sh('Play your way','Whether you are new to the game, returning after a break or ready to compete, there is a place for you.')+'<div class="grid-3">'+card('Come & play','Sunday practice and friendly social table tennis, suitable for players aged around eight and above.','play.html','Plan your first visit','assets/club-practice.jpg','Table tennis practice at the club')+card('Coaching & awards','Build your technique, confidence and skills with structured coaching and the TT Awards Pathway.','coaching.html','Explore coaching',visual=award_visual)+card('League table tennis',f'{team_count_label.capitalize()} in the Worcester Table Tennis League, with fixtures in Wyre Piddle and Pinvin.','teams.html','Teams, fixtures & results','assets/pinvin-match-venue.webp','League table tennis at Pinvin Memorial Hall')+'</div>')
home+=section(f'<div class="sponsor"><div><h3>Our club kit sponsor</h3><p>Thank you to CGI for supporting Wyre Piddle Table Tennis Club.</p>{a("club.html#kit","Club kit information")}</div><div class="sponsor-logo"><img src="assets/cgi-logo.webp" alt="CGI" width="1255" height="584"></div></div>','soft compact')
home+=section(sh('Latest club news','Updates from around the club.',a('news.html','All club news','plain-link'))+'<div class="grid-3">'+''.join(ncard(n) for n in news[:3])+'</div>')
home+=section(f'<div class="feature"><img src="assets/tournament.jpg" alt="Club members together at the annual club tournament" loading="lazy"><div><div class="eyebrow">Since 1981</div><h2>A local club with a proud history</h2><p>Ray Griffiths founded Wyre Piddle Table Tennis Club on 2 November 1981. Today the club brings people together through practice, coaching, league matches and our annual competitions.</p><div class="actions">{btn("history.html","Our story & honours")}</div></div></div>','soft')
page('index.html','Home','Join Wyre Piddle Table Tennis Club in Worcestershire. Sunday coaching and social play in Pershore, plus league matches in Wyre Piddle and Pinvin.',home,share_image='assets/pershore-practice-2024-action.webp',share_alt='Club members playing table tennis at Pershore Leisure Centre')
play=hero('Come & play table tennis','Friendly table tennis for all abilities at Pershore Leisure Centre. New players aged around eight and upwards are welcome.',actions=btn('mailto:'+email,'Contact us before your first visit'))
play+=section(sh('Sunday practice',f'Six tables at Pershore Leisure Centre, every Sunday from {practice_time}.')+f'<div class="grid-2"><article class="card session-card"><div class="card-body"><div class="time">{coach_time}</div><h3>Coach-led practice</h3><p>Develop your table tennis skills through structured practice and coaching, whether you are new to the game or want to improve.</p>{a("coaching.html","Coaching & awards","plain-link")}</div></article><article class="card session-card"><div class="card-body"><div class="time">{social_time}</div><h3>Social mix-in</h3><p>Meet other members, enjoy rallies and play friendly games in a welcoming club environment.</p></div></article></div>')
play+=section(f'<div class="feature"><div><h2>Session fees</h2><div class="grid-2" style="margin-top:22px"><div class="detail"><div class="price">£{session_fee} <small>per session</small></div></div><div class="detail"><div class="price">£{monthly_fee} <small>per month</small></div><p>By standing order</p></div></div><p>Pay by bank transfer, card on the day or cash. Booking is not required, but please contact Chris Gooderham before attending your first session.</p><div class="actions">{btn("mailto:"+email,"Email Chris")}{btn("venues.html","Find the venue","secondary")}</div></div><img src="assets/pershore-practice-2024-hall.webp" alt="Club members playing across the tables at Pershore Leisure Centre"></div>','soft')
play+=section('<div class="prose"><h2>What to expect</h2><p>You should expect a warm welcome and to meet players around your same ability (whatever that might be). We are happy to give tips and coach those who would like it, but equally you can just turn up and play.</p><p>Everyone attending Sunday sessions will be asked to complete the club contact and membership form so we can keep in touch.</p><p>What we ask from you, is that you come and enjoy yourself, abide by our '+a('conduct.html','code of conduct and etiquette')+', and come back the following week (if you want to).</p>'+btn('club.html','Membership & club documents','secondary')+'</div>')
page('play.html','Sunday table tennis in Pershore',f'Sunday table tennis in Pershore, Worcestershire: coached practice {coach_time}, social mix-in {social_time}, £{session_fee} per session or £{monthly_fee} per month.',play)
coaching=hero('Coaching & awards','Learn the basics, improve your technique and celebrate your progress with the Table Tennis Awards Pathway.')
coaching+=section(f'<div class="feature"><div><h2>Coach-led Sunday sessions</h2><p>Our Sunday session from {coach_time} is coach-led. Players work on technique and practise their skills before the mix-in session from {social_time}.</p><p>Sessions are open to players of all abilities from around eight years old upwards.</p><div class="actions">{btn("play.html","Sunday session details")}</div></div><img src="assets/pershore-session-2025.webp" alt="Club members developing their table tennis skills at Pershore Leisure Centre"></div>')
coaching+=section('<div id="awards">'+sh('Table Tennis Awards Pathway','A structured route to build skills and recognise achievements.')+'<div class="ttap-heading"><h3>Pathway awards</h3><p>The club began working towards the Bronze and Silver awards from September 2026.</p></div>'+awards_grid(PATHWAY_AWARDS)+'<div class="ttap-heading ttap-milestones"><h3>Milestone awards</h3><p>Recognise specific table tennis skills as players progress.</p></div>'+awards_grid(MILESTONE_AWARDS,True)+'<div class="actions" style="margin-top:22px">'+btn('https://ttawardspathway.co.uk/','Visit the TT Awards Pathway website')+'</div></div>','soft')
page('coaching.html','Table tennis coaching in Pershore','Table tennis coaching in Pershore for juniors and adults plus the Bronze, Silver, Gold and Platinum Table Tennis Awards Pathway.',coaching)
teamhtml=hero('League teams, fixtures & results',f'{team_count_word.capitalize()} Wyre Piddle {team_noun} competing in the Worcester Table Tennis League for the {season} season.',actions=btn(league+'Tables','League tables')+btn(official,'Worcester TT Leagues','ghost'))
groups=[]
for g in teams:
 rows=[]
 for t in g['teams']:
  div='Best Of 3' if g['division']=='Best of 3' else g['division']
  url=league+'Results/Team?'+urlencode({'divisionName':div,'leagueName':'League '+settings['league_season'],'teamName':t['leagueName']})
  rows.append(f'<tr><td>{esc(t["name"])}</td><td>{esc(t["captain"])}</td><td>{esc(t["night"])}<span class="sub">{a("venues.html#"+("pinvin" if "Pinvin" in t["venue"] else "wyre"),t["venue"])}</span></td><td>{a(url,"Fixtures & results")}</td></tr>')
 groups.append(f'<div class="division"><h2>{esc(g["division"])}</h2><table class="team-table"><thead><tr><th>Team</th><th>Captain</th><th>Home night & venue</th><th>League information</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
teamhtml+=section(''.join(groups)+f'<div class="callout"><h3>Best of 3 format</h3><p>A shorter match format particularly suited to newer and younger players aged 10 and above, finishing earlier than standard league matches.</p></div><p>Fixtures, results and player statistics open on the league website, where results are maintained. The club’s team list reflects its published {season} information.</p><div class="actions" style="margin-top:18px">{btn(league,"Visit Table Tennis 365","secondary")}{btn(official,"Visit Worcester TT Leagues","secondary")}</div>')
page('teams.html','Worcester league teams & results',f'Wyre Piddle Table Tennis Club has {team_count_word} Worcester league {team_noun}. Find team captains, home nights, halls, fixtures and results.',teamhtml)
venues_data=[('pershore','Pershore Leisure Centre','Sunday coaching and practice','King George’s Way, Pershore, Worcestershire, WR10 1QU','52.11163,-2.073149',f'Every Sunday, {practice_time}.'),('wyre','Wyre Piddle Village Hall','League matches','Worcester Road, Wyre Piddle, Pershore, Worcestershire, WR10 2HR','52.125774,-2.054636','Thursday and Friday home matches.'),('pinvin','Pinvin Memorial Hall','League matches','Main Road, Pinvin, Worcestershire, WR10 2ES','52.137892,-2.067019','Tuesday home matches. What3words: stables.bucked.blotchy.')]
vbody=hero('Our venues','Play with us in Pershore, Wyre Piddle and Pinvin.')
venue_photos={
 'pershore':('assets/pershore-practice-2024-hall.webp','Club table tennis at Pershore Leisure Centre'),
 'pinvin':('assets/pinvin-match-venue.webp','League match set-up at Pinvin Memorial Hall')
}
def venue_photo(id):
 if id not in venue_photos:return ''
 src,alt=venue_photos[id]
 return f'<img src="{esc(src)}" alt="{esc(alt)}" loading="lazy" style="width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:4px;margin-top:18px">'
vbody+=section('<div class="grid-3">'+''.join(f'<article class="venue-card" id="{id}"><div class="meta">{esc(kind)}</div><h3>{esc(name)}</h3><address>{esc(addr)}</address><p>{esc(note)}</p>{btn("https://www.google.com/maps/place/"+coords,"Open directions","secondary")}{venue_photo(id)}</article>' for id,name,kind,addr,coords,note in venues_data)+'</div><div class="callout"><h3>Coming for the first time?</h3><p>Our open Sunday practice and coaching takes place at Pershore Leisure Centre. The village halls are used for league fixtures.</p></div>')
page('venues.html','Table tennis venues in Pershore & Pinvin','Table tennis in Pershore, Pinvin and Wyre Piddle. Addresses and maps for Pershore Leisure Centre, Pinvin Memorial Hall and Wyre Piddle Village Hall.',vbody,'club.html')
def doc(url,title,detail):return f'<a class="document" href="{esc(url)}"{chr(32)+"download" if "club-contact-form" in url else ""}><span><b>{esc(title)}</b><small>{esc(detail)}</small></span><span class="download">Open / download</span></a>'
docs=[('documents/tte-joining-2026.pdf','Joining Table Tennis England','Updated 2026 · PDF'),('documents/club-contact-form-2027.pdf','Club contact and membership form','PDF · complete and email to Chris Gooderham'),('documents/code-of-conduct-2027.pdf','Code of conduct and etiquette','Current version · PDF'),('documents/constitution-aug-2026.pdf','Club constitution','August 2026 · PDF'),('documents/safeguarding-july-2026.pdf','Safeguarding policy','July 2026 · PDF')]
cbody=hero('Club information','Everything members need, from joining the club and ordering kit to our safeguarding policy and constitution.')
cbody+=section(f'<div class="grid-2"><div class="prose"><h2 style="margin-top:0">Joining the Club</h2><p>Come along to our Sunday practice at Pershore Leisure Centre. New players should email Chris Gooderham before their first session. There is no membership fee, and players are free to pay and play.</p><h3>For Competitive League Play</h3><p>Players wanting to play in the league need to be Compete members with Table Tennis England. Our updated guide explains how to do that, and then connect your profile to the Worcester league and Wyre Piddle club.</p>'+btn('documents/tte-joining-2026.pdf','Download TTE joining instructions')+f'</div><div class="detail"><h3>Membership & sessions</h3><p>Practice: £{session_fee} per session or £{monthly_fee} per month by standing order.</p><p>Payment by bank transfer, card or cash.</p><p>'+a('play.html','Sunday session information')+'</p><p>'+a('venues.html','Club venues')+'</p><p>'+a('contact.html','Contact the club')+'</p></div></div>')
cbody+=section(f'<div id="kit" class="sponsor"><div><h2>Club kit</h2><p>CGI is our club kit sponsor. Thank you for your support.</p><p>Our existing club clothing order page is available below. Please contact us about the latest kit before ordering.</p><div class="actions" style="margin-top:15px">{btn("https://thebigbadgetheory.co.uk/wyre-piddle-table-tennis-42-c.asp","View club clothing","secondary")}</div></div><div class="sponsor-logo"><img src="assets/cgi-logo.webp" alt="CGI" width="1255" height="584"></div></div>','soft compact')
cbody+=section('<div class="feature"><img src="assets/2026-cgi-club-kit.webp" alt="Club members wearing our new CGI-sponsored red and black tops" loading="lazy"><div><h2>Our new club tops</h2><p>Members wearing their new club kit featuring sponsor CGI.</p>'+a('news-cgi-kit-sponsor.html','Read the club kit news','plain-link')+'</div></div>','compact')
cbody+=section(sh('Policies & documents','Current club documents and membership guidance, available directly from our website.')+'<div class="docs">'+''.join(doc(*d) for d in docs)+'</div><p>To submit your completed club contact form, email '+a('mailto:'+email,email)+'.</p><p>'+a('conduct.html','Read the club code of conduct for players and parents / guardians')+'</p>')
page('club.html','Club membership, kit & policies','Join Wyre Piddle Table Tennis Club, download the TTE membership guide, club constitution, safeguarding policy and contact form. Club kit sponsored by CGI.',cbody)
conduct=hero('Code of conduct','The club is committed to a fun, competitive and respectful environment for everyone.')
conduct+=section('<div class="prose"><h2 style="margin-top:0">For players and parents / guardians</h2><p>Everyone at Wyre Piddle Table Tennis Club is expected to respect others, treat people equally and make the club a welcoming place to play. Bullying is not tolerated, including on social media or by text.</p><h3>Code of conduct</h3><ul><li>Enjoy table tennis, do your best and set a positive example.</li><li>Sign in when entering the hall.</li><li>Respect venues, equipment and other people’s belongings. Keep belongings out of the way.</li><li>Follow coaches’ and officials’ instructions, support teammates and treat opponents courteously.</li><li>Do not use inappropriate language or behave in an unsporting manner.</li></ul><h3>Practice session etiquette</h3><ul><li>Share tables and rotate when other players are waiting: limit singles to 10 minutes and doubles to 15 minutes.</li><li>Invite waiting players to join in. More experienced players should mix in with and encourage newer players.</li><li>Arrive at any time during practice, but be on time for booked coaching or tournaments.</li></ul><h3>Junior players</h3><ul><li>Parents and guardians remain responsible for their children, and must provide current emergency contact details and be available in an emergency.</li><li>A parent, guardian or club official must attend league matches involving club juniors.</li><li>Junior players must not leave the venue without a parent or guardian, or without notifying a club official beforehand and waiting for collection when required.</li></ul><p>Read the complete club code of conduct and etiquette and safeguarding policy below.</p>'+btn('documents/code-of-conduct-2027.pdf','Full code of conduct and etiquette (PDF)')+' '+btn('documents/safeguarding-july-2026.pdf','Safeguarding policy (PDF)','secondary')+'</div>')
page('conduct.html','Code of conduct','Wyre Piddle Table Tennis Club code of conduct and safeguarding information for players and parents or guardians.',conduct,'club.html')
hbody=hero('Our history & honours','Celebrating the people and competitions that have shaped Wyre Piddle Table Tennis Club since 1981.')
hbody+=section(f'<div class="feature" id="founder"><div><div class="eyebrow">2 November 1981</div><h2>Founded by Ray Griffiths</h2><p>Ray Griffiths set up the club in Wyre Piddle on 2 November 1981. Ray sadly passed away in 2023, and the annual Ray Griffiths Memorial Cup honours his contribution to the club.</p><p>Ray and his wife Glenda, who has also sadly passed away, are fondly remembered.</p><p>Today our club brings together players across Wyre Piddle, Pinvin and Pershore, with coaching, social sessions and {team_count_word} league {team_noun}.</p><p>{a("news-remembering-ray-griffiths-2023.html","Read our tribute to Ray","plain-link")}</p></div><figure style="margin:0;text-align:center"><img src="assets/ray-and-glenda-griffiths.webp" alt="Ray Griffiths with his wife Glenda" width="206" height="203" style="width:100%;max-width:240px;min-height:0;height:auto;object-fit:contain;margin-inline:auto"><figcaption style="font-size:.95rem;margin-top:8px">Ray Griffiths with his wife, Glenda.</figcaption></figure></div>')
def honours_card(title,desc,key):
 winners=honours[key]
 if not winners:return f'<article class="honour-card"><h3>{esc(title)}</h3><p>{esc(desc)}</p><p class="empty">Past winners and photographs will be added to the honours archive.</p></article>'
 def honour_photo(path,alt,caption,wide=False):
  image_style=' style="height:auto"' if wide else ''
  img=f'<a href="{esc(path)}"><img src="{esc(path)}" alt="{esc(alt)}" loading="lazy"{image_style}></a>' if path else ''
  return f'<figure>{img}<figcaption>{caption}</figcaption></figure>'
 records=[]
 for w in sorted(winners,key=lambda w:w['year'],reverse=True):
  winner=esc(w['winner'])
  runner=esc(w.get('runner_up',''))
  caption=f'<b>Winner{"s" if " and " in w["winner"] else ""}:</b> {winner}'
  if w.get('photo_includes_runner_up') and runner:
   caption+=f'<br><b>Runner-up:</b> {runner}'
  wide=w.get('wide_photos',False)
  photos=honour_photo(w.get('image'),w.get('alt','Winner photo'),caption,wide)
  if w.get('runner_up_image'):
   photos+=honour_photo(w['runner_up_image'],w.get('runner_up_alt','Runner-up photo'),f'<b>Runners-up:</b> {runner}',wide)
  elif runner and not w.get('photo_includes_runner_up'):
   photos+=f'<figure><figcaption><b>Runner-up:</b> {runner}</figcaption></figure>'
  grid_style=' style="grid-template-columns:1fr"' if wide else ''
  records.append(f'<div class="honour-year"><h4>{esc(w.get("display_year",str(w["year"])))}</h4><div class="winner-grid{" single-photo" if w.get("photo_includes_runner_up") else ""}"{grid_style}>{photos}</div></div>')
 return f'<article class="honour-card"><h3>{esc(title)}</h3><p>{esc(desc)}</p>{"".join(records)}</article>'

hbody+=section('<div id="honours">'+sh('Annual club competitions','Celebrating our champions and runners-up through the years.')+'<div class="grid-2">'+honours_card('Ray Griffiths Memorial Cup','An annual competition in memory of the club’s founder.','ray_griffiths_memorial_cup')+honours_card('Novice Singles','Our annual novice singles competition.','novice_singles')+'</div></div>','soft')
hbody+=section(sh('Club life through the years')+'<div class="grid-2"><article class="card"><img src="assets/practice.jpg" alt="Practice session"><div class="card-body"><h3>Practice sessions</h3></div></article><article class="card"><img src="assets/tournament.jpg" alt="Annual club tournament group photograph"><div class="card-body"><h3>Annual club tournament</h3></div></article></div>')
page('history.html','Club history & honours since 1981','Founded by Ray Griffiths on 2 November 1981. Explore Wyre Piddle Table Tennis Club history, the annual Ray Griffiths Memorial Cup and Novice Singles.',hbody)
nbody=hero('Club news','The latest updates, announcements and achievements from Wyre Piddle Table Tennis Club.')
cats=sorted(set(n['category'] for n in news))
nbody+=section('<div class="filter-row"><label for="news-search">Search news</label><input id="news-search" type="search" placeholder="Search headlines and updates"><label for="news-category">Category</label><select id="news-category"><option value="">All categories</option>'+''.join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in cats)+'</select></div><p class="count" id="news-count" aria-live="polite"></p><div class="grid-3">'+''.join(ncard(n) for n in news)+'</div><p id="news-empty" hidden>No articles match your search.</p>')
page('news.html','Club news','Latest club news, coaching, awards, sponsor updates, league announcements and achievements from Wyre Piddle Table Tennis Club.',nbody)
for old in OUT.glob('news-*.html'):
 if old.name not in {'news-'+n['slug']+'.html' for n in news}:
  old.unlink()
for n in news:
 body=hero(n['title'],n['summary'],news_date_label(n)+' · '+n['category'])
 gallery=n.get('gallery',[])
 pic=f'<img src="{esc(n["image"])}" alt="{esc(n.get("alt",""))}" style="width:100%;border-radius:5px;margin-bottom:25px">' if n.get('image') and not gallery else ''
 if n.get('image_max_width') and pic:
  max_width=int(n['image_max_width'])
  pic=f'<figure style="max-width:{max_width}px;margin:0 0 24px"><img src="{esc(n["image"])}" alt="{esc(n.get("alt",""))}" style="width:100%;height:auto;border-radius:5px"><figcaption style="font-size:.95rem;margin-top:8px">{esc(n.get("image_caption",""))}</figcaption></figure>'
 photos=''
 if gallery:
  gallery_style=' style="grid-template-columns:1fr"' if n.get("wide_gallery") else ''
  anchor_style=' style="height:auto"' if n.get("wide_gallery") else ''
  image_style=' style="height:auto"' if n.get("wide_gallery") else ''
  photos='<h2>Photographs</h2><div class="news-gallery"'+gallery_style+'>'+''.join(
   f'<figure><a href="{esc(g["image"])}"{anchor_style}><img src="{esc(g["image"])}" alt="{esc(g.get("alt",""))}" loading="lazy"{image_style}></a><figcaption>{esc(g["caption"])}</figcaption></figure>' for g in gallery
  )+'</div>'
 links=n.get('links',[])
 if n.get('link') and links: links=[{'url':n['link'],'label':n['linkLabel']}]+links
 more='<div class="actions news-links">'+''.join(btn(l['url'],l['label'],'secondary' if i else '') for i,l in enumerate(links))+'</div>' if links else (btn(n['link'],n['linkLabel']) if n.get('link') else '')
 body+=section('<article class="prose">'+pic+''.join('<p>'+esc(p)+'</p>' for p in n['body'])+photos+more+'<p>'+a('news.html','Back to all club news')+'</p></article>')
 page('news-'+n['slug']+'.html',n['title'],n['summary'],body,'news.html',{'headline':n['title'],'description':n['summary'],**({'datePublished':n['date']} if n['date'] else {})},n.get('image'),n.get('alt'))
contact=hero('Contact us','Interested in joining, returning to table tennis or finding out more? We would love to hear from you.')
contact+=section(f'<div class="grid-2"><div class="contact-box"><h2>Get in touch</h2><p>Contact Chris Gooderham before attending your first practice session.</p><p><a href="mailto:{email}">{email}</a></p>{btn("mailto:"+email,"Send an email")}</div><div class="detail"><h3>Visit us</h3><p>Sunday practice: {practice_time} at Pershore Leisure Centre, King George’s Way, Pershore, WR10 1QU.</p><p>League matches: Wyre Piddle Village Hall and Pinvin Memorial Hall.</p><div class="actions" style="margin-top:15px">{btn("venues.html","Venue details & maps","secondary")}{btn(fb,"Facebook","secondary")}</div></div></div><div class="callout"><h3>Club contact form</h3><p>All players attending Sunday sessions should download and complete the contact and membership form in block capitals, then email it to Chris Gooderham.</p><p>{a("documents/club-contact-form-2027.pdf","Download the contact and membership form (PDF)","button",download=True)}</p></div>')
page('contact.html','Contact & join the club','Contact Wyre Piddle Table Tennis Club for coaching, practice, membership and league table tennis. Email Chris Gooderham before your first session.',contact)
(OUT/'.nojekyll').touch()
if domain:
 (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+domain+'/sitemap.xml\n',encoding='utf-8')
 (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+esc(domain)+'/'+('' if f=='index.html' else f)+'</loc></url>\n' for f in pages)+'</urlset>',encoding='utf-8')
else:
 (OUT/'robots.txt').write_text('User-agent: *\nDisallow: /\n',encoding='utf-8')
print(f'Built {len(pages)} HTML pages.')
