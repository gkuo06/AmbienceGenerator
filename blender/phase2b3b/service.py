"""Porcelain profiles, illustrated reading copies, pastries and individual place settings."""
import struct
from workshop import *
from preflight import read
import workshop as w

def viennoiserie():
    # The checked source is a single glTF 2.0 mesh, in metres and Y up.
    doc=read(SRC/'croissant_2k.gltf')
    raw=(SRC/'croissant.bin').read_bytes()
    def buffer(i):
        a=doc['accessors'][i]
        b=doc['bufferViews'][a['bufferView']]
        fmt={'VEC3':'fff','VEC2':'ff','SCALAR':'H'}[a['type']]
        start=b.get('byteOffset',0)+a.get('byteOffset',0)
        return list(struct.iter_unpack('<'+fmt,raw[start:start+a['count']*struct.calcsize('<'+fmt)]))
    v=buffer(0);uv=buffer(2)
    ii=[t[0] for t in buffer(3)]
    q=Piece('Croissant / Poly Haven')
    base=min(y for x,y,z in v)
    q.verts=[(x,-z,y-base) for x,y,z in v]
    q.uv=[(u,1-v) for u,v in uv]
    q.faces=[ii[j:j+3] for j in range(0,len(ii),3)]
    q.indices=[0]*len(q.faces);q.smooth=[True]*len(q.faces)
    m=mat('Croissant / Poly Haven',(.5,.2,.03))
    n,link,p=tree(m)
    diffuse=photo(m,'textures/croissant_diff_2k.jpg',(-745,370))
    norm=photo(m,'textures/croissant_nor_gl_2k.jpg',(-745,-300),True)
    arm=photo(m,'textures/croissant_arm_2k.jpg',(-745,37),True)
    normal=node(n,'NormalMap',-365,-325)
    mask=node(n,'SeparateColor',-365,35)
    link(norm.outputs[0],normal.inputs['Color']);link(normal.outputs[0],p.inputs['Normal'])
    link(arm.outputs[0],mask.inputs[0]);link(mask.outputs[1],p.inputs['Roughness'])
    link(diffuse.outputs[0],p.inputs[0])
    q.mats.append(m)
    return q.mesh()

def serve(x,y,z,a=0,fruit=False,size=1):
    T=at(x,y,z,a)@scale(size)
    q=Piece('Pâtisserie / '+('currants' if fruit else 'butter'))
    q.turn(w.chin,[(0,0),(.074,0),(.079,.005),(.118,.010),(.135,.022),(.135,.025),(.13,.026),(.105,.015),(.087,.013),(0,.013)],n=64)
    q.ring(w.brass,0,0,.025,.131,.0011,n=64)
    if fruit:
        q.turn(crust,[(0,.013),(.071,.013),(.082,.037),(.079,.048),(.072,.046),(.063,.033),(0,.031)])
        q.turn(custard,[(.076,.038),(.055,.044),(0,.045)])
        for i in range(39):
            t=i*2.4;r=.065*sqrt(i/39)
            q.bead(currant if i%3 else berry,(r*cos(t),r*sin(t),.055-r*.071),.010,.01,.011,n=10)
        for i in range(36):
            t=i*TAU/36
            q.bead(crust,(.079*cos(t),.079*sin(t),.033),.005,.006,.016,n=8)
    else:
        place('Croissant',brioche,T@at(z=.013),'05  Service')
        for i in range(18):
            a=rand(.1,2.9);r=rand(.066,.094)
            q.bead(crust,(r*cos(a),r*sin(a),.014),rand(.0006,.0022),n=6)
    q.finish('05  Service',T)

