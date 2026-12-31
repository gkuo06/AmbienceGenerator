"""Brass-cornered patisserie cabinet. Solid glass, two decks and open service side."""
from atelier import *

def lamination(q,k):
    # Draw the laminated sheet around a soft rectangular cross-section.
    def surface(u,v):
        a=u*TAU
        wave=.0009*sin(27*a+4*v)+.0006*sin(a*14-31*v)
        r=.9+.1*sin(pi*v)+wave*18+.016*sin(v*51+cos(a))
        x=.043*signpow(cos(a),.77)*r
        z=.028+.027*signpow(sin(a),.84)*r+.0028*sin(8*a+k+4*v)*max(0,sin(a))
        return (x,(v-.5)*.119+.003*sin(5*a+k)*abs(2*v-1)**5,z)
    q.patch(M['butter' if k==0 else 'toast'],96,38,surface,T=I,flip=True)
    for end in (-1,1):
        # Baked ends, the two batons of chocolate, and laminated spiral.
        q.patch(M['almond'],60,9,lambda u,v:(.038*cos(u*TAU)*v,end*.057,.028+.024*sin(u*TAU)*v),flip=end<0)
        for side in (-1,1):
            q.bead(M['cocoa'],(.017*side,.057*end,.025),.008,.006,.007,n=12)
        q.sweep(M['butter'],[(.040*cos(i*.16)*(1-i/210),end*.059,.027+.024*sin(i*.16)*(1-i/210)) for i in range(157)],.0012,6)
    for i in range(13):
        a=(i+rand(-.2,.2))/12*pi
        path=[]
        for j in range(13):
            p=Vector(surface(a/TAU+.005*sin(j*.5+i),j/12))
            path.append((p.x,p.y,p.z+.00045))
        q.sweep(M['toast' if i%4 else 'butter'],path,rand(.00023,.00061),6)
    for i in range(7):
        # Broken blistered strips of egg wash.
        t=rand(.098,.395)
        z0=rand(.01,.62)
        length=rand(.165,.368)
        def blister(u,v):
            x,y,z=surface(t+.008*cos(4*u)+.019*v,z0+u*length)
            return (x,y,z+.00032+.00131*sin(pi*u)*v)
        q.patch(M['butter' if i%2 else 'toast'],10,2,blister)
    for i in range(43):
        x,y,z=surface(rand(.08,.419),rand(.01,.99))
        q.bead(M['butter' if i%3 else 'almond'],(x,y,z+.0007),rand(.0006,.0027),rand(.0014,.0036),.0008,n=6)

def opera(q,k):
    for j,(m,d) in enumerate([('almond',.008),('cocoa',.005),('custard',.008),('almond',.007),('mocha',.007),('custard',.005),('cocoa',.006)]):
        if not j:h=0
        q.slab(M[m],(0,0,h+d/2),.099,.071,d,.00083)
        h+=d
    for j in range(2):
        t=at(rand(-.007,.004),rand(-.012,.01),h,rand(-.53,.31))@axis(.07,'Y')
        q.sweep(M['cocoa'],[(.021*cos(i*.17),.008*sin(.08*i),.013+.012*sin(.17*i)) for i in range(24)],.005,10,t,flat=.114)
    berry(q,.011,-.008,h+.009)
    for i in range(6):q.bead(M['gilt'],(rand(-.03,.036),rand(-.03,.03),h+.00015),.0013,.002,.00016,n=6)

def berry(q,x,y,z):
    q.bead(bpy.data.materials['3B / Groseille'],(x,y,z),.009,.009,.01,n=12)
    for i in range(27):
        a=2.4*i;t=1.52-i/27*2.93
        q.bead(bpy.data.materials['3B / Groseille'],(x+.008*cos(a)*cos(t),y+.008*sin(a)*cos(t),z+.01*sin(t)),.0033,n=6)

def tart(q,k):
    q.turn(M['butter'],[(0,0),(.041,0),(.051,.019),(.051,.022),(.046,.022),(.043,.015),(0,.015)])
    q.turn(M['custard'],[(0,.014),(.046,.016),(.046,.021),(.041,.025),(0,.029)])
    for j in range(36):
        a=j*TAU/36
        q.bead(M['butter'],(.048*cos(a),.048*sin(a),.014),.0043,.0043,.009,n=8)
    for j in range(11):
        a=j*2.4;r=.038*sqrt(j/11)
        x,y=r*cos(a),r*sin(a)
        if (j+k)%3==1:q.bead(bpy.data.materials['3B / Blackcurrant'],(x,y,.034),.01,.01,.012,n=14)
        else:berry(q,x,y,.033)
    for j in range(2):
        q.patch(bpy.data.materials['3B / Leaf 2'],9,4,lambda u,v:(.026*u,.016*(v-.5)*sin(pi*u),.009*u+.003*sin(v*pi)),T=at(0,0,.043,j*2.27+k))

def plate(q):
    q.turn(M['ivory'],[(0,.002),(.041,.002),(.042,0),(.049,0),(.05,.002),(.068,.005),(.077,.011),(.078,.014),(.077,.015),(.074,.015),(.066,.007),(0,.007)])
    q.ring(M['gilt'],0,0,.0149,.076,.00052)

