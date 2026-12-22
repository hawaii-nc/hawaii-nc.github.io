# local frame: metres, origin near 6th Ave and 47th St, +Y uptown along the avenues, +X crosstown east
import numpy as np,json,pyproj
OX,OY,F=989000.,215500.,.3048
A=np.radians(29.0) # Manhattan grid bearing
C,S=np.cos(A),np.sin(A)
R=np.array([[C,-S],[S,C]])
T=pyproj.Transformer.from_crs(4326,2263,always_xy=True)
def rot(p):return p@R.T
def ll(lon,lat):
    x,y=T.transform(lon,lat);return rot(np.stack([(np.asarray(x)-OX)*F,(np.asarray(y)-OY)*F],-1))
def polys(name):
    out=[]
    for f in json.load(open(f'/root/w/geo/{name}.json'))['features']:
        g=f['geometry']
        if not g:continue
        for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
            rings=[ll(*np.array(r)[:,:2].T)[:-1] for r in p];out.append((rings,f['properties']))
    return out
