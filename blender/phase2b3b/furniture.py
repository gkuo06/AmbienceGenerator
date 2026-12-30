"""Chairs face local +Y. Table surfaces and seat origins use the original layout."""
from workshop import *
import workshop as w

def lounge(side):
    body=Piece('Fauteuil / '+('fen' if side<0 else 'oat'))
    cloth=w.velvet if side<0 else w.linen
    welt=w.pipe
    for i in (-1,1):
        for j in (-1,1):
            foot=(i*.347,j*.323,.028)
            # Ebonized shoes, brass ferrules, splayed walnut posts.
            body.turn(w.bronze,[(0,0),(.019,0),(.020,.009),(.018,.014),(0,.014)],*foot,n=24)
            body.rod(w.wal,(*foot[:2],.035),(i*.281,j*.252,.301),.021,.038,22)
            body.rod(w.brass,(*foot[:2],.041),(i*.340,j*.315,.066),.021,.023,20)
    def cushion(z,h,width,depth,base=False):
        def pt(u,v):
            a=TAU*u
            b=pi*(v-.5)
            t=signpow(cos(b),.39) if 0<v<1 else 0
            x=width*t*signpow(cos(a),.57)
            y=depth*t*signpow(sin(a),.57)
            x*=1+.09*y-.2*max(0,-y-.05)
            top=max(0,sin(b))
            p=z+h*signpow(sin(b),.44)
            if not base:
                p+=top*(.016*bell((y-.21)/.12)-.027*bell(x/.20)*bell((y-.01)/.19))
                p+=.0025*sin(19*x+3*y)*sin(9*y)+.018*y
                p-=.0048*bell((t-.948)/.046)*sin(51*x+17*y)**4
                p-=.008*bell((x-.285)/.026)*bell((y-.047)/.093)*top
            return (x,y+(.005 if base else .061),p)
        # Equal-area sampling near the centre of the domed seat.
        body.patch(cloth,108,72,pt,lambda u,v:(pt(u,v)[0]+.36*pt(u,v)[2],pt(u,v)[1]+.54*pt(u,v)[2]))
        for v in ([.60] if base else [.305,.722]):
            body.sweep(welt,[pt(j/120,v) for j in range(120)],.0038,9,wrap=True)
    cushion(.294,.09,.427,.389,True)
    cushion(.451,.098,.35,.343)
    # Continuous, variably reclined U section. The arm tips curl down into the plinth.
    def shell(u,v):
        a=(u-.5)*4.87
        s=abs(a)
        f=max(0,min(1,(2.435-s)/.26))
        rad=max(.002,sqrt(1-(1-f)**2))
        crown=1.083-.395*ease(min(1,s/1.90))+.024*bell((s-2.06)/.29)
        low=.21+.04*max(0,s-1.44)
        t=v*TAU
        height=signpow(sin(t),.58)
        z=blend(low,crown,.5+.5*height*rad)
        depth=signpow(cos(t),.72)*rad
        crease=sum(bell((s-k-.05*z)/.021) for k in (.84,1.56))
        r=.092*depth-.004*crease*depth
        r+=.0023*sin(31*a+z*5)*sin(z*12+side)*rad
        r+=.0038*bell((z-.53)/.07)*sin(42*a+z*9)*rad
        r-=.009*bell((z-.54)/.075)*bell(s/1.1)
        x=signpow(sin(a),.84)*(.392+.060*(z-.4)+r)
        # Straighten both arms forward of the tangent point.
        if s>pi/2:x=math.copysign(.392+.060*(z-.4)+r-.021*(s-pi/2)**2,a)
        y=-cos(a)*(.337+.17*(z-.4)+r)+.06*max(0,s-pi/2)
        return (x,y,z)
    body.patch(cloth,214,72,shell,lambda u,v:(2.08*u,1.56*v),flip=True)
    for v in (.193,.318,.69):
        body.sweep(welt,[shell(j/164,v) for j in range(165)],.0042 if v==.193 else .0026,10)
    for a in [-1.43,-.77,.77,1.43]:
        body.sweep(cloth,[shell(.5+a/4.87,i/80) for i in range(25,55)],.0021,7)
    body.finish('01  Hearth seating',at(side*1.73,3.45,0,.53*side))

