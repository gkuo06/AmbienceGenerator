"""Translucent foliage, relief veins, wired flowers and thrown stoneware."""
from workshop import *
import workshop as w

def init():
    global leaves,vein,branch,celadon,russet,black,petals,heart
    leaves=[]
    for i,c in enumerate([(.026,.063,.013),(.053,.123,.017),(.092,.159,.024),(.145,.209,.034),(.019,.075,.029)]):
        m=grain('Leaf '+str(i),c,.37,104,.00034,.21)
        n,link,b=tree(m)
        tr=node(n,'BsdfTranslucent',40,-580)
        tr.inputs[0].default_value=(*(v*2 for v in c),1)
        blendN=node(n,'MixShader',285,80)
        blendN.inputs[0].default_value=.225
        link(b.outputs[0],blendN.inputs[1]);link(tr.outputs[0],blendN.inputs[2])
        link(blendN.outputs[0],n['Material Output'].inputs[0])
        n['Material Output'].location=(543,80)
        leaves.append(m)
    vein=mat('Midrib',(.152,.221,.027),.54)
    branch=grain('Olive bark',(.105,.052,.023),.6,88)
    celadon=grain('Celadon glaze',(.087,.214,.174),.26,220)
    black=grain('Ink glaze',(.039,.018,.012),.16,140)
    russet=grain('Oxblood',(.151,.022,.011),.22,112)
    petals=[mat('Garden rose %d'%j,c,.49) for j,c in enumerate([(.61,.072,.097),(.83,.215,.246),(.96,.49,.399),(.945,.648,.434),(.74,.266,.145)])]
    heart=mat('Anther',(.82,.357,.045),.6)
def pot(r,h,m,open_top=True):
    q=Piece('Wheel thrown')
    profile=([(0,0),(.62,0),(.63,.04),(.68,.054),(.96,.83),(.962,.86),(1,.885),(1,.96),(.98,1),(.90,1),(.89,.968),(.88,.83)] if open_top else
             [(0,0),(.49,0),(.51,.06),(.66,.10),(.91,.232),(.98,.326),(1,.424),(.95,.54),(.844,.61),(.53,.71),(.4,.785),(.37,.92),(.41,.965),(.43,.996),(.334,1),(.31,.97),(.31,.88),(.22,.77),(0,.68)])
    q.turn(m,[(u*r,v*h) for u,v in profile],n=52)
    q.ring(w.brass,0,0,h*.933,r*(.999 if open_top else .39),.0024,52)
    if open_top:q.turn(w.soil,[(.9*r,.887*h),(0,.916*h)])
    return q.mesh()
def leaf(q,p,ang,reach,L,wide,curl,m,mid=True):
    # Each blade grows from its petiole. Arch, droop, torsion and lateral folding vary.
    T=at(*p,ang)@axis(-reach,'Y')@axis(rand(-.57,.57),'X')
    sway=rand(-.15,.15)
    def point(t,v):
        k=2*v-1
        wv=wide*max(.0001,sin(pi*t))**.79*(1.20-.36*t)
        return (L*t,k*wv+L*sway*t*t,L*(.16*sin(pi*t)-curl*t*t)+wv*(.175*abs(k)+k*.12*sin(t*9))+.0014*abs(k)*sin(27*t))
    q.patch(m,13,6,point,T=T)
    if mid:q.sweep(vein,[V(point(i/10,.5))+V((0,0,.00051)) for i in range(10)],.00085,5,T=T)
