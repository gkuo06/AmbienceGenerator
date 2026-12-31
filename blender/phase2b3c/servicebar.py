"""From grinder and tamping station to milk, hand brew, and takeaway service."""
from atelier import *

def beans(q,r,z,h,top=0,seed=0):
    # A dark internal fill with modeled split beans around the visible wall and surface.
    gen=random.Random(8450+seed)
    q.turn(M['coffee'],[(0,z),(r-.007,z),(r-.007,z+h-.005),(0,z+h-.005)],n=46)
    def bean(p,t):
        skin=M[gen.choice(('coffee','coffee','mocha'))]
        F=at(*p,t)@axis(gen.uniform(-.65,.65),'Y')@scale(gen.uniform(.83,1.09))
        def pt(u,v):
            a=u*TAU;b=pi*(v-.5)
            return (.00545*sin(b),.00345*cos(b)*cos(a),.00316*sin(a)*cos(b)*(1-.38*exp(-cos(a)**2*19)))
        q.patch(skin,8,5,pt,T=F)
    n=int(TAU*(r-.006)/.0093)
    for j in range(int(h/.0084)):
        for i in range(n):
            t=TAU*(i+j*.47)/n
            bean(((r-.006)*cos(t),(r-.006)*sin(t),z+.004+.0084*j+gen.uniform(-.001,.001)),t+gen.uniform(.77,2.35))
    for i in range(int(pi*(r/.009)**2)):
        t=2.4*i
        d=(r-.007)*sqrt(i/int(pi*(r/.009)**2))
        bean((d*cos(t),d*sin(t),z+h-.002+gen.uniform(-.002,.002)+top*(1-d/r)),gen.uniform(0,6.28))

def grinder(q,small):
    metal=M['inox'];brass=M['gilt'];m=M['graphite'] if small else M['lacquer']
    q.slab(M['rubber'],(.045,0,.007),.302,.18,.014,.006)
    q.slab(m,(.045,0,.025),.341,.201,.034,.014,n=5)
    q.slab(m,(-.022,0,.154),.181,.176,.254,.038,n=6)
    q.slab(m,(.025,0,.266),.266,.18,.115,.032,n=6)
    q.slab(metal,(.139,0,.042),.14,.136,.007,.003)
    for j in range(-4,5):q.slab(M['ink'],(.137,j*.013,.046),.1,.003,.002,.0009)
    q.turn(metal,[(0,.306),(.08,.306),(.086,.315),(.086,.333),(.079,.342),(.076,.354),(0,.354)])
    for i in range(50):
        a=TAU*i/50
        q.slab(brass if i%5==0 else M['ink'],(0,0,0),.002,.002,.012 if i%5==0 else .007,.0007,T=axis(a)@at(.086,0,.324))
    q.turn(M['crystal'],[(.049,.346),(.051,.362),(.096,.42),(.099,.426),(.099,.561),(.096,.561),(.096,.427),(.047,.364),(.046,.346),(.049,.346)],n=56)
    q.turn(M['coffee'],[(.047,.351),(.047,.363),(.094,.427),(0,.428)])
    beans(q,.094,.424,.056 if small else .112,.002,int(small))
    q.turn(m,[(0,.559),(.099,.559),(.102,.562),(.102,.57),(.098,.573),(0,.575)])
    q.ring(brass,0,0,.566,.102,.0011)
    q.panel(M['ink'],(.158,0,.27),.123,.072,.008)
    q.panel(M['graphite'],(.162,0,.274),.09,.034,.003)
    for i,digit in enumerate(['18','0' if small else '5']):
        for j,d in enumerate(digit):
            for k,(y,z,w,h) in enumerate([(0,1,1,.16),(-.55,.5,.15,.83),(.55,.5,.15,.83),(0,0,1,.16),(-.55,-.5,.15,.83),(.55,-.5,.15,.83),(0,-1,1,.16)]):
                if k in {'1':[2,5],'8':range(7),'5':[0,1,3,5,6],'0':[0,1,2,4,5,6]}[d]:
                    q.panel(M['led'],(.164,i*.037+j*.016-.026+y*.008,.275+z*.009),w*.008,h*.009,.0004)
    q.disc(M['led'],(.164,.002,.266),.0012,.0005,n=8)
    for i in (-1,1):
        q.disc(brass,(.161,i*.036,.245),.006,.004)
        q.tube(metal,[(.061,i*.022,.125),(.115,i*.022,.125),(.132,i*.054,.145),(.174,i*.054,.145)],.005)
    q.turn(metal,[(.012,.169),(.018,.169),(.028,.208),(.029,.219),(.009,.219)],x=.126,n=30)
    q.ring(M['ink'],.126,0,.17,.014,.002)
    for i in range(5):q.panel(M['ink'],(.069,0,.068+.008*i),.105,.003,.002)