def cafe_chair(i):
    q=Piece('No. 8 / bent walnut '+str(i+1))
    m=w.woods[i%5]
    # Dished shell, rolled front edge and recessed seat rail.
    def seat(u,v):
        a=u*TAU;b=(v-.5)*pi
        r=signpow(cos(b),.31) if 0<v<1 else 0
        x=.233*r*signpow(cos(a),.67)
        y=.227*r*signpow(sin(a),.69)
        z=.457+.023*signpow(sin(b),.57)+.017*(x/.233)**2-.011*bell(x/.13)*bell((y+.03)/.144)-.019*bell((y-.229)/.057)
        return (x*(1+.29*y),y+.004,z)
    q.patch(m,80,44,seat,lambda u,v:(seat(u,v)[1]+i*.23,seat(u,v)[0]+.4))
    q.sweep(w.wal,[(.204*signpow(cos(a),.68),.202*signpow(sin(a),.68),.434) for a in [TAU*j/64 for j in range(64)]],.019,12,wrap=True)
    for s in (-1,1):
        for j in (-1,1):
            x=s*(.221 if j>0 else .213)
            y=j*.222
            end=(s*.151,j*.141,.456)
            q.rod(m,(x,y,.003),end,.0145,.026,18)
            q.turn(w.ink,[(0,0),(.014,0),(.015,.006),(0,.007)],x,y,n=16)
            q.rod(w.wal,(s*.160,j*.150,.392),end,.026,.031,16)
        path=[(s*(.151+.063*t-.019*sin(pi*t)), -.14-.054*t-.026*sin(pi*t), .416+.467*t) for t in (j/22 for j in range(23))]
        q.sweep(m,path,[.022-.005*sin(pi*j/22) for j in range(23)],16)
        q.bead(m,path[-1],.022,n=16)
        # Steam-bent strut and brass pins at the mortise.
        q.sweep(m,[(s*(.165+.012*sin(pi*t)),-.176+.346*t,.308+.031*sin(pi*t)) for t in (j/18 for j in range(19))],.013,12)
    q.rod(w.wal,(-.18,-.177,.258),(.18,-.177,.258),.013)
    def yoke(u,v):
        a=(u-.5)*2.03
        edge=min(1,min(u,1-u)*9)
        t=TAU*v
        spread=sqrt(1-(1-edge)**2*.999)
        z=.865+.026*cos(a*2)+(.076+.017*cos(a*3))*signpow(sin(t),.38)*spread
        radius=.301+.014*signpow(cos(t),.44)*spread+.166*(z-.866)
        return (sin(a)*radius,.032-radius*cos(a),z)
    q.patch(m,52,24,yoke,lambda u,v:(u*.615+.23*i,yoke(u,v)[2]+.17*i),flip=True)
    for s in (-1,1):
        for z in (.837,.871):
            a=s*.778;r=.330+.166*(z-.866)
            q.bead(w.brass,(r*sin(a),.032-r*cos(a),z),.0056,n=10)
    return q.mesh()

def rectangle(i,x,y,width,depth):
    q=Piece('Drawbored table '+str(i))
    q.slab(w.woods[i%4+1],(0,0,.77),width,depth,.06,.009,n=6)
    q.slab(w.wal,(0,0,.729),width-.044,depth-.044,.025,.006)
    q.slab(w.brass,(0,0,.74),width-.032,depth-.032,.002,.0008)
    for side in (-1,1):
        q.slab(w.wal,(0,side*(depth*.5-.112),.681),width-.196,.038,.101)
        q.slab(w.woods[i%4],(0,side*(depth*.5-.13),.634),width-.216,.014,.018)
        q.slab(w.wal,(side*(width/2-.116),0,.681),.038,depth-.21,.101,grain=1)
        for j in (-1,1):
            u=side*(width*.5-.112);v=j*(depth*.5-.11)
            q.slab(w.wal,(u,v,.646),.08,.08,.16,.005,grain=2)
            q.turn(w.wal,[(0,.014),(.023,.014),(.028,.065),(.032,.391),(.037,.53),(.038,.548),(.033,.553),(.033,.562),(.04,.566),(.04,.582),(0,.584)],u,v,n=26)
            q.turn(w.brass,[(0,0),(.023,0),(.024,.005),(.024,.032),(.025,.036),(0,.036)],u,v,n=24)
            for z in (.65,.686):q.bead(w.brass,(u,v+j*.04,z),.005,n=10)
    q.finish('03  Tables and pedestals',at(x,y))