def tree_at(x,y,z,height,seed):
    T=at(x,y,z)
    place('Burnished planter',pot(.26,.44,w.clay if seed%2 else black),T,'06  Foliage')
    q=Piece('Ficus / '+str(seed))
    for i in range(3):
        a=seed+i*2.1
        up=height*(1-i*.172)-.375
        def trunk(t):
            return V((cos(a)*.17*t+.038*sin(t*6+i),sin(a)*.18*t+.021*cos(13*t),.375+up*t))
        q.sweep(branch,[trunk(t/16) for t in range(17)],[.022-.019*t/16 for t in range(17)])
        for j in range(12):
            t=.29+.053*j
            start=trunk(t)
            az=a+j*2.387
            length=rand(.19,.377)*(1.36-.77*t)
            def b(s):
                return start+V((cos(az)*length*s,sin(az)*length*s,.025*sin(pi*s)+.17*s*s))
            q.sweep(branch,[b(l/9) for l in range(10)],[.0078-l*.0007 for l in range(10)],8)
            for k in range(6):
                v=b(.26+.146*k)
                th=az+(-1)**k*rand(.33,1.13)
                leaf(q,v,th,rand(-.42,.94),rand(.111,.211),rand(.037,.065),rand(.14,.48),rng.choice(leaves))
    q.finish('06  Foliage',T)

def runner(x,y,z,k):
    q=Piece('Epipremnum / '+str(k))
    # Roots rest on the cornice and runners fall clear of the shelf fronts.
    q.turn(black,[(0,0),(.091,0),(.103,.034),(.084,.061),(0,.064)])
    for j in range(7):
        side=1 if j%2 else -1
        reach=rand(.22,.96)
        dx=side*rand(.021,.295)
        path=[(0,0,.058)]
        for i in range(12):
            u=i/11
            point=(dx*(1-(1-u)**3)+.038*sin(u*11+j),-.14-.054*sin(u*4+j)-u*.05,.07-reach*u**1.33)
            path.append(point)
            ang=-pi/2+(-1)**(j+i)*rand(.6,1.52)
            leaf(q,point,ang,rand(-1.09,.78),rand(.105,.168),rand(.038,.063),rand(.22,.55),rng.choice(leaves))
        q.sweep(leaves[1],path,.0029,7)
    q.finish('06  Foliage',at(x,y,z))
def flowers(x,y,z,style):
    T=at(x,y,z)
    place('Posy / stoneware',pot(.081,.161,[black,russet,celadon,black][style],False),T,'07  Cut flowers')
    q=Piece('Ranunculus / '+str(style))
    for i in range([16,12,9,14][style]):
        a=i*2.4+style
        r=.13*sqrt(i/16)
        h=.346-.076*(r/.13)**2+rand(-.025,.02)
        v=V((cos(a)*r,sin(a)*r,h))
        q.sweep(leaves[1],[(0,0,.13),(.099*v.x,.099*v.y,.164),v],.002,6)
        leaf(q,v*.61+V((0,0,.032)),a,rand(-.32,.61),rand(.052,.092),.024,.26,rng.choice(leaves),False)
        F=at(*v,a)@axis(rand(.09,.57)+r*3,'Y')
        q.bead(heart,(0,0,.002),.008,T=F,n=8)
        size=rand(.023,.039)
        for j in range(12):
            radius=size*(1-.051*j)
            P=F@axis(j*2.4)
            def pet(t,v):
                k=2*v-1
                return (radius*(.08+.94*t-t*t*.15),radius*(.023+sin(pi*t*.84)**.56)*k*.645,radius*(t*(.35+.112*j)+.15*k*k+.124*sin(6*k)*t*t))
            q.patch(petals[(style+i//3+j//5)%len(petals)],5,4,pet,T=P)
    q.finish('07  Cut flowers',T)
def build():
    for k,(x,y,z,h) in enumerate([(-6.35,-4.7,0,1.71),(6.35,8.05,3.3,1.86),(4.53,4.48,0,1.98),(-5.97,4.38,0,1.66)]):
        tree_at(x,y,z,h,k)
    for k,p in enumerate([(-4.05,5.47,3.0),(3.46,5.47,3.0),(-6.43,-1.02,2.93),(-3.63,8.64,6.52),(3.13,8.64,6.52)]):
        runner(*p,k)
    for i,p in enumerate([(-1.596,-2.82,.80),(2.427,-2.854,.8),(-1.641,.504,.80),(1.969,.44,.8),(-4.91,1.514,1.145)]):
        flowers(*p,i%4)
