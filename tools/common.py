import numpy as np,math,shapely,pyarrow.parquet as pq
LON0,LAT0=49.8372,40.3661   # mərkəz: Qız qalası
KX=111320*math.cos(math.radians(LAT0))*1.0012;KZ=111040
TILE=500;CELL=20
MINX,MINZ=-10000,-17000   # şəbəkənin sol-üst küncü
TW,TH=66,51                # tayl sayı (33 x 25.5 km)
GW,GH=TW*25+1,TH*25+1
def xz(c): 
    o=np.empty_like(c);o[:,0]=(c[:,0]-LON0)*KX;o[:,1]=-(c[:,1]-LAT0)*KZ;return o
def load(n):
    t=pq.read_table(f'raw/{n}.parquet');g=shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))
    return shapely.transform(g,xz),t
