F='/home/user/NomadeHelpBot/reel-studio/fonts/'
O,R,L,T,P,D='#FF6B35','#FF4D5E','#DCF2F0','#12858A','#0B4B55','#06232A'
Y=1236
def s(i,head,vis,glow=68):
    return f'<section style="left:{i*1080}px"><div class="g" style="background:radial-gradient(ellipse 66% 46% at 50% {glow}%,{T} 0%,{P} 45%,rgba(6,35,42,0) 100%)"></div>{head}{vis}</section>'
def h(top,*l):
    return f'<div class="t" style="top:{top}px">'+''.join(f'<div class="{c}" style="font-size:{z}px">{x}</div>' for c,z,x in l)+'</div>'
svg=lambda x,y,w,hh,c,vb=None:f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{w}" height="{hh}" viewBox="{vb or f"0 0 {w} {hh}"}" fill="none">{c}</svg>'
handset='<path d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.500c.6 0 1 .4 1 1 0 1.200.2 2.400.6 3.600.1.300 0 .700-.2 1z" fill="#fff"/>'
ic=lambda bg,inner,z=92:f'<div style="width:{z}px;height:{z}px;border-radius:50%;background:{bg};display:flex;align-items:center;justify-content:center;flex:none"><svg width="{z*.52:.0f}" height="{z*.52:.0f}" viewBox="0 0 24 24" fill="none">{inner}</svg></div>'
out=[]
# 1 cover: missing customer
person='<circle cx="260" cy="150" r="104"/><path d="M50 560c0-150 90-250 210-250s210 100 210 250"/>'
out.append(s(0,h(96,('s',92,'2026 mein aap ka'),('b',150,'customer'),('b',146,'<i>kahan gaya?</i>')),
 svg(280,640,520,570,f'<g stroke="{L}" stroke-width="9" stroke-dasharray="26 20" stroke-linecap="round">{person}</g><text x="260" y="500" text-anchor="middle" font-family="Inter" font-weight="900" font-size="190" fill="{O}">?</text>'),70))
# 2 late call
row=lambda i,a,b:f'<div style="display:flex;align-items:center;gap:30px;padding:28px 40px">{i}<div><div style="font-weight:800;font-size:46px;color:#fff;letter-spacing:-.02em">{a}</div><div style="font-weight:600;font-size:36px;color:{L}">{b}</div></div></div>'
out.append(s(1,h(96,('s',88,'Call agle din ki.'),('b',104,'Woh kisi aur se'),('b',104,'<i>le chuka tha.</i>')),
 f'<div class="card" style="left:110px;top:590px;width:860px">{row(ic(R,handset),"Customer ki call","Kal, jawab nahi diya")}<div style="height:2px;background:rgba(220,242,240,.18);margin:0 40px"></div>{row(ic(T,handset),"Aap ki call","Aaj")}</div><div class="bub" style="left:110px;top:978px">Maine le liya, shukriya.</div>'))
# 3 google
out.append(s(2,h(96,('s',88,'Google par naam dhoonda.'),('b',168,'Kuch nahi'),('b',168,'<i>mila.</i>')),
 f'<div style="position:absolute;left:90px;top:640px;width:900px;height:132px;border-radius:66px;background:#fff;display:flex;align-items:center;gap:28px;padding:0 44px;box-sizing:border-box;box-shadow:0 26px 60px rgba(0,0,0,.4)"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="{T}" stroke-width="2.800" stroke-linecap="round"><circle cx="10.500" cy="10.500" r="7"/><path d="M16 16l5.500 5.500"/></svg><span style="font-weight:700;font-size:50px;color:{D};letter-spacing:-.02em">aap ki dukaan ka naam</span></div>'
 +''.join(f'<div style="position:absolute;left:130px;top:{836+i*108}px;width:820px;height:76px;border-radius:20px;border:4px dashed rgba(220,242,240,{.6-.17*i:.2f});box-sizing:border-box"></div>' for i in range(3))))
# 4 map
pin=lambda x,y,c:f'<g transform="translate({x} {y})"><path d="M0 0C-46-58-62-82-62-116a62 62 0 0 1 124 0C62-82 46-58 0 0z" fill="{c}"/><circle cy="-116" r="24" fill="#fff"/></g>'
roads=''.join(f'<path d="{d}" stroke="{L}" stroke-opacity=".16" stroke-width="{w}"/>' for d,w in[("M-10 120C200 90 260 230 470 200S760 60 920 110",16),("M-10 420C180 380 330 470 520 400S800 330 920 390",16),("M210-10C230 160 150 300 240 580",12),("M640-10C600 180 720 340 660 580",12),("M430-10C440 200 400 380 450 580",8)])
out.append(s(3,h(96,('s',84,'Ad doosre sheher mein chala.'),('b',118,'Wahan delivery'),('b',118,'<i>hi nahi thi.</i>')),
 f'<div class="card" style="left:90px;top:590px;width:900px;height:560px;overflow:hidden"><svg width="900" height="560" viewBox="0 0 900 560" fill="none">{roads}<path d="M250 408C360 440 540 380 655 268" stroke="{L}" stroke-width="7" stroke-dasharray="4 22" stroke-linecap="round"/>{pin(222,410,"#1FB5AE")}{pin(675,250,O)}</svg><div class="lb" style="left:70px;top:440px">Delivery yahan</div><div class="lb" style="left:545px;top:275px;background:{O}">Ad yahan chala</div></div>'))
