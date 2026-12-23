import urllib.request,io,sys,time
import pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc
U='https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/tge-labs/globalbuildingatlas-lod1/e045_n45_e050_n40.parquet'
class H(io.RawIOBase):
    def __init__(s,u):
        s.u=u;s.p=0;r=urllib.request.urlopen(urllib.request.Request(u,method='HEAD'),timeout=30);s.n=int(r.headers['Content-Length'])
    def readable(s):return True
    def seekable(s):return True
    def seek(s,o,w=0):s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def tell(s):return s.p
    def size(s):return s.n
    def read(s,k=-1):
        if k<0:k=s.n-s.p
        if k==0:return b''
        for t in range(4):
            try:
                r=urllib.request.urlopen(urllib.request.Request(s.u,headers={'Range':f'bytes={s.p}-{s.p+k-1}'}),timeout=60).read();s.p+=len(r);return r
            except Exception as e:time.sleep(1+t);err=e
        raise err
    def readinto(s,b):r=s.read(len(b));b[:len(r)]=r;return len(r)
f=pq.ParquetFile(pa.PythonFile(H(U),mode='r'));print(f.schema_arrow);print(f.metadata.num_rows,f.metadata.num_row_groups,H(U).n/1e6)
g=[]
names=[f.schema_arrow.field(i).name for i in range(len(f.schema_arrow))]
rg=f.metadata.row_group(0)
for i in range(rg.num_columns):c=rg.column(i);print(c.path_in_schema,c.total_compressed_size,c.statistics and (c.statistics.min,c.statistics.max) if 'geom' not in c.path_in_schema else '')
X0,X1,Y0,Y1=49.75,49.93,40.31,40.43
ix={rg.column(i).path_in_schema:i for i in range(rg.num_columns)};sel=[]
for r in range(f.metadata.num_row_groups):
    q=f.metadata.row_group(r);s=lambda k:q.column(ix[k]).statistics
    if s('bbox.xmin').min<X1 and s('bbox.xmax').max>X0 and s('bbox.ymin').min<Y1 and s('bbox.ymax').max>Y0:sel.append(r)
print('hissələr',len(sel),sel[:20],flush=True)
from concurrent.futures import ThreadPoolExecutor
def one(r):
    t=pq.ParquetFile(pa.PythonFile(H(U),mode='r'),metadata=f.metadata).read_row_group(r)
    b=t['bbox'].combine_chunks();m=pc.and_(pc.and_(pc.less(b.field('xmin'),X1),pc.greater(b.field('xmax'),X0)),pc.and_(pc.less(b.field('ymin'),Y1),pc.greater(b.field('ymax'),Y0)));return t.filter(m)
with ThreadPoolExecutor(6) as ex:T=pa.concat_tables([t for t in ex.map(one,sel)])
pq.write_table(T,'raw/gba/baku.parquet');print(T.num_rows)
import numpy as np,collections
h=T['height'].to_numpy();v=T['var'].to_numpy();print(collections.Counter(T['source'].to_pylist()));print('bilinməyən',(h<0).sum());print(np.percentile(h[h>0],[1,10,25,50,75,90,99,99.9]),h.max());print(np.percentile(v[h>0],[10,50,90]))
