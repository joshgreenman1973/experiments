"""Stream the 8.5 GB trade matrix once, keep only the items, years and quantities used."""
import os,sys,zipfile,time,pyarrow as pa,pyarrow.csv as pc,pyarrow.compute as c
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from foods import F,A
S=os.environ.get('FF_RAW',__file__.rsplit('/',2)[0]+'/raw/'); t0=time.time()
items=pa.array(sorted({str(i) for d in {**F,**A}.values() for i in d['trade']})); z=zipfile.ZipFile(S+'tm.zip'); n='Trade_DetailedTradeMatrix_E_All_Data_(Normalized).csv'
cols=z.open(n).readline().decode().strip().replace('"','').split(',')
r=pc.open_csv(z.open(n),read_options=pc.ReadOptions(block_size=1<<25),convert_options=pc.ConvertOptions(column_types={k:pa.string() for k in cols}))
w=None; k=0
for b in r:
    m=c.and_(c.and_(c.is_in(b['Item Code'],items),c.is_in(b['Year'],pa.array(['2022','2023','2024']))),c.is_in(b['Element'],pa.array(['Import quantity','Export quantity'])))
    b=b.filter(m); k+=b.num_rows
    if w is None: w=pc.CSVWriter(S+'tm2.csv',b.schema,write_options=pc.WriteOptions(include_header=False))
    w.write_batch(b)
w.close(); print(k,'rows',round(time.time()-t0),'s')
