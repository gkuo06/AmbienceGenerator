"""A small library of bound editions shared across the ten fitted bookcases."""
from workshop import *
import workshop as w, flora

def volume(index,m,edge):
    # Unit binding is 6 x 24 x 33 cm. Hinge and raised bands follow the convex spine.
    q=Piece('Binding %02d'%index)
    for s in (-1,1):
        q.slab(m,(.0277*s,.119,.165),.0046,.238,.33,.0016,n=2,grain=2)
    q.slab(edge,(0,.119,.165),.051,.222,.314,.0018,n=2)
    def leaf(u,v,extra=0):
        return ((u-.5)*.060,-.0102+.0109*(2*u-1)**2-extra,v*.33)
    q.patch(m,10,2,leaf)
    q.patch(w.gilt,8,1,lambda u,v:leaf(.038+.924*u,.524+.246*v,.00072),
            lambda u,v:((index%4+u)/4,(index%24//4+v)/6))
    for v in ([.08,.13,.36,.88,.915] if index%4==0 else [.095,.871,.921] if index%4==1 else [.084,.89]):
        q.patch(w.brass if index%3 else m,10,4,lambda x,y:leaf(x,v+y*.012,.00025+.0017*sin(pi*y)))
    if index%3==2:
        for t in (.465,.474,.783,.792):
            q.patch(w.brass,8,1,lambda u,v:leaf(.093+.814*u,t+.0027*v,.0008))
        for t in (.093,.89):
            q.patch(w.brass,1,1,lambda u,v:leaf(t+.016*u,.465+.328*v,.0008))
    for v in [0,1]:
        q.patch(m,10,1,lambda u,t:(leaf(u,v)[0],blend(leaf(u,v)[1],.007,t),v*.33),flip=v==0)
    if index%3!=1:
        q.bead(w.brass,(0,-.0104,.079),.005,.0014,.008,n=8)
    for v in range(index%4):
        x=-.02+v*.007
        q.slab(w.pages,(x,.2301,.165),.0009,.0006,.292,.0002,n=1)
    return q.mesh()

def globe():
    obj=Piece('Brass meridian / atlas')
    obj.turn(w.wal,[(0,0),(.095,0),(.101,.007),(.098,.018),(.077,.025),(.037,.029),(.022,.043),(.018,.067),(.014,.081),(0,.084)])
    obj.ring(w.brass,0,0,.021,.085,.003)
    T=at(0,0,.215)@axis(-.32,'Y')
    r=.128
    sea=grain('Atlas / tea wash',(.405,.214,.072),.44,91)
    land=grain('Atlas / verdigris',(.061,.103,.066),.52,71)
    obj.bead(sea,(0,0,0),r,T=T,n=72)
    for j in range(-3,4):
        a=j*pi/8
        obj.ring(w.brass,0,0,r*sin(a),r*cos(a),.00066,60,T)
    for j in range(8):
        obj.ring(w.bronze,0,0,0,r,.00048,64,T@axis(j*pi/8)@axis(pi/2,'X'))
    # Curved printed islands on a deliberately fictional nineteenth-century chart.
    for i,(a,b,d,e) in enumerate([(-1.6,.47,.54,.42),(-1.33,-.12,.23,.51),(-.31,.54,.5,.24),(-.13,.1,.22,.38),(-2.84,.14,.48,.52),(.93,-.42,.81,.27),(-1.8,-.84,.21,.13)]):
        def coast(u,v):
            t=TAU*u
            f=(.87+.07*cos(t*7+i)+.1*sin(t*12)+.061*cos(23*t))*max(.0001,v)
            az=a+f*cos(t)*d
            h=b+f*sin(t)*e
            return tuple(.1284*q for q in (cos(az)*cos(h),sin(az)*cos(h),sin(h)))
        obj.patch(land,74,12,coast,flip=True,T=T)
    obj.ring(w.brass,0,0,.215,.145,.0054,84,axis(pi/2,'X')@at(0,.215,-.215))
    obj.rod(w.brass,(0,0,-.156),(0,0,.157),.0045,T=T)
    for s in [-1,1]:obj.bead(w.brass,(0,0,.148*s),.011,T=T)
    return obj.mesh()

def framed(i):
    q=Piece('Cabinet print '+str(i))
    m=bpy.data.materials['Landscape '+str(i)]
    q.slab(w.wal,(0,0,.154),.392,.039,.308)
    for j in (-1,1):
        q.slab(w.brass,(0,-.025,.154+j*.141),.384,.017,.016)
        q.slab(w.brass,(j*.183,-.025,.154),.018,.017,.286,grain=2)
        q.slab(w.wal,(j*.14,.045,.009),.037,.104,.018)
    q.slab(w.pages,(0,-.021,.154),.35,.004,.266)
    q.patch(m,1,1,lambda u,v:(.311*(u-.5),-.024,.04+.229*v),lambda u,v:(u,v))
    return q.mesh()

def sculpture():
    q=Piece('Bronze / le cygne')
    q.slab(w.wal,(0,0,.015),.28,.142,.03,.007)
    q.slab(w.brass,(0,0,.031),.25,.127,.006,.001)
    q.bead(w.bronze,(0,0,.095),.117,.057,.07,n=36)
    q.sweep(w.bronze,[(.073-.038*sin(1.65*pi*t),0,.118+.127*t+.02*sin(pi*t)) for t in [k/30 for k in range(31)]],[.032-.018*sin(k*pi/30)**1.5 for k in range(31)],18)
    q.bead(w.bronze,(.089,0,.255),.044,.028,.029,n=24)
    q.rod(w.brass,(.067,0,.25),(.021,0,.226),.015,.001)
    for s in (-1,1):
        q.bead(w.brass,(.081,s*.026,.264),.004)
        for j in range(6):
            q.sweep(w.bronze,[(.056,s*.034,.081),(-.031,s*.050,.086+.011*j),(-.109,s*.031,.112+.009*j),(-.151,s*.008,.152+.008*j)],[.007,.026,.017,.001],11)
    return q.mesh()

def bookend():
    q=Piece('Stepped bronze bookend')
    q.slab(w.bronze,(0,0,.008),.098,.18,.016)
    for j in range(5):
        h=.2-.03*j
        q.slab(w.brass if j%2 else w.bronze,(-.04+.017*j,0,.015+h/2),.017,.157,h,.003)
    return q.mesh()

def build():
    colors=[(.108,.031,.016),(.045,.068,.047),(.24,.071,.022),(.14,.072,.041),(.031,.048,.064),(.283,.136,.047),(.19,.031,.02),(.315,.232,.136),(.09,.093,.033),(.17,.047,.022),(.17,.115,.068),(.045,.022,.016),(.339,.235,.105),(.076,.025,.037),(.038,.084,.081)]
    skins=[]
    for i,c in enumerate(colors):
        kind=i%3
        m=grain(['Calf','Linen','Marbled paper'][kind]+' '+str(i),c,[.35,.68,.52][kind],[108,216,25][kind],.0016,.46)
        if kind==1:tree(m)[2].inputs['Sheen Weight'].default_value=.18
        skins.append(m)
    fore=grain('Foxed fore-edge',(.51,.325,.164),.8,103)
    variants=[volume(i,skins[(i*7)%15],fore if i%4 else w.pages) for i in range(48)]
    decor={'atlas':globe(),'swans':sculpture(),'print':framed(0),'hay':framed(1),'jade':flora.pot(.107,.329,flora.celadon,False),
           'oxide':flora.pot(.102,.235,flora.russet,False),'end':bookend()}
    assignments={(0,2):'hay',(0,4):'oxide',(1,1):'swans',(1,3):'jade',(1,4):'print',(2,1):'end',
                 (2,4):'atlas',(3,3):'print',(3,1):'jade',(4,4):'jade',(5,3):'hay',(6,5):'oxide',
                 (7,4):'print',(8,2):'swans',(9,5):'jade',(9,1):'end'}
    bays=[(x,5.72,0,2.33 if x<0 else 1.59,2.88,5) for x in [-5.35,-2.95,2.57,4.22]]
    bays.extend([(2.22*i-5.55,8.87,3.3,2.14,3.1,6) for i in range(6)])
    for number,(x,y,z,width,H,count) in enumerate(bays):
        cat='04  '+('Salon' if number<4 else 'Galerie')+' / bay %02d'%(number+1)
        for row in range(count):
            base=z+.2225+row*(H-.3)/count
            start=x-width/2+.091;stop=x+width/2-.091
            kind=assignments.get((number,row))
            gap=rand(.068,.199)
            half=rand(-.16,.14)*width+x
            stack=not kind and ((row+number*3)%4 in [1,3])
            if kind:
                gap=.465 if kind in ['hay','print'] else .398
                if kind=='end':gap=.171
                place(kind,decor[kind],at(half,y-.044,base,rand(-.065,.065)),cat)
            elif stack:
                gap=.407
                height=base
                for i in range(rng.randint(2,5)):
                    thick=rand(.04,.065)
                    length=rand(.266,.333)
                    T=at(half+length/2+rand(-.008,.008),y-.168+rand(-.02,.015),height+thick/2,rand(-.046,.046))
                    place('Flat / %d'%row,rng.choice(variants),T@axis(-pi/2,'Y')@scale(thick/.06,.96,length/.33),cat)
                    height+=thick
            for k,(lo,hi) in enumerate([(start,half-gap/2),(half+gap/2,stop)]):
                near=lo+rand(0,.022)
                series=rng.choice(variants)
                high=rand(.23,.352)
                last=None
                while near+.044<hi:
                    widthB=min(hi-near-.002,rand(.038,.080))
                    h=max(.195,min(.394,high+rand(-.044,.052)))
                    family=rng.random()<.31
                    book=series if family else rng.choice(variants)
                    deep=rand(.82,1.08)
                    slope=0
                    if k and near+.117<hi and rng.random()<.111 and last and last>=h*.84:
                        slope=-rand(.13,.24)
                    if slope:near+=-sin(slope)*h
                    if near+widthB>hi:break
                    T=at(near+widthB/2,y-rand(.139,.196),base+abs(sin(slope))*widthB/2,rand(-.009,.009))
                    T=T@axis(slope,'Y')@scale(widthB/.06,deep,h/.33)
                    place('Lean' if slope else 'Volume',book,T,cat)
                    last=h
                    near+=widthB+rand(.002,.006)
                    if rng.random()<.10:near+=rand(.015,.049)
            # The ashlar wood shelf and its edge are original, the books sit directly on its lip.