def milk(q):
    # Hollow bellied pitcher drawn up to a pouring lip.
    profile=[(.0001,0),(.041,0),(.048,.003),(.05,.009),(.05,.023),(.04,.107),(.041,.119),(.039,.12),(.0385,.107),(.048,.022),(.048,.009),(.042,.003),(.0001,.003)]
    rows=[]
    for r,h in profile:
        row=[]
        for j in range(57):
            t=TAU*j/56
            spout=exp(-min(t,TAU-t)**2*12)*max(0,(h-.063)/.057)**2
            row.append((r*cos(t)+.019*spout,r*sin(t),h+.009*spout))
        rows.append(row)
    q.rows(M['nickel'],rows)
    q.tube(M['inox'],[(-.039,0,.105),(-.071,0,.107),(-.089,0,.092),(-.083,0,.054),(-.048,0,.03)],.005,14)
    for i in range(3):q.panel(M['inox'],(-.042,0,.061+.01*i),.012,.001,.0007)

def jug(q):
    q.turn(M['crystal'],[(0,0),(.068,0),(.074,.006),(.072,.046),(.047,.127),(.044,.153),(.049,.157),(.05,.161),(.046,.162),(.041,.154),(.044,.126),(.069,.046),(.07,.009),(0,.006)])
    q.tube(M['wood'],[(-.048,0,.134),(-.108,0,.149),(-.102,0,.072),(-.071,0,.037)],.008)
    q.turn(M['sage'],[(0,.161),(.061,.161),(.061,.168),(.028,.17),(.079,.27),(.08,.276),(.074,.276),(.022,.17),(0,.169)])
    for i in range(30):
        a=TAU*i/30
        q.rod(M['sage'],(.029*cos(a),.029*sin(a),.174),(.077*cos(a),.077*sin(a),.266),.0028,n=7)

def kettle(q):
    q.turn(M['graphite'],[(0,0),(.075,0),(.086,.006),(.092,.022),(.093,.046),(.072,.116),(.061,.139),(.05,.148),(0,.15)])
    q.turn(M['wood'],[(0,.149),(.022,.149),(.02,.17),(.016,.178),(0,.18)])
    q.ring(M['gilt'],0,0,.145,.054,.0027)
    q.tube(M['graphite'],[(.084,0,.029),(.119,0,.042),(.124,0,.14),(.153,0,.177),(.19,0,.162)],.0088,18)
    q.tube(M['wood'],[(-.062,0,.134),(-.132,0,.154),(-.157,0,.121),(-.116,0,.044),(-.089,0,.04)],.012,16)
    q.ring(M['inox'],0,0,.008,.086,.0022)

def towel(q):
    for k in range(3):
        def pt(u,v):
            a=u*TAU
            return (.098*signpow(cos(a),.15)+.004*sin(v*5+k),.071*signpow(sin(a),.15)+.003*k,.003+k*.009+.009*v+.0014*sin(a*10+v))
        q.patch(M['linen'],72,5,pt)
        def cover(u,v):
            x,y,z=pt(u,1)
            return x*(1-v),y*(1-v),z+.002*sin(pi*v)
        q.patch(M['linen'],72,8,cover)
    for y in (.047,.053,.056):
        q.tube(M['stripe'],[(-.096,y,.032),(-.07,y,.033),(0,y,.033),(.091,y,.033),(.095,y,.029)],.0013,8)