def beverage(x,y,z,angle=0,foam=True,factor=1):
    q=Piece('Cappuccino' if foam else 'Café noir')
    T=at(x,y,z,angle)@scale(factor)
    q.turn(w.cream,[(0,0),(.041,0),(.044,.003),(.046,.006),(.069,.008),(.096,.013),(.106,.019),(.106,.023),(.104,.024),(.092,.020),(.065,.015),(.05,.014),(0,.014)],n=72)
    q.ring(w.brass,0,0,.0235,.103,.00086,n=72)
    q.turn(w.chin,[(0,.014),(.032,.014),(.035,.016),(.035,.023),(.036,.027),(.046,.034),(.055,.046),(.06,.061),(.064,.086),(.065,.119),(.066,.137),(.065,.141),(.063,.142),(.061,.14),(.06,.114),(.059,.089),(.055,.063),(.041,.042),(.03,.033),(0,.033)],n=88)
    q.ring(w.brass,0,0,.139,.06548,.00087,88)
    q.ring(w.brass,0,0,.020,.0352,.00071)
    q.sweep(w.chin,[(.061+.044*sin(pi*t)**.73-.012*t,.0,.121-.067*ease(t)+.004*sin(TAU*t)) for t in [i/36 for i in range(37)]],[.009+.004*(abs(i/18-1)**5) for i in range(37)],18)
    z0=.133
    q.turn(crema,[(.0609,z0+.001),(.057,z0),(.053,z0),(0,z0-.0005)],n=76)
    q.turn(latte if foam else roasted,[(.055 if foam else .052,z0+.00006),(.04,z0+.0002),(0,z0+.00032)],n=72)
    if foam:
        for j in range(6):
            y0=-.025+.008*j
            arc=.039-.0041*j
            for s in (-1,1):
                def leaf(u,v):
                    t=(u-.5)*pi
                    return (s*(.001+arc*(.49+.49*sin(t))),y0+.021*(.5+.5*sin(t))**2-.0047*cos(t)*(1.5-v*2),z0+.00039)
                q.patch(milk,18,2,leaf,flip=s<0)
        q.sweep(milk,[(.00046*sin(9*t),-.043+t*.079,z0+.0003) for t in [i/16 for i in range(17)]],[.00015+i*.00015 for i in range(17)],8)
    for i in range(53):
        t=rand(-pi,pi);r=rand(.0545,.0589)
        q.bead(latte if i%4 else roasted,(r*cos(t),r*sin(t),z0+.00025),rand(.00032,.00121),n=6)
    q.finish('05  Service',T)

def book(x,y,z,a=0,closed=False,size=1):
    T=at(x,y,z,a)@scale(size)
    q=Piece('Les heures de givre / '+('bound' if closed else 'chapter VIII'))
    if closed:
        for h in [.003,.048]:
            q.slab(binding,(0,0,h),.224,.307,.006,.002)
        q.slab(w.pages,(0,0,.0255),.212,.296,.039,.0025)
        q.slab(binding,(-.108,0,.026),.014,.308,.05,.006)
        q.patch(w.cover,1,1,lambda u,v:((u-.5)*.206,(v-.5)*.292,.05116),lambda u,v:(u,v))
        for h in [-.126,-.12,.12,.126]:q.slab(w.brass,(-.108,h,.026),.0147,.002,.051,.0006,n=1)
        q.slab(w.brass,(-.089,0,.0512),.001,.289,.0003,.0001,n=1)
    else:
        q.slab(binding,(0,0,.0045),.438,.30,.009,.003)
        q.sweep(binding,[(-.008,-.152,.011),(0,-.152,.004),(.008,-.152,.011)],.003)
        for sign in (-1,1):
            q.slab(w.pages,(sign*.104,0,.018),.206,.285,.018,.003)
            # A few separate leaf edges catch the low firelight below the upper spread.
            for k in range(6):
                def paper(t,u):
                    y=(u-.5)*.285
                    h=.026+k*.00196+(.012+.0031*k)*sin(pi*t)**.8*(1.52-.99*t)+.0015*sin(u*pi+t*8)
                    xx=.001+(.207-k*.0011)*t+.003*sin(u*pi)*t
                    return (sign*xx,y,h)
                q.patch(w.printed if k==5 else w.pages,30,8,paper,lambda t,u:((1+sign*t)*.5,u),flip=sign<0)
        q.sweep(ribbon,[(.002,-.162,.006),(.002,-.148,.026),(.002,-.128,.038),(.001,.14,.037)],.004,6,flat=.22)
    q.finish('05  Service',T)
