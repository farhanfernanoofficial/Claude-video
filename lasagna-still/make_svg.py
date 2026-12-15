import math, random
random.seed(7)
W,H=1600,900
def wavy(x0,x1,y,amp,freq,phase,n=60):
    pts=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n
        yy=y+amp*math.sin(x*freq+phase)+amp*0.5*math.sin(x*freq*2.3+phase*1.7)
        pts.append((x,yy))
    return pts
def layer_path(x0,x1,ytop,ybot,amp,freq,phase):
    top=wavy(x0,x1,ytop,amp,freq,phase)
    d="M%.1f,%.1f "%top[0]+" ".join("L%.1f,%.1f"%p for p in top[1:])
    d+=" L%.1f,%.1f L%.1f,%.1f Z"%(x1,ybot,x0,ybot)
    return d
# layers: (top y, color-gradient id)
layers=[(470,'gCrust'),(488,'gSauce'),(506,'gPasta'),(517,'gBech'),(527,'gSauce'),(549,'gPasta'),(560,'gBech'),(569,'gSauce'),(594,'gPasta')]
def layer_group(x0,x1,seed):
    out=[]
    for i,(y,g) in enumerate(layers):
        amp=1.2 if g!='gSauce' else 2.2
        out.append('<path d="%s" fill="url(#%s)"/>'%(layer_path(x0,x1,y,625,amp,0.045+0.01*(i%3),seed+i*1.3),g))
        if g=='gSauce':  # meat crumbs
            for _ in range(int((x1-x0)/9)):
                cx=random.uniform(x0,x1); cy=random.uniform(y+4,y+16)
                out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#6e1a0c" opacity="%.2f"/>'%(cx,cy,random.uniform(1.5,3.5),random.uniform(1.2,2.5),random.uniform(.5,.9)))
            for _ in range(int((x1-x0)/25)):
                cx=random.uniform(x0,x1); cy=random.uniform(y+3,y+12)
                out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="1" fill="#ffb199" opacity=".55"/>'%(cx,cy,random.uniform(1,3)))
    return "\n".join(out)

# top face polygon
TF="560,470 980,470 1040,380 620,380"
FF="560,470 980,470 980,620 560,620"
SF="980,470 1040,380 1040,530 980,620"
spots=[]
for _ in range(55):
    # random point in top parallelogram
    u=random.random(); v=random.random()
    x=560+420*u+60*v; y=470-90*v
    r=random.uniform(6,22)
    spots.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="%.2f" filter="url(#soft)"/>'%(x,y,r,r*0.45,random.choice(['#a4561a','#8a3f10','#c26d22','#b35f1c']),random.uniform(.45,.85)))
bubbles=[]
for _ in range(40):
    u=random.random(); v=random.random()
    x=560+420*u+60*v; y=470-90*v
    r=random.uniform(2,6)
    bubbles.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#fff4c2" opacity=".7"/>'%(x,y,r,r*.5))
    bubbles.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="none" stroke="#a8601e" stroke-width="1" opacity=".5"/>'%(x,y+0.6,r,r*.5))
parm=[]
for _ in range(160):
    u=random.random(); v=random.random()
    x=560+420*u+60*v; y=470-90*v
    parm.append('<rect x="%.1f" y="%.1f" width="%.1f" height="1.6" fill="#fffbe8" opacity="%.2f" transform="rotate(%d %.1f %.1f)"/>'%(x,y,random.uniform(2,5),random.uniform(.6,1),random.randint(0,180),x,y))
# drips over front edge
drips=[]
for x,l,w in [(578,30,22),(622,14,10),(668,46,15),(712,20,26),(752,58,12),(800,24,20),(846,72,17),(893,18,24),(935,40,13),(968,26,12)]:
    l=l+random.uniform(-4,6)
    drips.append('<path d="M%d,466 C%d,%d %d,%d %d,%d C%d,%d %d,%d %d,466 Z" fill="url(#gDrip)"/>'%(x-w, x-w*0.8,470+l*0.6, x-w*0.6,470+l, x,470+l, x+w*0.6,470+l, x+w*0.8,470+l*0.6, x+w))
    drips.append('<ellipse cx="%d" cy="%d" rx="%.1f" ry="%.1f" fill="#fff3b0" opacity=".75"/>'%(x-w*0.3,470+l*0.55,w*0.18,l*0.18))
