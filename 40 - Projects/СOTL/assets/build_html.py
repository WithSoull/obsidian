from pathlib import Path
import re, subprocess, html, base64

root=Path(__file__).resolve().parent.parent
css='''
:root{color-scheme:light dark;--bg:#101826;--panel:#1b293d;--text:#e9eff7;--muted:#b7c6da;--accent:#7bd7bb;--line:#42536c}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--text);font:17px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
main{max-width:1000px;margin:auto;padding:24px 20px 80px}h1{font-size:30px;line-height:1.2;margin:12px 0 24px}h2{font-size:24px;margin:32px 0 12px}h3{font-size:21px}h4{font-size:18px}a{color:var(--accent);text-underline-offset:3px;overflow-wrap:anywhere}strong{color:#fff}p{margin:12px 0}li{margin:7px 0}ul,ol{padding-left:26px}img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:10px;background:#101826}figure{margin:18px 0}figcaption{font-size:13px;color:var(--muted)}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;vertical-align:top;border:1px solid var(--line);padding:10px}th{background:#21354b}.table-scroll{overflow-x:auto;margin:20px 0;max-width:100%}table{min-width:720px}blockquote{border-left:3px solid var(--accent);margin:16px 0;padding-left:16px;color:var(--muted)}
details{border:1px solid var(--line);border-radius:13px;margin:14px 0;background:var(--panel);overflow:hidden}summary{padding:15px 16px;font-weight:700;font-size:20px;cursor:pointer;line-height:1.4}details>.section-body{padding:0 16px 20px}details[open]>summary{border-bottom:1px solid var(--line);margin-bottom:12px}.topbar{position:sticky;top:0;z-index:5;background:#101826ed;border-bottom:1px solid var(--line);padding:9px 16px;backdrop-filter:blur(8px);display:flex;gap:12px;overflow:auto;white-space:nowrap;font-size:14px}.topbar a{text-decoration:none;padding:5px 8px;background:#21354b;border-radius:7px}input[type=checkbox]{width:22px;height:22px;vertical-align:middle;margin:0 8px 0 0;accent-color:#7bd7bb}.task-list{list-style:none;padding-left:0}.task-list-item{padding:8px 0;border-bottom:1px solid #42536c66}.kicker{font-size:13px;color:var(--muted);letter-spacing:.05em}button{font:inherit;background:#21354b;border:1px solid var(--line);color:var(--text);border-radius:7px;padding:8px 12px;cursor:pointer}.controls{display:flex;gap:8px;margin:16px 0}
@media(max-width:600px){main{padding:18px 12px 60px}body{font-size:17px}h1{font-size:27px}summary{font-size:19px}details>.section-body{padding:0 12px 16px}.topbar{padding:7px 9px;gap:6px}}@media print{body{background:white;color:black}strong{color:black}details{background:white;break-inside:avoid}a{color:#12624f}.topbar,.controls{display:none}main{max-width:none}}
'''
script='''
document.querySelectorAll('details').forEach(d=>d.addEventListener('toggle',()=>{}));
document.querySelectorAll('.topbar a').forEach(a=>a.addEventListener('click',()=>{const target=document.querySelector(a.getAttribute('href'));if(target?.tagName==='DETAILS')target.open=true;}));
document.querySelectorAll('input[type=checkbox]').forEach((c,i)=>{c.disabled=false;const key='cotl-1530-check-'+i;try{c.checked=localStorage.getItem(key)==='1'}catch{}c.addEventListener('change',()=>{try{localStorage.setItem(key,c.checked?'1':'0')}catch{}})});
document.getElementById('expand')?.addEventListener('click',()=>document.querySelectorAll('details').forEach(d=>d.open=true));
document.getElementById('collapse')?.addEventListener('click',()=>document.querySelectorAll('details').forEach(d=>d.open=false));
'''

def embed(m):
    path=root/m.group(1)
    if path.is_file():
        mime='image/png' if path.suffix=='.png' else 'image/svg+xml'
        return f'src="data:{mime};base64,'+base64.b64encode(path.read_bytes()).decode()+'"'
    return m.group(0)

for stem in ['Complete Strategy Reference','Quick Reference']:
    text=(root/f'{stem}.md').read_text()
    text=re.sub(r'\[\[([^]|]+)\|([^]]+)\]\]',lambda m:f'[{m.group(2)}]({m.group(1).split("/")[-1]}.html)',text)
    # Standard Markdown link destinations with spaces require angle brackets.
    text=re.sub(r'\]\(([^\n)]+\.html)\)',lambda m:'](<'+m.group(1)+'>)',text)
    body=subprocess.run(['pandoc','-f','markdown+task_lists','-t','html5','--wrap=none'],input=text,text=True,capture_output=True,check=True).stdout
    body=re.sub(r'src="([^"]+)"',embed,body)
    body=re.sub(r'(<table\b[^>]*>.*?</table>)',r'<div class="table-scroll">\1</div>',body,flags=re.S)
    # The self-contained PNG is present; SVG links stay optional in the folder.
    nav=''
    if stem=='Quick Reference':
        chunks=re.split(r'(<h2 id="[^"]+">.*?</h2>)',body,flags=re.S)
        new=[chunks[0]];items=[]
        for i in range(1,len(chunks),2):
            heading=chunks[i];content=chunks[i+1];match=re.search(r'id="([^"]+)"',heading);key=match.group(1)
            label=re.sub('<[^>]+>','',heading)
            items.append((key,label))
            new.append(f'<details id="{key}"'+(' open' if i==1 else '')+f'><summary>{label}</summary><div class="section-body">{content}</div></details>')
        body=''.join(new)
        labels=['Сейчас','Divine Inspiration','Sermon Upgrades','Doctrines','Buildings','Combat']
        links=[]
        for wanted in labels:
            found=next(((k,l) for k,l in items if wanted.lower() in l.lower()),None)
            if found:links.append(f'<a href="#{html.escape(found[0])}">{wanted}</a>')
        nav='<nav class="topbar">'+''.join(links)+'</nav>'
        body=body.replace('</h1>','</h1><div class="controls"><button id="expand">Развернуть всё</button><button id="collapse">Свернуть всё</button></div>',1)
    else:
        nav='<nav class="topbar"><a href="Quick%20Reference.html">Шпаргалка</a><a href="#divine-inspiration">Divine Inspiration</a><a href="#weapons-combat">Combat</a></nav>'
        for label in ['Divine Inspiration','Weapons &amp; Combat']:
            match=re.search(r'<h2 id="([^"]+)">[^<]*'+label,body)
            if match:
                old='divine-inspiration' if label=='Divine Inspiration' else 'weapons-combat'
                nav=nav.replace('#'+old,'#'+match.group(1))
    result=f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(stem)} — Cult of the Lamb</title><style>{css}</style></head><body>{nav}<main><div class="kicker">CULT OF THE LAMB · PS5 · 1.5.30 · EXTRA HARD</div>{body}</main><script>{script}</script></body></html>'
    (root/f'{stem}.html').write_text(result)
    print(stem, len(result), 'HTML characters')
