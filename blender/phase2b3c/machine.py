"""Custom three-group lever-lock machine. Local z=0 at the stone surface."""
from atelier import *

def dial(q,steam):
    for m,r,d,z in [('ink',.040,.006,0),('nickel',.039,.009,.004),('gilt',.037,.005,.012),('dial',.033,.003,.014)]:
        q.disc(M[m],(z,0,0),r,d,n=64)
    q.ring(M['nickel'],0,0,.017,.034,.0018,n=64,T=FACE)
    for i in range(49):
        a=-2.32+4.64*i/48
        T=axis(-a,'X')
        long=i%4==0
        q.panel(M['ink'] if i<40 else M['signal'],(.01712,0,.026 if long else .027),.0009 if long else .00045,.006 if long else .003,.00018,.00006,T)
        if long:q.disc(M['ink'],(.0171,0,.0212),.00084,.00023,T,n=8)
    q.rod(M['signal'],(.018,-.006,-.005),(.018,.019,.016),.0012,.00036,T=axis(1.32 if steam else 0,'X'))
    q.patch(M['steam' if steam else 'bar'],48,1,
            lambda u,v:(.01734,.019*v*cos(u*TAU),.019*v*sin(u*TAU)),
            lambda u,v:(.5+.5*v*cos(u*TAU),.5+.5*v*sin(u*TAU)),flip=True,smooth=False)
    q.disc(M['gilt'],(.0175,0,0),.0037,.0015)
    q.disc(M['ink'],(.0185,0,0),.002,.0015)
    q.disc(M['crystal'],(.0206,0,0),.032,.0011,n=56)
    for j in (-1,1):q.panel(M['ink'],(.01725,0,-.011+j*.0012),.009+.002*j,.00055,.00019)

def bank(q):
    q.panel(M['nickel'],(0,0,0),.178,.065,.009,.004)
    q.panel(M['ink'],(.005,0,0),.171,.058,.006,.003)
    for j in range(-2,3):
        y=j*.032
        q.disc(M['gilt'] if not j else M['inox'],(.008,y,-.003),.013,.005)
        q.disc(M['graphite'],(.012,y,-.003),.011,.004)
        q.disc(M['led'] if j==0 else M['pilot'],(.008,y,.017),.0017,.0006,n=16)
        # Inlaid one- and two-cup dose icons.
        for a in ([-.004,.004] if j>0 else [0]):
            w=.0026 if j>0 else .0046
            q.sweep(M['ivory'],[(.0161,y+a+u*w,-.002+v*w) for u,v in [(-1,.45),(-.69,-.66),(.69,-.66),(1,.45)]],.00038,6)
            q.panel(M['ivory'],(.0161,y+a,-.002-w),w*2.2,.0005,.00022)
    for j in (-1,1):q.screw((.008,.079*j,.021),.00165)

def brew(q):
    # Group collar, bayonet locking shoulders, basket, diverter and split spouts.
    for mat,profile in [
        ('inox',[(0,.251),(.05,.251),(.055,.256),(.055,.274),(.067,.287),(.067,.316),(0,.316)]),
        ('gilt',[(.05,.261),(.056,.261),(.056,.268),(.05,.268)]),
        ('ink',[(.04,.245),(.05,.245),(.05,.252),(.04,.252)]),
        ('nickel',[(0,.201),(.018,.201),(.023,.206),(.039,.215),(.044,.219),(.044,.242),(.049,.242),(.049,.247),(0,.247)]),
        ('gilt',[(0,.191),(.009,.191),(.013,.194),(.013,.202),(0,.202)])]:
        q.turn(M[mat],profile,n=64)
    for z,r in [(.217,.042),(.237,.044),(.251,.05),(.277,.058),(.29,.067)]:
        q.ring(M['nickel'],0,0,z,r,.00165)
    for i in (-1,1):
        q.slab(M['nickel'],(0,i*.048,.242),.026,.017,.01,.003)
        q.tube(M['nickel'],[(0,0,.193),(0,i*.003,.187),(0,i*.016,.185),(0,i*.017,.173)],.0056,16)
        q.turn(M['ink'],[(0,.1728),(.0045,.1728),(.0045,.174)],y=i*.017,n=18)
    for i in range(8):
        a=TAU*i/8
        q.turn(M['graphite'],[(0,.282),(.004,.282),(.004,.287)],.06*cos(a),.06*sin(a),n=6)
    T=at(.038,0,.228)@axis(.112,'Y')@EAST
    q.turn(M['nickel'],[(.011,0),(.014,.01),(.012,.024),(.01,.052),(.016,.055),(.016,.067),(0,.067)],T=T)
    q.turn(M['wood'],[(0,.064),(.016,.064),(.017,.068),(.016,.077),(.014,.094),(.016,.129),(.019,.157),(.019,.172),(.017,.178),(.011,.18),(0,.18)],T=T)
    for z,r in [(.064,.016),(.075,.0158),(.171,.0187),(.177,.016)]:
        q.ring(M['gilt'],0,0,z,r,.00125,T=T)
    q.turn(M['gilt'],[(0,.18),(.01,.18),(.009,.181),(0,.181)],T=T)

def valve(q):
    q.disc(M['nickel'],(0,0,0),.037,.02)
    q.disc(M['gilt'],(.018,0,0),.026,.014)
    q.disc(M['graphite'],(.029,0,0),.041,.048)
    for i in range(16):
        a=TAU*i/16
        q.rod(M['graphite'],(.035,.04*cos(a),.04*sin(a)),(.07,.04*cos(a),.04*sin(a)),.0035,n=10)
    q.disc(M['wood'],(.075,0,0),.032,.007)
    q.ring(M['gilt'],0,0,.082,.029,.00145,T=FACE)
    q.disc(M['gilt'],(.081,0,0),.009,.0024)
    q.panel(M['ivory'],(.082,0,.022),.002,.008,.0008)