# wood planks
planks=[]
pw=150
for i in range(-2,14):
    x=i*pw
    c=random.choice(['#6b3d1f','#744426','#62371b','#7a4829'])
    planks.append('<rect x="%d" y="0" width="%d" height="%d" fill="%s"/>'%(x,pw,H,c))
    for k in range(9):
        gx=x+random.uniform(8,pw-8)
        d="M%.1f,0 "%gx
        for yy in range(0,H+60,60):
            d+="Q%.1f,%d %.1f,%d "%(gx+random.uniform(-6,6),yy+30,gx+random.uniform(-3,3),yy+60)
        planks.append('<path d="%s" stroke="%s" stroke-width="%.1f" fill="none" opacity="%.2f"/>'%(d,random.choice(['#3e210e','#8e5a36','#4f2b14']),random.uniform(.8,2.5),random.uniform(.25,.55)))
    planks.append('<rect x="%d" y="0" width="3" height="%d" fill="#2a160a" opacity=".8"/>'%(x,H))
steam=[]
for i,(x,h) in enumerate([(690,200),(780,250),(870,190),(955,220)]):
    a=26+i*4
    d="M%d,410 C%d,%d %d,%d %d,%d C%d,%d %d,%d %d,%d C%d,%d %d,%d %d,%d"%(x, x-a,410-h*.15, x-a,410-h*.3, x,410-h*.4, x+a,410-h*.5, x+a,410-h*.65, x,410-h*.75, x-a,410-h*.85, x-a*.6,410-h*.95, x-a*.2,410-h*1.05)
    steam.append('<path d="%s" stroke="#ffffff" stroke-width="%d" fill="none" opacity=".18" stroke-linecap="round" filter="url(#steamBlur)"/>'%(d,22+i*3))
    steam.append('<path d="%s" stroke="#ffffff" stroke-width="7" fill="none" opacity=".16" stroke-linecap="round" filter="url(#blur6)"/>'%d)
