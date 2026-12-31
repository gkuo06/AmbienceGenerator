"""Stone on a walnut substrate, inset doors, rails, backed shelving and recessed strips."""
from atelier import *

def retire(s):
    hidden=[]
    furniture=bpy.data.collections['Furniture'].objects
    service=bpy.data.collections['3B | 05  Service'].objects
    for o in list(furniture)+list(service):
        if o.type!='MESH' or o.hide_render:continue
        x,y,z=o.matrix_world.translation
        # Retain the original supported 3B settings at either end and the 3B stools.
        bar=(o.name in furniture and -6.99<x<-4.42 and -3.32<y<2.7 and z<2.96)
        bell=(o.name in service and -5.1<x<-4.89 and 0<y<.71)
        if bar or bell:
            hidden.append(o.name)
            o.hide_render=o.hide_viewport=True
    assert 'Furniture_06601' in hidden and 'Comptoir / bell jar' in hidden
    return sorted(hidden)

def door(q):
    # Face +X. Applied mouldings stepping down into a recessed field.
    q.panel(M['graphite'],(0,0,0),.31,.846,.023,.003)
    for y in (-.132,.132):
        q.panel(M['graphite'],(.015,y,0),.046,.843,.013)
        q.panel(M['gilt'],(.018,y*.802,0),.002,.734,.003)
    for z in (-.394,.394):
        q.panel(M['graphite'],(.015,0,z),.225,.058,.013)
        q.panel(M['gilt'],(.018,0,z*.917),.212,.002,.003)
    q.panel(M['graphite'],(.012,0,0),.189,.702,.01,.004)
    for y in (-.064,.064):
        q.disc(M['gilt'],(.016,y,.267),.011,.006)
        q.disc(M['gilt'],(.02,y,.267),.005,.028)
    q.rod(M['gilt'],(.047,-.08,.267),(.047,.08,.267),.005,n=18)
    for j in (-1,1):q.bead(M['gilt'],(.047,.08*j,.267),.005,n=14)

def millwork():
    q=Piece('Comptoir • inset plinth and marble')
    q.slab(M['graphite'],(-5.05,-.34,.057),.714,4.44,.114,.006)
    q.slab(M['graphite'],(-5.05,-.34,.551),.806,4.6,.875,.006)
    q.slab(M['wood'],(-5.05,-.34,1.045),.874,4.68,.114,.007,grain=1)
    q.slab(M['gilt'],(-5.05,-.34,1.082),.881,4.688,.006,.002)
    q.slab(M['verde'],(-5.05,-.34,1.1235),.99,4.78,.043,.005,n=5)
    q.slab(M['gilt'],(-5.05,-.34,1.101),.939,4.73,.004,.0013)
    for i in range(14):
        linked('Fielded door',door,at(-4.634,-.34+(i-6.5)*.32,.55),BAR)
        linked('Fielded door',door,at(-5.466,-.34+(i-6.5)*.32,.55,pi),BAR)
    for j in (-1,1):
        for i in range(2):linked('Fielded door',door,at(-5.05+(i-.5)*.32,-.34+j*2.31,.55,j*pi/2),BAR)
        for k in (-1,1):
            q.slab(M['wood'],(-5.05+.405*j,-.34+2.27*k,.55),.075,.061,.876,.009,grain=2)
    q.rod(M['gilt'],(-4.48,-2.5,.18),(-4.48,1.8,.18),.023,n=32)
    for i in range(5):
        y=-2.5+i*1.075
        q.bead(M['gilt'],(-4.48,y,.18),.028,n=24)
        q.disc(M['gilt'],(-4.63,y,.18),.042,.023)
        q.rod(M['gilt'],(-4.617,y,.18),(-4.48,y,.18),.014)
    q.finish(BAR)
    q=Piece('Dresser • stepped cornice')
    q.slab(M['graphite'],(-6.59,-.35,.506),.642,4.62,1.012,.006)
    for i in range(14):linked('Fielded door',door,at(-6.265,-.35+(i-6.5)*.32,.521),BAR)
    q.slab(M['verde'],(-6.59,-.35,1.0335),.72,4.7,.043,.004,n=5)
    q.slab(M['dark'],(-6.938,-.35,1.991),.115,4.7,1.9,.003,grain=2)
    q.slab(M['wood'],(-6.63,-.35,2.865),.73,4.84,.13,.009,grain=1)
    for h in (2.83,2.89):q.panel(M['gilt'],(-6.263,-.35,h),4.8,.007,.006)
    for y in (-2.665,-1.5,-.35,.8,1.965):
        q.slab(M['wood'],(-6.625,y,2.267),.506,.058,1.07,.004,grain=2)
        q.slab(M['wood'],(-6.353,y,2.267),.046,.078,1.07,.006,grain=2)
        q.panel(M['gilt'],(-6.328,y,2.269),.006,1.04,.005)
    for h in (1.76,2.28,2.778):
        q.slab(M['wood'],(-6.625,-.35,h),.564,4.692,.065,.005,grain=1)
        q.panel(M['gilt'],(-6.34,-.35,h),4.683,.009,.006)
        q.slab(M['pilot'],(-6.386,-.35,h-.033),.017,4.525,.002,.0006)
        for j,y in enumerate((-2.08,-.925,.225,1.38)):
            light('Recessed strip',(-6.386,y,h-.039),(-6.515,y,h-.392),1.01,.025,2.3 if h==1.76 else 1.6,(1,.66,.388))
    q.panel(M['wood'],(-6.857,-1.704,1.452),1.26,.26,.047,.006)
    q.panel(M['gilt'],(-6.83,-1.704,1.452),1.231,.235,.01)
    q.print('plaque',(-6.824,-1.704,1.452),1.206,.217)
    q.finish(BAR)