def drain(q):
    # One folded, pierced stainless strip, instanced across the drip well.
    for j in range(15):
        x=(j-7)*.014
        rings=[]
        for side,z in [(1,0),(.661,0),(.612,-.00042),(.612,-.0026)]:
            def point(k):
                a=k*pi/8
                d=.007/max(abs(cos(a)),abs(sin(a))) if side==1 else .007*side
                return x+d*cos(a),d*sin(a),z
            rings.append([point(k) for k in range(17)])
        q.rows(M['inox'],rings,smooth=False)

def machine():
    T=at(-6.55,.60,1.055)
    q=Piece('Boiler • pressed shell and cheeks')
    for x in (-.196,.201):
        for y in (-.392,.392):
            q.turn(M['rubber'],[(0,0),(.029,0),(.031,.004),(.031,.014),(0,.014)],x,y)
            q.turn(M['nickel'],[(.026,.012),(.03,.017),(.027,.037)],x,y)
    q.slab(M['graphite'],(-.012,0,.057),.551,.998,.061,.017,n=6)
    q.slab(M['gilt'],(-.012,0,.048),.552,1,.006,.002)
    q.slab(M['inox'],(-.122,0,.257),.321,.935,.392,.027,n=7)
    q.panel(M['nickel'],(.04,0,.191),.879,.215,.005)
    for y in (-.47,.47):
        q.slab(M['lacquer'],(-.108,y,.266),.36,.069,.403,.026,n=6)
        q.slab(M['wood'],(.058,y,.192),.051,.062,.215,.019,n=5,grain=2)
        q.panel(M['gilt'],(.084,y,.191),.006,.188,.003)
        for z in (.107,.27):q.screw((.083,y,z))
    q.slab(M['lacquer'],(-.048,0,.385),.486,1.019,.18,.043,n=9)
    q.slab(M['nickel'],(-.026,0,.299),.436,.986,.019,.009,n=6)
    q.panel(M['inox'],(.194,0,.386),.947,.125,.011,.005)
    for z in (.317,.453):
        q.panel(M['gilt'],(.198,0,z),.956,.007,.006)
    for y in (-.46,-.334,.334,.46):
        for z in (.338,.435):q.screw((.2,y,z))
    for j in (-1,1):
        for i in range(8):
            q.panel(M['ink'],(.043,j*(.30+i*.014),.181),.005,.113,.002)
        q.tube(M['nickel'],[(.187,j*.405,.3),(.189,j*.405,.261),(.225,j*.405,.227),(.244,j*.47,.167),(.239,j*.469,.119)],.0074,18)
        q.bead(M['gilt'],(.187,j*.405,.279),.017,n=24)
        q.rod(M['rubber'],(.209,j*.406,.243),(.225,j*.410,.222),.013,n=20)
        q.turn(M['nickel'],[(0,.109),(.006,.109),(.009,.116),(.009,.133),(.007,.135)],.239,j*.469,n=24)
        q.ring(M['gilt'],.239,j*.469,.125,.009,.001)
        q.panel(M['pilot'],(.153,j*.216,.289),.129,.004,.009)
    q.slab(M['ink'],(.15,0,.089),.224,.919,.008,.003)
    for y in (-.463,.463):
        q.slab(M['nickel'],(.15,y,.093),.218,.018,.021,.006)
    q.panel(M['nickel'],(.26,0,.087),.939,.032,.008)
    q.slab(M['inox'],(-.04,0,.473),.396,.933,.011,.005)
    for i in range(23):
        q.slab(M['nickel'],(-.224+i*.0165,0,.48),.004,.918,.004,.0019)
    for y in (-.457,.457):
        for x in (-.229,.024,.143):
            q.rod(M['gilt'],(x,y,.472),(x,y,.53),.0042)
            q.bead(M['gilt'],(x,y,.53),.0064)
    q.tube(M['nickel'],[(.143,-.457,.53),(-.228,-.457,.53),(-.228,-.457,.53),(-.228,.457,.53),(-.228,.457,.53),(.143,.457,.53)],.004)
    q.rod(M['gilt'],(.143,-.457,.51),(.143,.457,.51),.003)
    q.finish(CAFE,T)
    for i in range(64):
        linked('Perforated drip strip',drain,T@at(.15,(i-31.5)*.014,.101),CAFE)
    for j in (-1,1):
        linked('Steam dial' if j>0 else 'Pump dial',lambda q:dial(q,j>0),T@at(.2,.295*j,.386),CAFE)
        linked('Steam tap',valve,T@at(.2,.401*j,.386),CAFE)
        light('Group lamp',(-6.403,.60+.216*j,1.34),(-6.42,.60+.216*j,1.14),.036,.125,.42,(1,.8,.56))
    for i in range(-1,2):
        linked('Dose selector',bank,T@at(.201,.169*i,.385)@scale(1,.894,1),CAFE)
        linked('Bayonet and double spout',brew,T@at(.134,.19*i,0,-.16+.056*i),CAFE)
        if i!=1:cup(T@at(.134,.19*i,.101,1.1+i*2.6),CAFE,'ivory',.94,i==0)
    for i in range(7):
        for j in range(2):
            amount=2 if (i+j)%3!=1 else 1
            for k in range(amount):
                cup(T@at(-.122+j*.165,(i-3)*.123+rand(-.005,.005),.482+k*.048,rand(-.42,.42)+pi*(1-j)),CAFE,'ivory' if i!=5 else 'sage',1.02)