def tools():
    for i,y in enumerate((-.63,-.34)):
        linked('Decaf mill' if i==0 else 'House mill',lambda q:grinder(q,i==0),at(-6.53,y,1.055,rand(-.073,.073)),PREP)
    q=Piece('Tamping mat • walnut tamper')
    q.slab(M['rubber'],(0,0,.004),.165,.212,.008,.003)
    for j in range(-8,9):q.slab(M['rubber'],(0,.011*j,.008),.14,.002,.002,.0006)
    q.turn(M['nickel'],[(0,.009),(.029,.009),(.029,.023),(.025,.026),(0,.026)],y=.042)
    q.turn(M['wood'],[(0,.024),(.018,.024),(.019,.029),(.014,.047),(.013,.067),(.025,.082),(.024,.096),(.019,.102),(0,.105)],y=.042)
    q.ring(M['gilt'],0,.042,.031,.018,.0017)
    q.turn(M['inox'],[(0,.009),(.029,.009),(.029,.033),(0,.033)],y=-.044)
    q.turn(M['graphite'],[(0,.032),(.028,.032),(.029,.045),(.024,.049),(0,.049)],y=-.044)
    q.finish(PREP,at(-6.319,-.114,1.055))
    q=Piece('Knock box • replaceable rubber bar')
    q.turn(M['inox'],[(0,0),(.072,0),(.078,.006),(.08,.118),(.083,.119),(.083,.122),(.076,.122),(.074,.011),(0,.011)])
    q.rod(M['rubber'],(0,-.082,.102),(0,.082,.102),.012,n=20)
    for j in range(6):q.bead(M['coffee'],(rand(-.04,.04),rand(-.04,.04),.022),.023,.025,.011,n=10)
    q.finish(PREP,at(-6.575,-.107,1.055))
    q=Piece('Scale • load pad')
    q.slab(M['graphite'],(0,0,.011),.164,.132,.022,.006)
    q.slab(M['rubber'],(-.015,0,.024),.127,.129,.004)
    q.slab(M['ink'],(.064,0,.022),.024,.068,.002)
    for j in (-1,1):q.ring(M['ivory'],.064,j*.05,.022,.005,.00045,n=20)
    q.finish(PREP,at(-6.33,-.945,1.055,-.083))
    for j in range(3):
        linked('Latte pitcher',milk,at(-6.354-.172*(j%2),1.257+.157*j,1.055,rand(-1.5,.5))@scale([1.08,.9,1][j]),PREP)
    linked('Bar cloth',towel,at(-6.532,1.748,1.0534,-.14),PREP)

def pouch(q,k):
    m=M[['pine','kraft'][k]]
    rows=[]
    for z,w,d in [(0,.05,.034),(.008,.061,.039),(.043,.061,.036),(.135,.06,.034),(.157,.063,.028),(.188,.068,.004),(.2,.069,.002)]:
        row=[]
        for j in range(65):
            a=TAU*j/64
            row.append((d*signpow(cos(a),.37)+.0023*sin(a*7+z*8),w*signpow(sin(a),.36)+.0018*sin(16*a),z))
        rows.append(row)
    q.rows(m,rows)
    q.slab(m,(0,0,.193),.011,.139,.016,.002)
    q.slab(M['gilt'],(.005,0,.188),.006,.054,.005,.001)
    q.panel(M['paper'],(.037,0,.088),.083,.098,.005,.001)
    q.print('origin'+str(k),(.0396,0,.088),.082,.096)

def jar(q):
    q.turn(M['crystal'],[(0,0),(.062,0),(.073,.004),(.076,.013),(.076,.182),(.073,.194),(.065,.20),(.064,.215),(.061,.215),(.061,.20),(.073,.187),(.073,.012),(0,.006)])
    beans(q,.072,.008,.133,.004)
    q.turn(M['wood'],[(0,.21),(.069,.21),(.072,.215),(.072,.231),(.068,.234),(0,.234)])
    q.ring(M['gilt'],0,0,.215,.071,.002)
    q.panel(M['paper'],(.076,0,.109),.067,.042,.002)
    for i in range(3):q.panel(M['ink'],(.077,0,.11+(i-1)*.006),[.028,.041,.036][i],.0016,.00045)

def tin(q,k):
    q.turn(M[k],[(0,0),(.065,0),(.067,.006),(.067,.206),(.065,.211),(0,.211)])
    q.turn(M['gilt'],[(.064,.205),(.069,.207),(.069,.225),(.065,.23),(0,.23)])
    for z in (.009,.194):q.ring(M['gilt'],0,0,z,.067,.0016)
    q.disc(M['gilt'],(.064,0,.117),.026,.004)
    q.disc(M[k],(.068,0,.117),.022,.0006)
    for i in range(3):
        q.panel(M['gilt'],(.069,0,.117),.023,.0014,.0005,T=at(0,0,.117)@axis(i*pi/3,'X')@at(0,0,-.117))

def spoon(q):
    q.patch(M['nickel'],28,9,lambda u,v:(.022*v*cos(u*TAU),.013*v*sin(u*TAU),.001+.005*v*v),flip=True)
    q.sweep(M['nickel'],[(.018,0,.005),(.036,0,.006),(.04,0,.005),(.085,0,.002),(.103,0,.0017),(.109,0,.002)],[.003,.0027,.0026,.004,.005,.0001],12,flat=.31)

