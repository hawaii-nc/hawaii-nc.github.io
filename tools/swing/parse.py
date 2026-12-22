# CityGML -> npz: vertices (metres, local origin), polygon starts, surface kind, building index
import zipfile,re,sys,io,numpy as np
area=sys.argv[1];OX,OY=989000.,215500.;F=.3048
z=zipfile.ZipFile('/root/w/dl/DA_WISE_GML.zip').open(f'DA_WISE_GMLs/DA{area}_3D_Buildings_Merged.gml')
P=[];S=[];K=[];B=[];H=[];BIN=[];b=-1;k=0;hole=False;nb=False
for l in io.BufferedReader(z,1<<22):
    if l.startswith(b'<gml:posList'):
        a=np.array(l[13:l.rindex(b'<')].split(),dtype=np.float64).reshape(-1,3)[:-1]
        P.append(a);S.append(len(a));K.append(k);B.append(b);H.append(hole)
    elif l.startswith(b'<bldg:Wall'):k=0
    elif l.startswith(b'<bldg:Roof'):k=1
    elif l.startswith(b'<bldg:Ground'):k=2
    elif l.startswith(b'<bldg:Building '):b+=1;nb=True;BIN.append(0)
    elif l.startswith(b'<gml:interior'):hole=True
    elif l.startswith(b'<gml:exterior'):hole=False
    elif nb and l.startswith(b'<gen:value>'):
        try:BIN[-1]=int(l[11:l.rindex(b'<')])
        except ValueError:pass
        nb=False
v=(np.concatenate(P)-[OX,OY,0])*F
np.savez(f'/root/w/gml/DA{area}.npz',v=v.astype(np.float32),n=np.array(S,np.int32),k=np.array(K,np.int8),b=np.array(B,np.int32),h=np.array(H),bin=np.array(BIN,np.int64))
print(area,len(v),len(S),b+1,v.min(0),v.max(0),np.sum(H))
