import sys,os,pyarrow as pa,pyarrow.fs as fs,pyarrow.parquet as pq,pyarrow.compute as pc
from concurrent.futures import ThreadPoolExecutor
W,S,E,N=49.72,40.29,50.11,40.52
R='overturemaps-us-west-2/release/2026-12-16.0/theme='
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path='/root/.ccr/ca-bundle.crt') if 'tls_ca_file_path' in (fs.S3FileSystem.__init__.__doc__ or '') else None
if s3 is None:
    try: fs.initialize_s3(tls_ca_file_path='/root/.ccr/ca-bundle.crt')
    except TypeError: pass
    s3=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'])
theme,typ=sys.argv[1].split('/')
files=[f.path for f in s3.get_file_info(fs.FileSelector(f'{R}{theme}/type={typ}')) if f.size]
def one(p):
    f=pq.ParquetFile(s3.open_input_file(p)); md=f.metadata
    if md.num_row_groups==0: return None
    idx={md.row_group(0).column(i).path_in_schema:i for i in range(md.num_columns)}
    k=[idx['bbox.'+a] for a in('xmin','xmax','ymin','ymax')]
    g=[]
    for r in range(md.num_row_groups):
        q=[md.row_group(r).column(i).statistics for i in k]
        if any(x is None or not x.has_min_max for x in q) or (q[0].min<=E and q[1].max>=W and q[2].min<=N and q[3].max>=S): g.append(r)
    out=[]
    for r in g:
        t=f.read_row_group(r); b=t['bbox'].combine_chunks()
        m=pc.and_(pc.and_(pc.less(b.field('xmin'),E),pc.greater(b.field('xmax'),W)),pc.and_(pc.less(b.field('ymin'),N),pc.greater(b.field('ymax'),S)))
        t=t.filter(m)
        if t.num_rows: out.append(t)
    return pa.concat_tables(out) if out else None
with ThreadPoolExecutor(24) as ex: ts=[t for t in ex.map(one,files) if t is not None]
t=pa.concat_tables(ts,promote_options='permissive'); pq.write_table(t,f'raw/{typ}.parquet'); print(typ,t.num_rows,flush=True)