# 5 one purchase then silence
M='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
cells=''.join(f'<div style="height:152px;border-radius:28px;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;{"background:"+O if i==1 else "border:4px dashed rgba(220,242,240,.38)"}"><span style="font-weight:800;font-size:42px;color:{"#fff" if i==1 else "rgba(220,242,240,.72)"}">{m}</span>{"<span style=font-weight:700;font-size:31px;color:#fff>1 order</span>" if i==1 else ""}</div>' for i,m in enumerate(M))
out.append(s(4,h(96,('s',88,'Ek dafa khareeda.'),('b',116,'Phir kisi ne'),('b',116,'<i>yaad nahi kiya.</i>')),
 f'<div style="position:absolute;left:90px;top:620px;width:900px;display:grid;grid-template-columns:repeat(4,1fr);gap:22px">{cells}</div>'))
# 6 close leaks, then ads
ck='<path d="M5 12.500l4.700 4.700L19.500 7.500" stroke="#fff" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>'
it=['Call usi din','Google par naam','Ad wahin, jahan delivery hai','Purana customer yaad']
out.append(s(5,h(96,('s',88,'2027 mein pehle'),('b',128,'yeh raste'),('b',128,'band karein.')),
 '<div class="card" style="left:90px;top:510px;width:900px;padding:24px 0 16px"><div style="font-weight:700;font-size:40px;color:#FF6B35;padding:0 48px 8px;letter-spacing:-.02em">Yun karein:</div>'+''.join(f'<div style="display:flex;align-items:center;gap:30px;padding:9px 44px">{ic(T,ck,74)}<span style="font-weight:800;font-size:46px;color:#fff;letter-spacing:-.02em">{x}</span></div>' for x in it)+f'</div><div class="t" style="top:1046px"><div class="b" style="font-size:92px"><i>Phir ad chalayein.</i></div></div><div class="t" style="top:1284px;font-weight:700;font-size:34px;color:#DCF2F0;opacity:.85">@sheroz.aims</div>'))
# running line: gets thinner at each leak
w=[24,18,12,7,3];x0=[540,1080+540,2160+540,3240+540,4320+540];ln=''
pts=[540]+[1080*k+540 for k in(1,2,3,4)]+[5400+230]
for k in range(5):ln+=f'<path d="M{pts[k]} {Y}H{pts[k+1]}" stroke="{O}" stroke-width="{w[k]}"/>'
for k in range(1,5):
    d=w[k-1]-w[k];x=pts[k];ln+=f'<path d="M{x-3} {Y}c70 0 96 16 104 66" stroke="{R}" stroke-width="{max(d,9)}" stroke-linecap="round"/><circle cx="{x+102}" cy="{Y+78}" r="19" fill="{R}"/>'
ln+=f'<circle cx="540" cy="{Y}" r="26" fill="{O}"/>'
ln+=f'<path d="M{5630} {Y-1.5}L{5700} {Y-12}H6240V{Y+12}H{5700}L{5630} {Y+1.5}z" fill="{O}"/><path d="M6232 {Y-40}L6310 {Y}L6232 {Y+40}z" fill="{O}"/>'
css=f'''@font-face{{font-family:ISerif;src:url({F}InstrumentSerif-Italic.woff2)}}@font-face{{font-family:Inter;src:url({F}Inter.woff2);font-weight:100 900}}
html,body{{margin:0;width:6480px;height:1350px;overflow:hidden;background:{D};font-family:Inter}}section{{position:absolute;top:0;width:1080px;height:1350px;overflow:hidden}}.g{{position:absolute;inset:0;opacity:.85}}
.t{{position:absolute;width:100%;text-align:center;white-space:nowrap}}.s{{font-family:ISerif;color:{L};line-height:1.1;margin-bottom:8px}}.b{{font-weight:900;color:#fff;letter-spacing:-.045em;word-spacing:.09em;line-height:1.06}}i{{font-style:normal;color:{O}}}
.card{{position:absolute;background:rgba(6,35,42,.86);border:2px solid rgba(220,242,240,.22);border-radius:40px;box-shadow:0 26px 60px rgba(0,0,0,.4);box-sizing:border-box}}
.bub{{position:absolute;background:#fff;color:{D};font-weight:700;font-size:46px;letter-spacing:-.02em;padding:30px 44px;border-radius:40px 40px 40px 10px;box-shadow:0 26px 60px rgba(0,0,0,.4)}}
.lb{{position:absolute;background:#1FB5AE;color:#fff;font-weight:800;font-size:36px;padding:12px 26px;border-radius:18px;white-space:nowrap}}'''
open('c.html','w').write(f'<!doctype html><meta charset="utf-8"><style>{css}</style>{"".join(out)}<svg style="position:absolute;left:0;top:0" width="6480" height="1350" fill="none">{ln}</svg><script>window.seek=()=>{{}}</script>')