def round_table(x,y,floor,h,r,i):
    q=Piece('Guéridon / '+str(i))
    m=w.woods[1+i%4]
    q.turn(m,[(0,-.060),(r-.017,-.060)],z=h,n=112,planar=True)
    q.turn(w.woods[1],[(r-.017,-.060),(r-.009,-.058),(r-.005,-.054),(r-.004,-.049),(r-.004,-.042),(r,-.036),(r,-.008),(r-.002,-.003),(r-.007,0)],z=h,n=112,planar=None)
    q.turn(m,[(r-.007,0),(.02,0),(0,0)],z=h,n=112,planar=True)
    q.ring(w.brass,0,0,h-.042,r-.003,.0027,112)
    q.turn(w.wal,[(0,-.102),(r-.072,-.102),(r-.059,-.092),(r-.043,-.066),(r-.025,-.063),(r-.025,-.059),(0,-.059)],z=h,n=96)
    q.turn(w.bronze if i else w.wal,[(0,0),(.30,0),(.31,.011),(.31,.023),(.301,.035),(.275,.04),(.218,.049),(.134,.072),(.103,.098),(.095,.12),(.076,.132),(.062,.16),(.052,.22),(.054,h-.212),(.063,h-.188),(.078,h-.161),(.164,h-.125),(.20,h-.114),(.20,h-.099),(0,h-.099)],n=64)
    for z,R in [(.029,.306),(.135,.078),(h-.169,.074)]:
        q.ring(w.brass,0,0,z,R,.005)
    q.finish('03  Tables and pedestals',at(x,y,floor))

def build():
    for side in [-1,1]:lounge(side)
    chairs=[cafe_chair(i) for i in range(5)]
    j=0
    def seat(x,y,z,rot):
        nonlocal j
        j+=1
        obj=place('Chair %02d'%j,chairs[(j*3)%5],at(x,y,z,rot+rand(-.058,.058)),'02  Bentwood')
        obj['anchor_m']=[float(x),float(y),float(z)]
    for i,(x,y) in enumerate([(-1.705,-2.8),(2.155,-2.8),(-1.705,.5),(2.155,.5),(-4.733,-4.35)]):
        width,d=(1.4,.78) if i==4 else (2.25,.85)
        rectangle(i,x,y,width,d)
        for dx in ([0] if i==4 else [-width*.25,width*.25]):
            for s in [-1,1]:seat(x+dx,y+s*(d*.5+.31),0,pi if s==1 else 0)
    round_table(0,4.12,.028,.527,.47,0)
    for i,x in enumerate([2.75,-.95,-4.65]):
        round_table(x,6.01,3.3,.8,.65,i+1)
        for s in [-1,1]:seat(x+s*.96,6.01,3.3,s*pi/2)
    stool=Piece('Comptoir / spun foot')
    stool.turn(w.bronze,[(0,0),(.213,0),(.215,.017),(.198,.037),(.089,.052),(.053,.078),(.039,.134),(.036,.673),(.068,.712),(.165,.734),(0,.744)])
    for k in range(4):
        a=pi/2*k
        stool.rod(w.brass,(0,0,.268),(.164*cos(a),.164*sin(a),.307),.008)
    stool.ring(w.brass,0,0,.307,.164,.012)
    stool.turn(w.woods[2],[(0,.727),(.172,.727),(.216,.743)],planar=True,n=60)
    stool.turn(w.woods[1],[(.216,.743),(.233,.766),(.234,.797),(.229,.809),(.207,.815)],planar=None,n=60)
    stool.turn(w.woods[2],[(.207,.815),(.164,.803),(.125,.790),(0,.783)],planar=True,n=60)
    me=stool.mesh()
    for y in [1.25,.18,-.89,-1.96]:place('Stool',me,at(-4.08,y),'02  Bentwood')