def fitout():
    for z,rows in [
        (1.7925,[('tins',-2.49),('brew',-1.846),('cups',-1.322),('roast',-.693),('cups',-.178),('saucers',.422),('glass',1.041),('roast',1.437)]),
        (2.3125,[('roast',-2.33),('saucers',-1.834),('glass',-1.293),('tins',-.882),('roast',-.193),('brew',.419),('cups',.971),('tins',1.462)]),
        (1.055,[('brew',-2.32),('glass',-1.737),('roast',-1.317)])]:
        for kind,y in rows:
            x=-6.554 if z>1.2 else -6.52
            def pose(d=0):return at(x+rand(-.031,.031),y+d,z,rand(-.22,.22))
            if kind=='tins':
                for i in range(3):
                    k=('lacquer','ivory','graphite')[i]
                    linked('Tea • '+k,lambda q:tin(q,k),pose(i*.169)@scale([.98,.87,1.025][i]),SHELF)
            if kind=='glass':
                for i in range(2):linked('Airtight canister',jar,pose(i*.203)@scale(1 if not i else .823),SHELF)
            if kind=='roast':
                for i in range(2):linked('Origin • '+str(i),lambda q:pouch(q,i),pose(i*.177),SHELF)
            if kind=='brew':
                linked('Gooseneck',kettle,pose(-.060)@axis(1.19)@scale(.85),SHELF)
                linked('Pour over',jug,pose(.19)@axis(1.26)@scale(.86),SHELF)
            if kind=='saucers':
                for i in range(2):saucers(pose(i*.196),9+i*3,SHELF)
            if kind=='cups':
                for j in range(3):
                    T=pose(j*.156)
                    for i in range([3,4,2][j] if y<0 else [2,2,3][j]):
                        cup(T@at(0,0,i*.062,rand(.47,1.66)),SHELF,'ivory' if j!=1 else 'sage',1.33)
    # A rooted cutting and two small vessels share the existing palette.
    for i,T in enumerate([at(-6.507,-2.52,2.3125),at(-6.53,1.819,1.7925)]):
        q=Piece('Olive sprigs')
        q.turn(M['sage'],[(0,0),(.05,0),(.057,.007),(.075,.095),(.077,.113),(.069,.115),(.065,.102),(0,.102)])
        q.turn(M['coffee'],[(0,.105),(.067,.105)])
        for j in range(11):
            F=axis(j*2.40)
            h=rand(.117,.259)
            reach=rand(.039,.131)
            q.sweep(M['wood'],[(0,0,.095),(reach*.35,0,.103+h*.51),(reach,0,.107+h)],.0014,6,F)
            for k in range(4):
                L=F@at(reach*(.45+k*.171),0,.107+h*(.57+k*.14),(-1)**k*1.2)
                q.patch(bpy.data.materials['3B / Leaf '+str(k)],8,4,lambda u,v:(u*.069,(v-.5)*.037*sin(pi*u),.014*sin(u*3)+.023*u+.005*abs(v-.5)),T=L)
        q.finish(SHELF,T@scale(.58 if not i else .59))
    # Customer side. Leave room for a tray and the approved 3B cup and flower arrangement.
    T=at(-5.172,-.617,1.145,-.116)
    q=Piece('Carte • folded brass stand')
    q.slab(M['wood'],(0,0,.01),.142,.243,.02,.005)
    q.panel(M['gilt'],(0,0,.159),.216,.288,.008,.003)
    q.print('carte',(.0043,0,.159),.21,.28)
    q.finish(CHINA,T)
    for i in range(2):
        T=at(-5.299,-1.12+.192*i,1.145)
        saucers(T,5+i)
        cup(T@at(0,0,.007+.008*(4+i),.52),CHINA,'ivory',1.215)
    for i in range(3):
        linked('Bar spoon',spoon,at(-5.119,-1.075+i*.032,1.145,rand(.09,.17)),CHINA)
    q=Piece('Sleeved paper cups')
    for k in range(6):
        q.turn(M['paper'],[(.027,0),(.029,.002),(.043,.105),(.042,.105),(.028,0)],z=.013*k,n=36)
        q.ring(M['ivory'],0,0,.105+.013*k,.043,.0019,n=36)
    q.turn(M['pine'],[(.032,.026),(.035,.026),(.041,.078),(.037,.078)])
    q.finish(CHINA,at(-5.25,-.347,1.145))

    light('Hopper glint',(-6.267,-.861,1.69),(-6.50,-.43,1.46),.165,.039,1.3,(1,.833,.682))
