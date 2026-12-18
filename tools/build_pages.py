import re,os,html,json
from PIL import Image,ImageDraw,ImageFont
import pathlib
S=str(pathlib.Path(__file__).resolve().parent.parent); F=S+'/tools/fonts/'
DOM='https://jharokhadreams.com'
P=[]
for p in json.load(open(S+'/products.json')):
    prices=[v[3] for v in p['v']]
    P.append(dict(h=p['h'],n=p['n'],img=p['img'],o=str(p['ord'][0]),price=min(prices),multi=len(prices)>1,hook=p['hook']))
assert P, 'no products'
os.makedirs(S+'/og',exist_ok=True); os.makedirs(S+'/products',exist_ok=True)
def font(f,sz,w): 
    ft=ImageFont.truetype(F+f,sz)
    try: ft.set_variation_by_axes([w])
    except Exception: pass
    return ft
DEEP=(43,31,25); INK=(243,235,225); MUTE=(201,184,168)
def wrap(d,txt,ft,width):
    lines=[];cur=''
    for w in txt.split():
        if d.textlength((cur+' '+w).strip(),font=ft)<=width: cur=(cur+' '+w).strip()
        else: lines.append(cur);cur=w
    return lines+[cur]
def og(path,imgfile,title,sub,price):
    W,H=1200,630; c=Image.new('RGB',(W,H),DEEP); d=ImageDraw.Draw(c)
    im=Image.open(imgfile).convert('RGB'); s=H; im=im.resize((s,int(s*im.height/im.width))) if im.width>=im.height else im
    im.thumbnail((10000,H)); 
    if im.height<H: im=im.resize((int(im.width*H/im.height),H))
    x0=W-min(im.width,630); c.paste(im.crop(((im.width-min(im.width,630))//2,0,(im.width-min(im.width,630))//2+min(im.width,630),H)),(x0,0))
    lg=Image.open(S+'/logo-light.png'); lg=lg.resize((260,int(260*lg.height/lg.width)),Image.LANCZOS); c.paste(lg,(50,44),lg)
    ft=font('corm.ttf',62,500); y=190
    for ln in wrap(d,title,ft,x0-110)[:3]: d.text((56,y),ln,font=ft,fill=INK); y+=68
    fs=font('jost.ttf',24,400); y+=14
    for ln in wrap(d,sub,fs,x0-110)[:3]: d.text((56,y),ln,font=fs,fill=MUTE); y+=34
    if price:
        fj=font('jost.ttf',34,500);fr=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',31);x=56
        pre,num=price.split('₹')
        if pre: d.text((x,H-100),pre,font=fj,fill=INK);x+=d.textlength(pre,font=fj)
        d.text((x,H-97),'₹',font=fr,fill=INK);x+=d.textlength('₹',font=fr)+2
        d.text((x,H-100),num,font=fj,fill=INK)
    d.text((56,H-52),'Handmade in Jaipur · Free shipping in India',font=font('jost.ttf',19,400),fill=MUTE)
    c.save(path,'JPEG',quality=84,optimize=True)
inr=lambda n:'₹'+format(n,',').replace(',',',') if n<100000 else str(n)
def inr(n):
    s=str(n); return '₹'+(s[:-3]+','+s[-3:] if len(s)>3 else s)
og(S+'/og/home.jpg',S+'/img/earth-veins-5.webp','Texture art, sculpted by hand','Raised, layered canvases in earth, gold and indigo. Ready to hang.',None)
E=html.escape
for p in P:
    pr=('From ' if p['multi'] else '')+inr(p['price'])
    og(f"{S}/og/{p['h']}.jpg",f"{S}/img/{p['img']}-{p['o']}.webp",p['n'],p['hook'],pr)
    url=f"{DOM}/products/{p['h']}"
    desc=f"{p['hook']} {pr}. Handmade textured canvas from Jaipur, free shipping across India."
    open(f"{S}/products/{p['h']}.html",'w').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(p['n'])} | Jharokha Dreams</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="product"><meta property="og:site_name" content="Jharokha Dreams">
<meta property="og:title" content="{E(p['n'])} | Jharokha Dreams"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{DOM}/og/{p['h']}.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="product:price:amount" content="{p['price']}"><meta property="product:price:currency" content="INR">
<meta name="twitter:card" content="summary_large_image">
<script>location.replace('/#{p['h']}')</script>
<style>body{{font:17px/1.6 Georgia,serif;max-width:640px;margin:40px auto;padding:0 20px;color:#241a15;background:#f6f2ec}}img{{max-width:100%}}a{{color:#27457a}}</style>
</head><body><h1>{E(p['n'])}</h1><p>{E(p['hook'])}</p><p><b>{pr}</b></p>
<img src="/img/{p['img']}-{p['o']}-s.webp" alt="{E(p['n'])}"><p><a href="/#{p['h']}">View {E(p['n'])}</a></p></body></html>''')
# old Shopify URL map for 404 page
M={'/collections/all':'shop','/collections/frontpage':'shop','/collections/luxe-collection':'shop','/collections':'shop','/pages/about-us':'about','/pages/contact':'contact','/pages/contact-information':'contact','/policies/refund-policy':'refund-policy','/policies/shipping-policy':'shipping-policy','/policies/privacy-policy':'privacy-policy','/policies/terms-of-service':'terms-of-service','/policies/contact-information':'contact','/blogs/news':'','/cart':'','/search':'shop','/account':'','/account/login':''}
open(S+'/404.html','w').write('''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | Jharokha Dreams</title><meta name="robots" content="noindex"><link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script>(function(){var M=%s,p=location.pathname.replace(/\\.html$/,'').replace(/\\/+$/,'').toLowerCase(),m=p.match(/^\\/(?:collections\\/[^\\/]+\\/)?products\\/([^\\/?#]+)/);
if(m){location.replace('/products/'+m[1]);return}if(p in M){location.replace('/'+(M[p]?'#'+M[p]:''));return}
if(/^\\/collections\\//.test(p)){location.replace('/#shop')}})()</script>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#2b1f19;color:#f3ebe1;font:17px/1.6 Jost,Arial,sans-serif;text-align:center;padding:24px}h1{font:500 44px/1.1 Georgia,serif;margin:0 0 12px}a{display:inline-block;margin-top:20px;background:#f3ebe1;color:#2b1f19;padding:14px 28px;border-radius:999px;text-decoration:none}</style>
</head><body><div><h1>This window is closed</h1><p>The page you were looking for has moved or no longer exists.</p><a href="/#shop">Browse the collection</a></div></body></html>''' % json.dumps(M))
open(S+'/CNAME','w').write('jharokhadreams.com\n')
open(S+'/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {DOM}/sitemap.xml\n')
open(S+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc></url>\n' for u in [DOM+'/']+[f"{DOM}/products/{p['h']}" for p in P])+'</urlset>\n')
print('ok',[p['h'] for p in P])
