# Facade styles shared by the baked tiles (far) and the real window geometry (near).
# bay,floor: cell size in m; ww,wh: window size as a share of the cell; sill: bottom of window as share; rec: recess depth m;
# mull: (vertical splits, horizontal splits); pier: projecting pier depth m; sp: spandrel darkness (1 = same as wall); r0: glass reflectance
import numpy as np
ST=[
 dict(n='curtain', bay=1.55,floor=4.0,ww=.95,wh=.70,sill=.04,rec=.07,mull=(0,0),pier=.12,sp=.30,r0=.30,wall='metal'),
 dict(n='bronze',  bay=1.50,floor=3.9,ww=.92,wh=.62,sill=.06,rec=.10,mull=(0,0),pier=.18,sp=.16,r0=.20,wall='metal'),
 dict(n='pier',    bay=1.60,floor=3.8,ww=.56,wh=.64,sill=.18,rec=.62,mull=(0,0),pier=0.,sp=.30,r0=.13,wall='stone'),
 dict(n='grid',    bay=1.90,floor=3.7,ww=.70,wh=.58,sill=.24,rec=.42,mull=(0,0),pier=0.,sp=1.,r0=.11,wall='stone'),
 dict(n='ribbon',  bay=1.70,floor=3.6,ww=.96,wh=.44,sill=.32,rec=.16,mull=(0,0),pier=0.,sp=1.,r0=.12,wall='brick'),
 dict(n='prewar',  bay=1.95,floor=3.7,ww=.58,wh=.56,sill=.24,rec=.30,mull=(0,1),pier=0.,sp=1.,r0=.09,wall='stone'),
 dict(n='brick',   bay=2.70,floor=3.1,ww=.42,wh=.54,sill=.26,rec=.24,mull=(0,1),pier=0.,sp=1.,r0=.08,wall='brick'),
]
# linear albedo palettes per style, sampled per building
PAL={
 'curtain':[(.30,.34,.37),(.42,.45,.47),(.20,.25,.28),(.55,.56,.55)],
 'bronze':[(.060,.045,.034),(.035,.036,.040),(.11,.085,.062),(.045,.05,.055)],
 'pier':[(.56,.52,.45),(.60,.57,.51),(.50,.46,.39),(.055,.055,.06),(.44,.42,.38)],
 'grid':[(.52,.49,.43),(.60,.58,.54),(.42,.38,.32),(.35,.30,.25)],
 'ribbon':[(.62,.61,.57),(.55,.52,.46),(.38,.24,.17),(.48,.45,.40)],
 'prewar':[(.54,.48,.38),(.58,.53,.44),(.46,.39,.30),(.40,.30,.22),(.50,.45,.37),(.33,.20,.14)],
 'brick':[(.30,.13,.085),(.36,.18,.115),(.42,.29,.19),(.24,.115,.08),(.50,.42,.31),(.33,.21,.15),(.55,.50,.41)],
}
def pick(year,h,rng):
    if year<1:year=1925 if h<70 else 1975
    if year<1947:
        return 5 if (h>42 or rng.random()<.35) else 6
    if year<1960:return rng.choice([4,3,5],p=[.5,.3,.2]) if h>30 else 6
    if year<1980:return rng.choice([2,1,3,4,0],p=[.34,.24,.2,.17,.05]) if h>45 else rng.choice([4,6])
    if year<1995:return rng.choice([3,0,1,2,4],p=[.28,.3,.2,.12,.1]) if h>40 else rng.choice([4,6])
    return rng.choice([0,1,3],p=[.72,.12,.16]) if h>30 else rng.choice([0,6,4])