def pencil(x,y,z,a):
    q=Piece('Hexagonal graphite')
    q.rod(paint,(-.079,0,.005),(.069,0,.005),.005,n=6)
    q.rod(w.brass,(-.081,0,.005),(-.073,0,.005),.0051,n=12)
    q.rod(w.pages,(.069,0,.005),(.083,0,.005),.005,.0009,n=6)
    q.rod(w.ink,(.081,0,.005),(.085,0,.005),.0012,.00015,n=8)
    q.finish('05  Service',at(x,y,z,a))
def spectacles(x,y,z,a):
    q=Piece('Panto / tortoise and brass')
    for s in [-1,1]:
        circle=[(s*.035+.029*cos(t),.024*sin(t),.006+.0025*sin(t)) for t in [i*TAU/42 for i in range(42)]]
        q.sweep(w.ink,circle,.00196,10,wrap=True)
        q.patch(lens,40,5,lambda u,t:(s*.035+.028*cos(TAU*u)*t,.024*sin(TAU*u)*t,.006+.0025*sin(TAU*u)*t-.002*(1-t*t)),flip=True)
        q.sweep(w.brass,[(s*.062,.01,.007),(s*.065,.018,.013),(-s*.034,.01,.016+s*.003),(-s*.061,-.014,.016+s*.003)],.00106,8)
        q.bead(w.brass,(s*.063,.01,.007),.003,n=8)
    q.sweep(w.brass,[(-.009,.011,.008),(0,.014,.011),(.009,.011,.008)],.0017,10)
    q.finish('05  Service',at(x,y,z-.00195,a))
def notebook(x,y,z,a):
    q=Piece('Pocket journal')
    q.slab(ribbon,(0,0,.012),.167,.231,.024,.005)
    q.slab(w.pages,(.003,0,.012),.164,.226,.016,.003)
    q.slab(w.ink,(.055,0,.0245),.007,.232,.001,.0003)
    for u in range(17):q.bead(w.pages,(-.076,u*.012-.097,.024),.00083,n=6)
    q.finish('05  Service',at(x,y,z,a))
    pencil(x+.124*cos(a),y+.124*sin(a),z,a+1.53)

def fixtures():
    # Existing lamp lights, emitters and shade pivots are untouched.
    for x,y,z,h in [(t-.205,6.16,4.1,.61) for t in (2.75,-.95,-4.65)]+[(-5.167,-4.19,.8,.45)]:
        q=Piece('Library brasswork')
        q.turn(w.brass,[(.14,0),(.143,.004),(.143,.019),(.139,.027),(.136,.042),(.127,.052),(.102,.06),(.063,.061)])
        for level,r in [(.065,.066),(.079,.052),(.089,.041),(.1,.03),(h-.101,.024),(h-.086,.022)]:
            q.ring(w.brass,0,0,level,r,.005)
        for side in (-1,1):
            q.sweep(w.brass,[(0,0,h-.08),(.138*side,0,h-.08),(.181*side,.011,h-.068),(.202*side,.046,h-.029),(.202*side,.06,h+.04)],.0084)
            q.sweep(w.brass,[(side*.194,.06+.115*cos(t),h+.115*sin(t)) for t in [j*pi/28 for j in range(29)]],.0032,10)
            q.bead(w.brass,(side*.211,.06,h+.04),.012,n=20)
        for j in (-1,1):q.rod(w.brass,(-.194,.06+.114*j,h),(.194,.06+.114*j,h),.0032,n=10)
        q.finish('05  Service',at(x,y,z))