sauce_pool=[]
def blob(cx,cy,rx,ry,n=14,j=.28):
    pts=[]
    for k in range(n):
        a=2*math.pi*k/n; r=1+random.uniform(-j,j)
        pts.append((cx+rx*r*math.cos(a),cy+ry*r*math.sin(a)))
    d="M%.1f,%.1f "%((pts[0][0]+pts[-1][0])/2,(pts[0][1]+pts[-1][1])/2)
    for k in range(n):
        p0=pts[k]; p1=pts[(k+1)%n]
        d+="Q%.1f,%.1f %.1f,%.1f "%(p0[0],p0[1],(p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
    return d+"Z"
for cx,cy,rx,ry in [(560,628,70,16),(640,636,90,14),(990,622,60,18),(1060,560,26,40),(900,640,80,12),(520,610,30,10)]:
    sauce_pool.append('<path d="%s" fill="#9a2612"/>'%blob(cx,cy,rx,ry))
    sauce_pool.append('<path d="%s" fill="#b9361c" opacity=".8"/>'%blob(cx-rx*.08,cy-ry*.15,rx*.7,ry*.6))
    sauce_pool.append('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="#ffd0bf" opacity=".35"/>'%(cx-rx*0.3,cy-ry*0.35,rx*0.25,max(2,ry*0.15)))
basil='''<g transform="translate(%d %d) rotate(%d) scale(%.2f)">
<path d="M0,0 C18,-26 58,-28 80,0 C58,24 18,22 0,0 Z" fill="url(#gBasil)"/>
<path d="M2,0 C30,-3 55,-2 78,0" stroke="#9fd38a" stroke-width="1.6" fill="none" opacity=".8"/>
<path d="M20,-1 L30,-12 M36,-1 L48,-14 M52,-1 L62,-11 M24,0 L34,10 M42,0 L52,12" stroke="#9fd38a" stroke-width="1" opacity=".6"/>
<path d="M10,-6 C30,-18 52,-18 66,-8" stroke="#ffffff" stroke-width="2.5" fill="none" opacity=".25"/></g>'''
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<filter id="soft"><feGaussianBlur stdDeviation="2"/></filter>
<filter id="blur6"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="blur14"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="dof"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="steamBlur"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .07 0"/></filter>
<linearGradient id="gCrust" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9741f"/><stop offset=".5" stop-color="#e8a83a"/><stop offset="1" stop-color="#f3cf63"/></linearGradient>
<linearGradient id="gSauce" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c0311a"/><stop offset=".6" stop-color="#9e2412"/><stop offset="1" stop-color="#7c1a0c"/></linearGradient>
<linearGradient id="gPasta" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbe3a0"/><stop offset="1" stop-color="#e9bf62"/></linearGradient>
<linearGradient id="gBech" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#f1e3c4"/></linearGradient>
<linearGradient id="gDrip" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9a43a"/><stop offset=".5" stop-color="#f6cf5c"/><stop offset="1" stop-color="#f9dc7a"/></linearGradient>
<linearGradient id="gTop" x1="0" y1="1" x2=".3" y2="0"><stop offset="0" stop-color="#f4c552"/><stop offset=".5" stop-color="#eaa83a"/><stop offset="1" stop-color="#d98d2a"/></linearGradient>
<radialGradient id="gPool"><stop offset="0" stop-color="#b8301a"/><stop offset=".8" stop-color="#8f2210"/><stop offset="1" stop-color="#8f2210" stop-opacity="0"/></radialGradient>
<linearGradient id="gBasil" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4f9a37"/><stop offset="1" stop-color="#1f5a1a"/></linearGradient>
<radialGradient id="gPlate" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#ffffff"/><stop offset=".7" stop-color="#f1efea"/><stop offset="1" stop-color="#d7d2c8"/></radialGradient>
<radialGradient id="gWell" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#fbfaf7"/><stop offset="1" stop-color="#e4e0d7"/></radialGradient>
<radialGradient id="gLight" cx=".25" cy=".25" r=".9"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".35"/><stop offset=".5" stop-color="#ffb060" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
<linearGradient id="gBack" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c0f07" stop-opacity=".85"/><stop offset=".35" stop-color="#1c0f07" stop-opacity=".25"/><stop offset=".55" stop-color="#1c0f07" stop-opacity="0"/></linearGradient>
<linearGradient id="gWine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3d0610"/><stop offset=".4" stop-color="#7a1022"/><stop offset="1" stop-color="#2a030a"/></linearGradient>
<linearGradient id="gMetal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8d8f94"/><stop offset=".45" stop-color="#f4f5f7"/><stop offset="1" stop-color="#7d8086"/></linearGradient>
<clipPath id="cFront"><polygon points="{FF}"/></clipPath>
<clipPath id="cTop"><polygon points="{TF}"/></clipPath>
</defs>
<!-- table -->
<g>{"".join(planks)}</g>
<rect width="{W}" height="{H}" filter="url(#grain)"/>
<!-- blurred background props -->
<g filter="url(#dof)" opacity=".95">
  <rect x="90" y="40" width="520" height="210" rx="34" fill="#efe9df"/>
  <rect x="112" y="58" width="476" height="168" rx="24" fill="#b5531d"/>
  <g>{''.join('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="%s"/>'%(random.randint(130,570),random.randint(70,215),random.randint(14,40),random.randint(8,20),random.choice(['#e3a23c','#8a3a12','#f2c75a','#a8461a'])) for _ in range(40))}</g>
  <rect x="1150" y="80" width="300" height="60" rx="30" fill="#e7dcc6" opacity=".7"/>
  <circle cx="1420" cy="90" r="30" fill="#c23a1e"/><circle cx="1478" cy="120" r="26" fill="#d6492a"/>
  <ellipse cx="1380" cy="160" rx="40" ry="16" fill="#3d7a2a"/>
</g>
<rect width="{W}" height="{H}" fill="url(#gBack)"/>
<!-- wine glass (left, mid-depth) -->
<g filter="url(#soft)">
  <ellipse cx="250" cy="560" rx="80" ry="22" fill="#000" opacity=".35" filter="url(#blur14)"/>
  <ellipse cx="240" cy="548" rx="62" ry="16" fill="#d8d4cc" opacity=".55"/>
  <rect x="234" y="400" width="12" height="148" fill="#e9e6df" opacity=".55"/>
  <path d="M160,210 C150,320 170,395 240,405 C310,395 330,320 320,210 Z" fill="#ffffff" opacity=".12" stroke="#ffffff" stroke-opacity=".45" stroke-width="3"/>
  <path d="M166,300 C170,360 190,398 240,402 C290,398 310,360 314,300 Z" fill="url(#gWine)" opacity=".95"/>
  <ellipse cx="240" cy="300" rx="74" ry="12" fill="#9b1a30"/>
  <path d="M180,230 C176,290 184,340 200,370" stroke="#fff" stroke-width="7" opacity=".45" fill="none" stroke-linecap="round"/>
  <ellipse cx="240" cy="210" rx="80" ry="14" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="3"/>
</g>
<!-- napkin + fork (right) -->
<g transform="rotate(-6 1350 600)">
  <rect x="1255" y="470" width="210" height="330" rx="10" fill="#000" opacity=".3" filter="url(#blur14)" transform="translate(10 14)"/>
  <rect x="1250" y="460" width="210" height="330" rx="8" fill="#e9e1d2"/>
  <g stroke="#cfc3ae" stroke-width="1" opacity=".6">{''.join('<line x1="1250" y1="%d" x2="1460" y2="%d"/>'%(y,y) for y in range(470,790,8))}</g>
  <rect x="1250" y="560" width="210" height="10" fill="#b9472a" opacity=".85"/><rect x="1250" y="576" width="210" height="4" fill="#b9472a" opacity=".85"/>
  <g transform="translate(1355 0)">
    <rect x="-10" y="470" width="20" height="40" rx="6" fill="#000" opacity=".25" filter="url(#blur6)" transform="translate(8 8)"/>
    <path d="M-30,480 L-30,540 Q-30,575 -9,585 L-7,770 Q0,782 7,770 L9,585 Q30,575 30,540 L30,480 L24,480 L24,540 L14,540 L14,480 L6,480 L6,540 L-6,540 L-6,480 L-14,480 L-14,540 L-24,540 L-24,480 Z" fill="url(#gMetal)" stroke="#6d6f74" stroke-width="1"/>
    <path d="M-3,600 L-2,760" stroke="#fff" stroke-width="3" opacity=".7"/>
  </g>
</g>
<!-- plate -->
<ellipse cx="810" cy="590" rx="460" ry="200" fill="#000" opacity=".45" filter="url(#blur14)"/>
<ellipse cx="800" cy="565" rx="440" ry="190" fill="url(#gPlate)"/>
<ellipse cx="800" cy="565" rx="440" ry="190" fill="none" stroke="#bdb6a8" stroke-width="2"/>
<ellipse cx="800" cy="572" rx="330" ry="138" fill="#d9d3c7"/>
<ellipse cx="800" cy="568" rx="324" ry="134" fill="url(#gWell)"/>
<path d="M420,520 C470,420 640,385 760,380" stroke="#fff" stroke-width="10" fill="none" opacity=".6" stroke-linecap="round" filter="url(#soft)"/>
<!-- sauce on plate -->
<g filter="url(#soft)">{"".join(sauce_pool)}</g>
<!-- block shadow -->
<polygon points="560,630 990,628 1080,560 1060,520 600,560" fill="#3a1a08" opacity=".45" filter="url(#blur6)"/>
<!-- front face -->
<g clip-path="url(#cFront)">
  <rect x="560" y="470" width="420" height="150" fill="#f0c460"/>
  {layer_group(560,980,0.3)}
  <rect x="560" y="470" width="420" height="150" fill="url(#gLight)" opacity=".25"/>
</g>
<!-- side face -->
<g transform="translate(980 0) skewY(-56.31)">
  <g transform="translate(0 0)">
   <clipPath id="cSide"><rect x="0" y="470" width="60" height="150"/></clipPath>
   <g clip-path="url(#cSide)">{layer_group(0,60,2.1)}<rect x="0" y="470" width="60" height="150" fill="#2a1206" opacity=".45"/></g>
  </g>
</g>
<!-- melted cheese cap -->
<path d="M552,474 C600,480 660,468 720,476 C790,484 860,470 930,478 C960,481 978,476 990,470 C1010,450 1030,420 1048,384 C1040,372 1020,374 1000,372 C900,368 760,374 640,370 C622,372 610,376 612,384 C590,420 566,446 552,474 Z" fill="url(#gTop)" opacity="1"/>
<!-- top face -->
<polygon points="{TF}" fill="url(#gTop)"/>
<g clip-path="url(#cTop)">
  {"".join(spots)}
  {"".join(bubbles)}
  <path d="M600,455 C700,430 820,445 960,420" stroke="#fff6c8" stroke-width="10" opacity=".35" fill="none" filter="url(#blur6)"/>
  {"".join(parm)}
</g>
<!-- crusty rim along top edges -->
<polyline points="560,470 980,470 1040,380" fill="none" stroke="#b0601c" stroke-width="5" stroke-linejoin="round" opacity=".8" filter="url(#soft)"/>
<!-- drips -->
<g>{"".join(drips)}</g>
<!-- side cheese drip -->
<path d="M1002,440 C1010,470 1006,520 1012,560 C1016,580 1030,580 1030,560 C1030,520 1026,470 1030,400 Z" fill="url(#gDrip)" opacity=".95"/>
<!-- stretchy cheese pull from front-left corner to plate -->
<path d="M566,500 C540,540 520,580 470,600 C462,604 466,612 474,610 C530,596 556,560 576,512 Z" fill="url(#gDrip)"/>
<path d="M556,520 C540,555 515,585 480,602" stroke="#fff4c0" stroke-width="2.5" fill="none" opacity=".7"/>
<!-- basil -->
{basil%(760,410,-18,1.05)}
{basil%(800,415,38,0.85)}
<!-- glossy highlights on cheese -->
<g fill="#fffbe0" opacity=".8">
  <ellipse cx="690" cy="440" rx="9" ry="3"/><ellipse cx="870" cy="420" rx="12" ry="3.5"/><ellipse cx="940" cy="400" rx="7" ry="2.5"/><ellipse cx="640" cy="460" rx="6" ry="2"/>
</g>
<!-- steam -->
<g>{"".join(steam)}</g>
<!-- warm light + vignette -->
<rect width="{W}" height="{H}" fill="url(#gLight)"/>
</svg>'''
open('cheesy-lasagna.svg','w').write(svg)
print(len(svg))
