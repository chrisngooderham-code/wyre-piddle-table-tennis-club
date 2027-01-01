'use strict';
(() => {
  const OWNER = 'chrisngooderham-code', REPO = 'wyre-piddle-table-tennis-club';
  const API = 'https://api.github.com', BASE = '/repos/'+OWNER+'/'+REPO;
  const SITE = 'https://wyrepiddletabletennisclub.co.uk/';
  const NAMES = {news:'News articles', honours:'Annual competitions', teams:'League teams', settings:'Practice & fees'};
  const COMP = {ray_griffiths_memorial_cup:'Ray Griffiths Memorial Cup', novice_singles:'Novice Singles'};
  const FIXED = new Set(['cgi-kit-sponsor','remembering-ray-griffiths-2023']);
  const FILES = Object.keys(NAMES);
  const $ = id => document.getElementById(id);
  const clone = value => structuredClone(value);
  const enc = new TextEncoder(), dec = new TextDecoder();
  let token = '', head = '', tree = '', data = {}, original = {}, tab = 'news', editing = null;
  let photos = new Map(), assets = [], busy = false, ready = false, user = '';
  function el(tag, attrs={}, ...children) {
    const e = document.createElement(tag);
    for (const [k,v] of Object.entries(attrs)) {
      if (v === undefined || v === null) continue;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2),v);
      else if (k === 'value' || k === 'checked' || k === 'disabled' || k === 'hidden') e[k] = v;
      else e.setAttribute(k,String(v));
    }
    for (const c of children.flat(Infinity)) if (c !== null && c !== undefined) e.append(c instanceof Node ? c : document.createTextNode(String(c)));
    return e;
  }
  const btn = (text,onClick,klass='secondary',disabled=false) => el('button',{type:'button',class:klass,onclick:onClick,disabled},text);
  const status = (message, type='') => { $('status').textContent=message; $('status').className=type; $('status').hidden=!message; };
  function encodeBytes(bytes) {
    let str=''; for(let i=0;i<bytes.length;i+=32768) str+=String.fromCharCode(...bytes.subarray(i,i+32768));
    return btoa(str);
  }
  function decodeFile(content) {return dec.decode(Uint8Array.from(atob(content.replace(/\s/g,'')),c=>c.charCodeAt(0)));}
  async function api(path, method='GET', payload) {
    if (!token) throw new Error('Sign in before continuing.');
    const response = await fetch(API+path,{method,headers:{Authorization:'Bearer '+token,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28',...(payload?{'Content-Type':'application/json'}:{})},body:payload?JSON.stringify(payload):undefined,cache:'no-store',credentials:'omit',redirect:'error'});
    const body = await response.json().catch(()=>({}));
    if (!response.ok) {
      if (response.status===401) throw new Error('GitHub rejected the token. It may have expired. Sign out and use a current token.');
      if (response.status===403 || response.status===404) throw new Error('GitHub denied access. Check that the token is for this repository and has Contents: Read and write.');
      if (response.status===409 || response.status===422) throw new Error('GitHub could not apply the update. The repository may have changed. No conflicting changes will be overwritten.');
      throw new Error('GitHub request failed ('+response.status+'). Please try again.');
    }
    return body;
  }
  async function readReady(){
    try{
      const response=await fetch('deployment-ready.json',{cache:'no-store',credentials:'omit'});
      const info=await response.json();
      ready=response.ok && info.publisher==='github-actions' && /^[a-f0-9]{40}$/.test(info.commit);
    }catch{ready=false;}
    return ready;
  }
  async function load() {
    const ref=await api(BASE+'/git/ref/heads/main');
    head=ref.object.sha;
    const commit=await api(BASE+'/git/commits/'+head);
    tree=commit.tree.sha;
    const [all,...contents]=await Promise.all([api(BASE+'/git/trees/'+tree+'?recursive=1'),...FILES.map(f=>api(BASE+'/contents/content/'+f+'.json?ref='+head))]);
    if(all.truncated) throw new Error('Repository listing was incomplete.');
    assets=all.tree.filter(f=>f.type==='blob' && /^docs\/assets\/[\w.-]+\.(jpe?g|png|webp|gif)$/i.test(f.path)).map(f=>f.path.slice(5)).sort();
    data=Object.fromEntries(FILES.map((f,i)=>[f,JSON.parse(decodeFile(contents[i].content))]));
    original=clone(data); clearPhotos(); editing=null;
  }
  function clearPhotos(){for(const p of photos.values())URL.revokeObjectURL(p.url);photos.clear();}
  function changed(){return FILES.filter(f=>JSON.stringify(data[f])!==JSON.stringify(original[f]));}
  function refreshControls(){
    const count=changed().length;
    $('changes').textContent=count ? count+' section'+(count===1?'':'s')+' changed' : 'No changes';
    $('changes').classList.toggle('dirty',count>0);
    $('review').disabled=busy||!count||!ready; $('discard').disabled=busy||!count;
    $('logout').disabled=busy;
    document.querySelectorAll('nav [data-tab]').forEach(b=>{b.disabled=busy;b.classList.toggle('selected',b.dataset.tab===tab);b.setAttribute('aria-current',b.dataset.tab===tab?'page':'false');});
  }
  function mark(){refreshControls();}
  function setBusy(v){busy=v;refreshControls(); $('publish').disabled=v||!$('consent').checked; $('cancel-review').disabled=v; $('panel').inert=v;}
  async function signIn(e) {
    e.preventDefault(); if(busy)return;
    token=$('token').value.trim(); $('token').value='';
    if(!token){status('Enter a GitHub access token.','error');return;}
    busy=true; $('sign-in').disabled=true; status('Connecting securely to GitHub…');
    try {
      const [account,repo]=await Promise.all([api('/user'),api(BASE)]);
      if(account.login.toLowerCase()!==OWNER.toLowerCase() || !repo.permissions?.push)throw new Error('Please use the club repository owner’s account with write access.');
      user=account.login;
      await load(); await readReady();
      $('account').textContent='Signed in as '+user; $('login').hidden=true; $('workspace').hidden=false; $('logout').hidden=false;
      busy=false; tab='news'; render();
      status(ready?'': 'The editor is ready, but automatic publishing has not been activated. Ask the site owner to choose GitHub Actions in repository Settings → Pages and run the publishing workflow.','');
    } catch(e){token=''; status(e.message,'error');}
    finally{busy=false;$('sign-in').disabled=false;refreshControls();}
  }
  function signOut(){
    if(busy)return;
    if(changed().length&&!confirm('Sign out and discard unpublished changes?'))return;
    token=''; user=''; head=''; tree=''; data={}; original={}; clearPhotos(); editing=null; assets=[];
    $('workspace').hidden=true; $('panel').replaceChildren(); $('review-content').replaceChildren();
    $('logout').hidden=true; $('login').hidden=false; $('token').value=''; status('Signed out.'); $('token').focus();
  }
  function title(title,description,action) {
    return el('div',{class:'section-head'},el('div',{},el('h2',{},title),description?el('p',{},description):null),action||null);
  }
  function field(label,value,set,opts={}) {
    const id='f-'+crypto.randomUUID();
    let input;
    if(opts.options){
      input=el('select',{id});
      for(const option of opts.options) input.append(el('option',{value:option},option));
      if(value&&!opts.options.includes(value))input.append(el('option',{value},value));
      input.value=value||opts.options[0]||'';
    }else if(opts.multiline)input=el('textarea',{id,rows:opts.rows||4,value:value??''});
    else input=el('input',{id,type:opts.type||'text',value:value??'',placeholder:opts.placeholder||'',min:opts.min,max:opts.max,step:opts.step});
    input.addEventListener('input',()=>{set(input.value);mark();});
    return el('div',{class:'field '+(opts.full?'full':'')},el('label',{for:id},label),input,opts.hint?el('small',{},opts.hint):null);
  }
  function check(label,value,set) {
    const input=el('input',{type:'checkbox',checked:!!value,onchange:e=>{set(e.target.checked);mark();}});
    return el('label',{class:'check'},input,label);
  }
  function photoURL(path){return photos.get(path)?.url || (assets.includes(path)?'../'+path:'');}
  function photoPreview(path,alt){
    const url=photoURL(path);
    return el('div',{class:'photo-preview'},url?el('img',{src:url,alt:alt||'Selected photograph'}):null,el('span',{},path?path.replace('assets/',''):'No photograph selected'));
  }
  async function preparePhoto(file) {
    if(!/^image\/(jpeg|png|webp)$/i.test(file.type)||file.size>20*1024*1024) throw new Error('Choose a JPEG, PNG or WebP image under 20 MB.');
    const bitmap=await createImageBitmap(file,{imageOrientation:'from-image'});
    if(!bitmap.width||!bitmap.height){bitmap.close();throw new Error('This photograph could not be opened.');}
    const scale=Math.min(1,1600/Math.max(bitmap.width,bitmap.height)), canvas=document.createElement('canvas');
    canvas.width=Math.max(1,Math.round(bitmap.width*scale)); canvas.height=Math.max(1,Math.round(bitmap.height*scale));
    canvas.getContext('2d').drawImage(bitmap,0,0,canvas.width,canvas.height); bitmap.close();
    const blob=await new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(new Error('Could not prepare the photograph.')),'image/webp',0.88));
    if(blob.type!=='image/webp')throw new Error('This browser cannot optimise WebP photographs. Use an up-to-date Chrome or Edge.');
    const stem=file.name.replace(/\.[^.]+$/,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,55)||'club-photo';
    const path='assets/'+stem+'-'+crypto.randomUUID().slice(0,12)+'.webp';
    photos.set(path,{blob,url:URL.createObjectURL(blob)}); return path;
  }
  function photoField(label,obj,key,altKey,captionKey){
    const frame=el('div',{class:'photo-card full'},el('h3',{},label));
    frame.append(photoPreview(obj[key],obj[altKey]));
    const fileInput=el('input',{type:'file',accept:'image/jpeg,image/png,image/webp','aria-label':'Upload '+label.toLowerCase()});
    fileInput.onchange=async()=>{const file=fileInput.files?.[0];if(!file)return;setBusy(true);fileInput.disabled=true;
      try{obj[key]=await preparePhoto(file);if(!obj[altKey])obj[altKey]='';mark();render();status('Photo prepared. It will be uploaded only when you publish.','ok');}
      catch(e){status(e.message,'error');fileInput.value='';}
      finally{setBusy(false);}
    };
    frame.append(el('label',{},'Upload a new photograph',fileInput));
    const select=el('select',{'aria-label':'Choose existing '+label.toLowerCase()});
    select.append(el('option',{value:''},'Choose an existing club photograph…'));
    for(const path of [...assets,...photos.keys()])select.append(el('option',{value:path},path.slice(7)));
    select.onchange=()=>{if(select.value){obj[key]=select.value;mark();render();}};
    frame.append(select,el('div',{class:'actions'},btn('Remove photograph',()=>{delete obj[key];delete obj[altKey];mark();render();},'danger small',!obj[key])));
    if(obj[key]){frame.append(field('Photo description (alternative text)',obj[altKey]||'',v=>obj[altKey]=v,{hint:'Describe the photograph for visitors who use a screen reader.'}));if(captionKey)frame.append(field('Caption',obj[captionKey]||'',v=>obj[captionKey]=v));}
    return frame;
  }
  function listItem(main,sub,edit,remove,protectedItem=false){
    return el('div',{class:'item'},el('div',{},el('strong',{},main),el('p',{},sub)),el('div',{class:'actions'},btn('Edit',edit,'secondary small'),remove?btn('Remove',remove,'danger small',protectedItem):null));
  }
  function removeItem(arr,obj,what){if(confirm('Remove '+what+' from the draft? It will remain online until you publish.')){arr.splice(arr.indexOf(obj),1);editing=null;mark();render();}}
  function newsDate(n){return n.display_date||n.date||'Undated';}
  function slugify(s){return s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,90).replace(/-$/,'');}
  function newSlug(n){const base=slugify(n.title)||'club-news';let s=base,i=2;while(data.news.some(x=>x!==n&&x.slug===s))s=base+'-'+i++;return s;}
  function today(){const p=new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/London',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());return ['year','month','day'].map(type=>p.find(x=>x.type===type).value).join('-');}
  function renderNews(panel){
    if(!editing){
      panel.append(title('News articles','Add club reports, announcements and photographs.',btn('Add news article',()=>{const n={slug:'',date:today(),category:'Club news',title:'',summary:'',body:[]};data.news.unshift(n);editing=n;mark();render();},'')));
      const list=el('div',{class:'list'});for(const n of [...data.news].sort((a,b)=>(b.date||b.sort_date||'').localeCompare(a.date||a.sort_date||'')))list.append(listItem(n.title||'Untitled article',newsDate(n)+' · '+n.category+(FIXED.has(n.slug)?' · linked from a permanent page':''),()=>{editing=n;render();},()=>removeItem(data.news,n,'this article'),FIXED.has(n.slug)));
      panel.append(list);return;
    }
    const n=editing;
    panel.append(title(n.title||'New article','Changes are saved to the local draft.',btn('Back to articles',()=>{editing=null;render();})));
    const f=el('div',{class:'form-grid'},
      field('Headline',n.title,v=>n.title=v,{full:true}),
      field('Date',n.date,v=>{n.date=v||null;if(v){delete n.display_date;delete n.sort_date;}},{type:'date',hint:'Leave blank only for historic items without an exact date.'}),
      field('Category',n.category,v=>n.category=v,{hint:'E.g. League, Achievements, Club news, Coaching & awards'}),
      field('Display date (optional)',n.display_date||'',v=>{if(v)n.display_date=v;else delete n.display_date;},{hint:'For example: November 2025'}),
      field('Historic sort date (if date is blank)',n.sort_date||'',v=>{if(v)n.sort_date=v;else delete n.sort_date;},{hint:'YYYY or YYYY-MM-DD'}),
      field('Short summary',n.summary,v=>n.summary=v,{multiline:true,rows:2,full:true,hint:'Shown on the news listing and home page.'}),
      field('Article text',(n.body||[]).join('\n\n'),v=>n.body=v.split(/\n\s*\n/).map(x=>x.trim()).filter(Boolean),{multiline:true,rows:8,full:true,hint:'Separate paragraphs with a blank line.'}));
    f.append(photoField('Main photograph',n,'image','alt'));
    if(n.image_caption!==undefined||n.image_max_width!==undefined){f.append(field('Main photograph caption',n.image_caption||'',v=>n.image_caption=v,{full:true}));}
    panel.append(f,el('hr',{class:'divide'}),title('Photo gallery','Optional additional photographs with captions.',btn('Add gallery photograph',()=>{(n.gallery??=[]).push({image:'',alt:'',caption:''});mark();render();},'secondary small')));
    (n.gallery||[]).forEach((g,i)=>{panel.append(el('div',{class:'sub-card'},photoField('Gallery photograph '+(i+1),g,'image','alt','caption'),btn('Remove gallery entry',()=>{n.gallery.splice(i,1);mark();render();},'danger small')));});
    if(n.gallery?.length)panel.append(check('Show gallery photographs at their full width',n.wide_gallery,v=>n.wide_gallery=v));
    panel.append(el('hr',{class:'divide'}),title('Related links','Optional links to results, other pages or club information.',btn('Add link',()=>{(n.links??=[]).push({label:'',url:''});mark();render();},'secondary small')));
    if(n.link!==undefined)panel.append(el('div',{class:'form-grid'},field('Main link label',n.linkLabel||'',v=>n.linkLabel=v),field('Main link address',n.link||'',v=>n.link=v)));
    (n.links||[]).forEach((l,i)=>panel.append(el('div',{class:'sub-card'},el('div',{class:'form-grid'},field('Link label',l.label,v=>l.label=v),field('Link address',l.url,v=>l.url=v)),btn('Remove link',()=>{n.links.splice(i,1);mark();render();},'danger small'))));
    panel.append(el('hr',{class:'divide'}),btn('Back to articles',()=>{editing=null;render();}));
  }
  function renderHonours(panel){
    if(!editing){
      panel.append(title('Annual competitions','Manage the Ray Griffiths Memorial Cup and Novice Singles records.'));
      for(const [key,name] of Object.entries(COMP)){
        const arr=data.honours[key];
        panel.append(el('div',{class:'section-head'},el('h3',{},name),btn('Add year',()=>{const y=new Date().getFullYear();const obj={year:arr.some(x=>x.year===y)?Math.max(...arr.map(x=>x.year))+1:y,winner:'',runner_up:''};arr.push(obj);editing={key,obj};mark();render();},'secondary small')));
        const list=el('div',{class:'list'});for(const obj of [...arr].sort((a,b)=>b.year-a.year))list.append(listItem(String(obj.display_year||obj.year),'Winner(s): '+(obj.winner||'Not entered')+' · Runner-up(s): '+(obj.runner_up||'Not entered'),()=>{editing={key,obj};render();},()=>removeItem(arr,obj,'this year')));
        panel.append(list,el('hr',{class:'divide'}));
      }return;
    }
    const {key,obj}=editing;
    panel.append(title(COMP[key]+' — '+obj.year,'Edit the results and ceremony photographs.',btn('Back to competitions',()=>{editing=null;render();})),
      el('div',{class:'form-grid'},
        field('Year',obj.year,v=>obj.year=Number(v),{type:'number',min:1900,max:2100}),
        field('Display heading (optional)',obj.display_year||'',v=>{if(v)obj.display_year=v;else delete obj.display_year;}),
        field('Winner(s)',obj.winner,v=>obj.winner=v),
        field('Runner-up(s)',obj.runner_up||'',v=>obj.runner_up=v),
        photoField('Winner photograph',obj,'image','alt'),
        photoField('Runner-up photograph',obj,'runner_up_image','runner_up_alt')),
        check('Winner photograph also shows the runner-up',obj.photo_includes_runner_up,v=>obj.photo_includes_runner_up=v),
        check('Use full-width photographs',obj.wide_photos,v=>obj.wide_photos=v),btn('Back to competitions',()=>{editing=null;render();}));
  }
  function renderTeams(panel){
    if(!editing){
      panel.append(title('League teams','Edit the published team details; results continue to link to the league website.'));
      for(const g of data.teams){
        panel.append(el('div',{class:'section-head'},el('h3',{},g.division),btn('Add team',()=>{const obj={name:'',leagueName:'',captain:'',night:'Tuesday',venue:'Pinvin Memorial Hall'};g.teams.push(obj);editing={g,obj};mark();render();},'secondary small')));
        const list=el('div',{class:'list'});for(const obj of g.teams)list.append(listItem(obj.name||'New team',obj.captain+' · '+obj.night+' · '+obj.venue,()=>{editing={g,obj};render();},()=>removeItem(g.teams,obj,'this team')));
        panel.append(list,el('hr',{class:'divide'}));
      }return;
    }
    const {g,obj}=editing;
    panel.append(title(g.division+' team',null,btn('Back to teams',()=>{editing=null;render();})),
      el('div',{class:'form-grid'},field('Team name',obj.name,v=>obj.name=v),field('Exact league website team name',obj.leagueName,v=>obj.leagueName=v,{hint:'Used in the Table Tennis 365 results link.'}),field('Captain',obj.captain,v=>obj.captain=v),
      field('Home night',obj.night,v=>obj.night=v,{options:['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']}),field('Home venue',obj.venue,v=>obj.venue=v,{options:['Pinvin Memorial Hall','Wyre Piddle Village Hall']})),
      btn('Back to teams',()=>{editing=null;render();}));
  }
  function renderSettings(panel){
    const s=data.settings;
    panel.append(title('Practice & fees','Changes update the recurring Sunday session information throughout the site.'),
      el('div',{class:'form-grid'},
        field('Sunday session starts',s.session_start,v=>s.session_start=v,{type:'time'}),
        field('Coaching ends / social mix-in starts',s.coaching_end,v=>s.coaching_end=v,{type:'time'}),
        field('Sunday session ends',s.session_end,v=>s.session_end=v,{type:'time'}),
        field('Fee per session (£)',s.session_fee,v=>s.session_fee=v,{type:'number',min:0,step:'0.01'}),
        field('Monthly fee (£)',s.monthly_fee,v=>s.monthly_fee=v,{type:'number',min:0,step:'0.01'}),
        field('Current league season',s.league_season,v=>s.league_season=v,{hint:'Use the form 2026/27.'})));
  }
  function render(){
    const panel=$('panel');panel.replaceChildren();
    ({news:renderNews,honours:renderHonours,teams:renderTeams,settings:renderSettings}[tab])(panel);
    refreshControls();
  }
  function need(condition,msg){if(!condition)throw new Error(msg);}
  function nonempty(v){return typeof v==='string'&&!!v.trim();}
  function validDate(v){return /^\d{4}-\d{2}-\d{2}$/.test(v||'')&&!Number.isNaN(Date.parse(v))&&new Date(v).toISOString().slice(0,10)===v;}
  function validLink(v){if(!nonempty(v)||v.includes('\\')||/^\s/.test(v))return false;try{const u=new URL(v,SITE);return ['http:','https:'].includes(u.protocol)&&!v.startsWith('//')&&!v.startsWith('/')&&!v.split(/[?#]/)[0].split('/').includes('..');}catch{return false;}}
  function validatePhoto(path,alt,label,requiredAlt=true){if(path){need(assets.includes(path)||photos.has(path),label+': choose a valid club photograph.');if(requiredAlt)need(nonempty(alt),label+': add a photo description.');}}
  function validate(){
    const slugs=new Set();
    for(const n of data.news){
      need(nonempty(n.title)&&nonempty(n.category)&&nonempty(n.summary)&&n.body?.length&&n.body.every(nonempty),'Each news article needs a headline, category, summary and article text.');
      if(!n.slug)n.slug=newSlug(n);
      need(/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(n.slug)&&!slugs.has(n.slug),'Duplicate or invalid news link: '+n.slug);slugs.add(n.slug);
      need(validDate(n.date)||(!n.date&&nonempty(n.display_date)&&(/^\d{4}$/.test(n.sort_date||'')||validDate(n.sort_date))),n.title+': enter a valid date or historic display and sort date.');
      // Preserve existing legacy photos without alt; new/replaced images need alt.
      const old=original.news.find(x=>x.slug===n.slug);
      validatePhoto(n.image,n.alt,n.title,old?.image!==n.image||!!old?.alt);
      if(n.link)need(nonempty(n.linkLabel)&&validLink(n.link),n.title+': invalid main link or label.');
      for(const l of n.links||[])need(nonempty(l.label)&&validLink(l.url),n.title+': invalid related link or label.');
      for(const g of n.gallery||[]){need(nonempty(g.image)&&nonempty(g.caption),n.title+': select a gallery photograph and caption.');validatePhoto(g.image,g.alt,n.title);}
    }
    for(const s of FIXED)need(slugs.has(s),'This article is linked from a permanent club page and must remain.');
    for(const [key,arr] of Object.entries(data.honours)){
      const years=new Set();for(const h of arr){
        need(Number.isInteger(h.year)&&h.year>=1900&&h.year<=2100&&!years.has(h.year),COMP[key]+': enter a unique valid year.');years.add(h.year);
        need(nonempty(h.winner),COMP[key]+': enter the winner(s).');
        validatePhoto(h.image,h.alt,COMP[key]+' winner');validatePhoto(h.runner_up_image,h.runner_up_alt,COMP[key]+' runner-up');
        need(!h.runner_up_image||nonempty(h.runner_up),COMP[key]+': add runner-up names.');
      }
    }
    for(const g of data.teams)for(const t of g.teams)need(['name','leagueName','captain','night','venue'].every(k=>nonempty(t[k])),g.division+': complete all team fields.');
    const s=data.settings,times=[s.session_start,s.coaching_end,s.session_end];
    need(times.every(t=>/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(t))&&times[0]<times[1]&&times[1]<times[2],'Practice times must be valid and in chronological order.');
    need([s.session_fee,s.monthly_fee].every(t=>/^\d{1,4}(?:\.\d{1,2})?$/.test(t)),'Enter valid session and monthly fees.');
    need(/^20\d{2}\/\d{2}$/.test(s.league_season),'Enter the league season as YYYY/YY.');
    mark();
  }
  function previewArticle(n){
    return el('div',{class:'preview-card'},el('p',{class:'muted'},newsDate(n)+' · '+n.category),el('h3',{},n.title),el('p',{},n.summary),n.image&&photoURL(n.image)?el('img',{src:photoURL(n.image),alt:n.alt||''}):null,(n.body||[]).map(p=>el('p',{},p)),(n.gallery||[]).map(g=>el('div',{},photoURL(g.image)?el('img',{src:photoURL(g.image),alt:g.alt||''}):null,el('p',{class:'muted'},g.caption))));
  }
  function buildReview(){
    validate();
    const content=$('review-content');content.replaceChildren();
    if(changed().includes('news')){
      content.append(el('h3',{},'News articles'));
      for(const n of data.news)if(JSON.stringify(n)!==JSON.stringify(original.news.find(o=>o.slug===n.slug)))content.append(previewArticle(n));
      for(const o of original.news)if(!data.news.some(n=>n.slug===o.slug))content.append(el('p',{},'Remove article: '+o.title));
    }
    if(changed().includes('honours')){
      content.append(el('h3',{},'Competition records'));
      for(const [key,arr] of Object.entries(data.honours)){
        for(const h of arr)if(JSON.stringify(h)!==JSON.stringify(original.honours[key].find(o=>o.year===h.year)))content.append(el('div',{class:'preview-card'},el('h3',{},COMP[key]+' — '+(h.display_year||h.year)),el('p',{},'Winner(s): '+h.winner),el('p',{},'Runner-up(s): '+(h.runner_up||'—')),h.image?photoPreview(h.image,h.alt):null,h.runner_up_image?photoPreview(h.runner_up_image,h.runner_up_alt):null));
        for(const h of original.honours[key])if(!arr.some(o=>o.year===h.year))content.append(el('p',{},'Remove '+COMP[key]+' '+h.year));
      }
    }
    if(changed().includes('teams')){
      content.append(el('h3',{},'League teams'));
      for(const g of data.teams)content.append(el('div',{class:'preview-card'},el('h3',{},g.division),g.teams.map(t=>el('p',{},t.name+' — '+t.captain+' · '+t.night+' · '+t.venue))));
    }
    if(changed().includes('settings')){
      const s=data.settings;content.append(el('div',{class:'preview-card'},el('h3',{},'Practice & fees'),el('p',{},'Sunday: '+s.session_start+' – '+s.session_end+'; coaching ends '+s.coaching_end),el('p',{},'£'+s.session_fee+' per session / £'+s.monthly_fee+' per month'),el('p',{},'Season: '+s.league_season)));
    }
    $('consent').checked=false;$('publish').disabled=true;$('review-dialog').showModal();
  }
  async function publish(){
    if(busy||!$('consent').checked)return;
    setBusy(true);status('Validating website changes…');
    try{
      validate(); need(await readReady(),'Automatic publishing is not active yet. No changes have been uploaded.');
      const current=(await api(BASE+'/git/ref/heads/main')).object.sha;
      need(current===head,'The website changed while you were editing. No changes have been uploaded. Copy any draft wording you need, then sign out and back in to load the latest version.');
      const changes=changed();
      const entries=changes.map(name=>({path:'content/'+name+'.json',mode:'100644',type:'blob',content:JSON.stringify(data[name],null,2)+'\n'}));
      const full=JSON.stringify(data);
      for(const [path,p] of photos)if(full.includes(JSON.stringify(path))){
        status('Uploading approved club photographs…');
        const b=await api(BASE+'/git/blobs','POST',{content:encodeBytes(new Uint8Array(await p.blob.arrayBuffer())),encoding:'base64'});
        entries.push({path:'docs/'+path,mode:'100644',type:'blob',sha:b.sha});
      }
      status('Creating the website update…');
      const t=await api(BASE+'/git/trees','POST',{base_tree:tree,tree:entries});
      const c=await api(BASE+'/git/commits','POST',{message:'Website editor: '+changes.map(f=>NAMES[f]).join(', '),tree:t.sha,parents:[head]});
      // No force: GitHub rejects a non-fast-forward update if anyone else published.
      try{await api(BASE+'/git/refs/heads/main','PATCH',{sha:c.sha,force:false});}
      catch(e){
        const actual=await api(BASE+'/git/ref/heads/main').catch(()=>null);
        if(actual?.object?.sha!==c.sha)throw e;
      }
      head=c.sha;tree=t.sha;original=clone(data);
      for(const [path,p] of photos){if(full.includes(JSON.stringify(path)))assets.push(path);URL.revokeObjectURL(p.url);}
      photos.clear();editing=null;$('review-dialog').close();render();
      status('Changes saved to GitHub! The automatic build is now publishing the website. Check the Publishing status link in a few minutes.','ok');
    }catch(e){$('review-dialog').close();status(e.message,'error');}
    finally{setBusy(false);}
  }
  $('login-form').addEventListener('submit',signIn);
  $('logout').onclick=signOut;
  $('discard').onclick=()=>{if(confirm('Discard all unpublished edits?')){data=clone(original);clearPhotos();editing=null;render();status('Draft changes discarded.');}};
  document.querySelectorAll('nav [data-tab]').forEach(b=>b.onclick=()=>{tab=b.dataset.tab;editing=null;render();});
  $('review').onclick=()=>{try{buildReview();}catch(e){status(e.message,'error');}};
  $('cancel-review').onclick=()=>{$('review-dialog').close();};
  $('consent').onchange=()=>{$('publish').disabled=busy||!$('consent').checked;};
  $('publish').onclick=publish;
  $('review-dialog').addEventListener('cancel',e=>{if(busy)e.preventDefault();});
  window.addEventListener('beforeunload',e=>{if(token&&changed().length){e.preventDefault();e.returnValue='';}});
})();
