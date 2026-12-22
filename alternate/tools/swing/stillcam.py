# cameras for the quiet moments, in metres relative to Cheeks (or to SPOT in the city)
import numpy as np
from path import basis
SPOT=np.array([62.,984.,118.]) # a parapet over Central Park South
def look(c,t,roll,lens,**k):c=np.array(c,float);t=np.array(t,float);return dict(c=c,d=t-c,roll=roll,lens=lens,**k)
def still(n):
    if n=='face':return look((.26,.60,.125),(.012,.03,.110),0,95,size=(1000,1000),drone=((9,9,9),(0,0,0)))
    if n=='sit':return look((.115,1.20,.085),(.105,0,.098),0,80,size=(1500,960),drone=((.225,.02,.128),(-3,7,96)))
    if n=='hang':return look((.34,.98,.03),(.018,0,.158),0,118,size=(1000,1500))
    if n=='d':return look((-.150,-.60,.120),(-.140,0,.142),0,24,size=(1920,1080),drone=((-.185,.07,.185),(-5,17,-98)))
    if n=='p':return look((-.040,-.60,.135),(-.030,0,.178),0,24,size=(900,1600),drone=((-.125,.12,.225),(-4,18,-84)))