def tray(q):
    q.slab(M['graphite'],(0,0,.005),.405,.553,.01,.004)
    q.slab(M['paper'],(0,0,.0105),.388,.535,.001,.00035)
    for s in (-1,1):
        q.slab(M['gilt'],(0,s*.274,.01),.401,.004,.016,.0016)
        q.slab(M['gilt'],(s*.201,0,.01),.004,.546,.016,.0016)

def vitrine():
    T=at(-5.012,.62,1.145)
    q=Piece('Pâtisserie • lower rail')
    q.slab(M['wood'],(0,0,.024),.543,1.229,.048,.009,grain=1)
    q.slab(M['gilt'],(0,0,.034),.544,1.23,.006,.002)
    q.slab(M['verde'],(0,0,.053),.526,1.217,.01,.004)
    for x in (-.242,.242):
        for y in (-.593,.593):
            q.turn(M['gilt'],[(0,.056),(.015,.056),(.015,.062),(.011,.066),(.007,.076),(.007,.417),(.012,.424),(.013,.432),(0,.432)],x,y,n=24)
            q.ring(M['gilt'],x,y,.232,.011,.0024,n=24)
        for z in (.223,.424):
            q.slab(M['gilt'],(x,0,z),.016,1.196,.017,.003)
    for y in (-.603,.603):
        q.slab(M['gilt'],(0,y,.424),.518,.013,.016,.002)
    for z in (.211,.412):
        q.slab(M['pilot'],(.238,0,z),.008,1.174,.004,.001)
        light('Pastry strip',(-4.786,.62,1.145+z-.006),(-5.066,.62,1.145+z-.15),1.06,.027,1.18,(1,.747,.544))
    q.finish(CASE,T)
    q=Piece('Six millimetre low iron glass')
    for y in (-.61,.61):q.slab(M['glass'],(0,y,.245),.514,.006,.374,.0009)
    q.slab(M['glass'],(.261,0,.245),.006,1.226,.374,.0011)
    q.slab(M['glass'],(0,0,.435),.53,1.225,.006,.0011)
    q.slab(M['glass'],(0,0,.235),.49,1.158,.007,.001)
    q.finish(CASE,T)
    q=Piece('Lettered porcelain tickets')
    for j,(z,y) in enumerate([(.058,.292),(.058,-.292),(.239,-.292),(.239,.292)]):
        S=at(.224,y,z+.018)@axis(-.28,'Y')
        q.panel(M['gilt'],(0,0,0),.14,.039,.003,T=S)
        q.print('card'+str(j),(.0016,0,0),.135,.036,S)
    q.finish(CASE,T)
    for j in (-1,1):
        linked('Lined pastry tray',tray,T@at(0,.292*j,.058),CASE)
    # Reuse the actual 3B CC0 scan data, UVs and shader without another import.
    mesh=bpy.data.objects['Croissant'].data
    for j in range(4):
        for i in range(2):
            if i==1 and j==3:continue
            place('Croissant au beurre',mesh,T@at((i-.5)*.188,.105+j*.124+rand(-.008,.008),.069,rand(-.28,.26)+pi*((i+j)%2))@scale(rand(.77,.891)),FOOD)
    for j in range(3):
        for i in range(3):
            if j==0 and i==2:continue
            k=(i+j)%2
            linked('Chocolatine '+str(k),lambda q:lamination(q,k),T@at(.119*(i-1)+rand(-.004,.004),-.458+j*.163+rand(-.007,.007),.067,rand(-.25,.25)+pi*(i%2))@scale(rand(.855,1.025)),FOOD)
    for j in range(2):
        for i in range(3):
            for side in (-1,1):
                if i==1 and j==0 and side<0:continue
                k=(i+j)%2
                P=T@at((j-.5)*.181,side*(.114+i*.175),.2385,rand(-.38,.32))
                linked('Dessert plate',plate,P,FOOD)
                linked(('Opéra ' if side<0 else 'Framboise ')+str(k),lambda q:(opera if side<0 else tart)(q,k),P@at(rand(-.003,.003),rand(-.002,.002),.007)@scale(rand(.89,1.005)),FOOD)
    q=Piece('Scattered flakes')
    for j in range(107):
        x,y=rand(-.176,.176),rand(-.252,.252)+rng.choice([-.292,.292])
        q.bead(M['toast' if j%3 else 'almond'],(x,y,.0695),rand(.0007,.0024),rand(.0004,.0018),.00086,n=6)
    q.finish(FOOD,T)
    q=Piece('Serving tongs')
    for i in (-1,1):
        q.tube(M['nickel'],[(0,0,.019),(.012,i*.009,.019),(.093,i*.01,.019),(.158,i*.028,.019)],.0045)
        q.bead(M['gilt'],(.161,i*.029,.018),.028,.004,.017,n=18)
    q.bead(M['gilt'],(.011,0,.019),.007,.014,.019,n=16)
    q.finish(CASE,T@at(-.406,.069,0,pi/2))