def patisserie(x,y,z):
    # A glass bell on a turned foot, pastry on a raised plate.
    q=Piece('Comptoir / bell jar')
    q.turn(w.brass,[(0,0),(.097,0),(.098,.01),(.081,.016),(.039,.026),(.025,.04),(.017,.067),(.017,.124),(.022,.135),(.056,.158),(.112,.17),(.151,.181),(.156,.196),(.153,.2),(.146,.2),(.144,.193),(0,.193)],n=60)
    glass=mat('Bell glass',(.93,.976,.958),.047)
    n,link,b=tree(glass)
    b.inputs['Transmission Weight'].default_value=1
    transparent=node(n,'BsdfTransparent',-52,-520)
    mix=node(n,'MixShader',300,145)
    mix.inputs[0].default_value=.39
    link(transparent.outputs[0],mix.inputs[1]);link(b.outputs[0],mix.inputs[2])
    link(mix.outputs[0],n['Material Output'].inputs[0])
    n['Material Output'].location=(563,145)
    section=[(.143,.193),(.143,.196),(.14,.199),(.14,.318)]
    section.extend([(.14*cos(pi*k/36),.318+.11*sin(pi*k/36)) for k in range(1,19)])
    q.turn(glass,section+[(max(.0001,r-.0024),h-.002*min(1,abs(h-.193)*40)) for r,h in reversed(section)],n=60)
    q.turn(w.brass,[(.02,.425),(.022,.43),(.011,.443),(.012,.45),(.022,.454),(.021,.463),(0,.465)])
    q.finish('05  Service',at(x,y,z))
    serve(x,y,z+.193,.45,size=.922)
def build():
    global brioche,milk,latte,crema,roasted,paint,binding,ribbon,lens,crust,custard,currant,berry
    brioche=viennoiserie()
    milk=grain('Microfoam',(.96,.854,.69),.43,1212)
    latte=grain('Steamed milk',(.577,.257,.084),.35,103)
    crema=grain('Crema',(.405,.137,.027),.39,472)
    roasted=mat('Ristretto',(.041,.012,.004),.182)
    paint=mat('Lacquer / ochre',(.681,.26,.023),.3)
    binding=grain('Botanical bookcloth',(.022,.072,.043),.48,470)
    ribbon=grain('Venetian red',(.245,.036,.015),.62,290)
    lens=mat('Crown glass',(.96,.94,.9),.073)
    tree(lens)[2].inputs['Transmission Weight'].default_value=1
    crust=grain('Sablé',(.732,.24,.041),.46,210,.0023,.72)
    custard=mat('Pâtissière',(.882,.575,.218),.33)
    currant=mat('Blackcurrant',(.042,.008,.011),.24)
    berry=mat('Groseille',(.414,.016,.014),.29)
    fixtures()
    # Left entrance, breakfast on the right, and two quieter tables toward the hearth.
    book(-2.345,-2.937,.8,-.146)
    beverage(-1.199,-2.985,.8,-.67)
    beverage(-2.49,-2.564,.8,2.9,False,.91)
    serve(-1.12,-2.583,.8,.42,size=.91)
    beverage(1.426,-2.99,.8,2.9)
    serve(1.862,-2.934,.8,-.33)
    serve(2.84,-2.677,.8,.1,True,.86)
    beverage(2.458,-2.55,.8,.94,False,.82)
    beverage(-2.421,.677,.8,3,True,.95)
    notebook(-1.124,.328,.8,-.24)
    beverage(-1.338,.304,.8,2.47,False)
    book(2.744,.249,.8,-.14,True,.78)
    beverage(1.479,.37,.8,-1.47,True,.91)
    beverage(2.556,.703,.8,.15)
    beverage(-4.369,-4.437,.8,.114)
    book(-4.797,-4.45,.8,-.092)
    spectacles(-4.709,-4.172,.8,-.1)
    # The coffee surface centre stays at (-.23,4.15,.688) under Camera D.
    beverage(-.23,4.15,.555,-1.27)
    book(.155,4.132,.555,-.161,True,1.02)
    spectacles(.113,3.875,.555,-.16)
    for i,x in enumerate((2.75,-.95,-4.65)):
        beverage(x+.35,5.837,4.1,-.9,i!=1)
        if i==0:
            book(x+.088,6.076,4.1,pi/2-.069,False,.89)
            spectacles(x+.074,6.335,4.1,-.173)
            pencil(x+.265,6.128,4.1,1.48)
            beverage(x-.435,5.959,4.1,pi,False,.86)
        if i==1:
            notebook(x+.192,6.14,4.1,1.34)
            serve(x-.235,5.789,4.1,0,True,.84)
        if i==2:
            book(x+.085,6.154,4.1,-.18,True,.77)
            beverage(x-.42,5.88,4.1,2.9)
    beverage(-5.02,-1.7,1.145,-.4)
    patisserie(-4.98,.547,1.145)
    serve(-4.95,.11,1.145,1.2,True,.84)
