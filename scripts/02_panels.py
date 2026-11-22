"""Build national and annual school panels and reconcile independent IPEDS totals."""
import numpy as np
from common import *
from ipeds_io import load,manifest

m=pd.read_parquet(DATA/'eligibility.parquet')
counts=[];national=[];recs=[];covs=[];base=[];unmapped=[];literal=[]
out=DATA/'school';out.mkdir(exist_ok=True)
forms={
'f1a':['F1B01','F1D01','F1D02','F1C011','F1H02','F1A01','F1B05 F1B06 F1B07','F1C111 F1C121 F1C131'],
'f2':['F2D01','F2B01','F2B02','F2E011','F2H02',None,'F2D12 F2D13 F2D14','F2E071 F2E091 F2E101'],
'f3':['F3D01','F3B01','F3B02','F3E011',None,None,'F3D07 F3D12','F3E041 F3E101']}
def numeric(d,col):
    return pd.to_numeric(d[col],errors='coerce') if col in d else pd.Series(np.nan,index=d.index)
def finances(y):
    blocks=[]
    for form,fields in forms.items():
        cols=set(' '.join(x for x in fields if x).split())
        stem=f'f{str(y-1)[2:]}{str(y)[2:]}_{form}'
        d=load(y,stem,cols|{'UNITID'})
        if d is None: continue
        f=d[['UNITID']].copy()
        for k,col in zip(['tuition','revenues','expenses','instruction','endowment','current_assets'],fields[:6]):
            f[k]=numeric(d,col)
        for k,total,excluded in [('core_revenues','revenues',fields[6]),('core_expenses','expenses',fields[7])]:
            f[k]=f[total].copy()
            for c in excluded.split(): f[k]-=numeric(d,c)
        f['form']=form;blocks.append(f)
    if not blocks:return pd.DataFrame(columns=['UNITID'])
    return pd.concat(blocks,ignore_index=True)
def strict_sum(d,keys,cols):
    g=d.groupby(keys,observed=True,sort=False)[cols]
    return g.sum(min_count=1).where(g.count().eq(d.groupby(keys,observed=True,sort=False).size(),axis=0)).reset_index()
for y in range(2004,2025):
    tot,nr=('CRACE24','CRACE17') if y<=2007 else ('CTOTALT','CNRALT')
    wanted={'UNITID','CIPCODE','MAJORNUM','AWLEVEL',tot,nr,'X'+tot,'X'+nr}
    stem=f'c{y}_a';d=load(y,stem,wanted)
    if d is None:continue
    d=d.rename(columns={tot:'total',nr:'nr','X'+nr:'nr_flag','X'+tot:'total_flag','CIPCODE':'cip','MAJORNUM':'major','AWLEVEL':'rawlevel'})
    for col in ['rawlevel','major','total','nr']: d[col]=numeric(d,col)
    assert not d[['total','nr']].lt(0).any().any() and not (d.nr>d.total).any()
    d['level']=d.rawlevel.replace({10:9,17:9,18:9,19:9})
    d=d[d.level.isin([3,5,7,9,12,15])].copy()
    padded=(d.cip.str.len()==7)&(d.cip.str.strip()=='99')
    literal.append([y,int(padded.sum()),bool(padded.any())])
    d['cip']=d.cip.str.strip()
    detail=d[d.cip.str.fullmatch(r'\d{2}\.\d{4}')].copy()
    keys=['UNITID','cip','rawlevel','major']
    assert not detail.duplicated(keys).any()
    keys=['UNITID','level','major']
    src=strict_sum(d[d.cip=='99'],keys,['nr','total'])
    chk=strict_sum(detail,keys,['nr','total']).merge(src,on=keys,how='outer',indicator=True,suffixes=('','_reported'))
    for v in ['nr','total']:
        delta=chk[v]-chk[v+'_reported']
        recs.append([y,v,delta.count(),int((delta.dropna()!=0).sum()),delta.abs().sum(),(chk._merge=='left_only').sum(),(chk._merge=='right_only').sum()])
    detail['vintage']=2000 if y<2010 else 2010 if y<2020 else 2020
    detail=detail.merge(m,on=['vintage','cip'],how='left',validate='m:1',indicator=True)
    missed=detail[detail._merge=='left_only'].groupby('cip').agg(rows=('major','size'),awards=('total','sum')).reset_index()
    if len(missed):
        missed.insert(0,'year',y);missed['cip']='CIP '+missed.cip;unmapped.append(missed)
    counts.append([y,manifest[stem][1],len(detail),detail.UNITID.nunique(),int((detail._merge=='left_only').sum()),int(padded.sum()),int(d.loc[padded & (d.level==7)&(d.major==1),'total'].sum()),int(detail.loc[(detail.level==7)&(detail.major==2),'total'].sum()),int(detail[['nr','total']].isna().any(axis=1).sum())])
    detail=detail.drop(columns='_merge');detail['year']=y
    # Preserve raw doctorate categories and major order. Combined benchmark computed downstream.
    national.append(strict_sum(detail,['year','cip','rawlevel','level','major'],['nr','total']))
    if y<2010:continue
    hdcols={'UNITID','CONTROL','CCBASIC','C15BASIC','C18BASIC','C21BASIC','NEWID','SECTOR'}
    hd=load(y,f'hd{y}',hdcols)
    if hd is None: hd=detail[['UNITID']].drop_duplicates()
    flag=load(y,f'flags{y}',{'UNITID','IDX_F','PRCH_F','IMP_F','PRCH_C'})
    if flag is not None: hd=hd.merge(flag,how='left',on='UNITID',validate='1:1')
    cc=next((c for c in ['C21BASIC','C18BASIC','C15BASIC','CCBASIC'] if c in hd),None)
    hd['carnegie']=numeric(hd,cc).where(numeric(hd,cc)>0);hd['carnegie_source']=cc
    cv=hd.merge(finances(y),on='UNITID',how='outer',validate='1:1');cv['year']=y;covs.append(cv)
    first=detail[detail.major==1].copy()
    if 2012<=y<=2014:
        z=first[first.level.isin([3,5,7,9])].copy()
        z['eligible_total']=z.total.where(z.s12==True,0).where(z.s12.notna())
        b=strict_sum(z,['UNITID'],['total','nr','eligible_total']);b['year']=y;base.append(b)
    first.to_parquet(out/f'{y}.parquet',index=False)
pd.concat(national).to_parquet(DATA/'national.parquet',index=False)
b=pd.concat(base);bg=b.groupby('UNITID')
baseline=bg[['total','nr','eligible_total']].sum(min_count=3)[bg.size()==3]
baseline['pre_nr']=baseline.nr/baseline.total.where(baseline.total>0)
baseline['pre_stem']=baseline.eligible_total/baseline.total.where(baseline.total>0)
cv=pd.concat(covs,ignore_index=True).merge(baseline[['pre_nr','pre_stem']],on='UNITID',how='left',validate='m:1')
cv.to_parquet(DATA/'covariates.parquet',index=False)
coverage=pd.DataFrame(counts,columns=['year','release','detail rows','schools','unmapped rows','padded rows','padded MA awards (first)','second MA awards','missing counts'])
table('panel_coverage',coverage,'Includes both major orders and the available benchmark degree-level codes. Literal seven-character filtering admits the padded aggregate row in '+', '.join(str(y) for y,n,flag in literal if flag)+'. It fails the 20-year balance requirement. Trimming the padded total restores the independent school-level reconciliation.')
if unmapped: table('unmapped_codes',pd.concat(unmapped),'Observed source labels without a matching six-digit NCES vintage entry. Kept for reconciliation and left unassigned in policy analyses. Award counts include both major orders.')
assert sum(flag for y,n,flag in literal if y<=2023)<20
table('reconciliation',pd.DataFrame(recs,columns=['year','measure','paired','discrepant','sum abs gap','detail only','total only']),'Compares counts within UNITID × harmonized level × major order. Missing keys are counted separately.')
table('finance_coverage',cv.groupby('year')[['UNITID','core_revenues','core_expenses','tuition','instruction','endowment','current_assets','carnegie','pre_nr','pre_stem']].count().reset_index(),'Nonmissing school-level values before regression filters. Current assets are a GASB balance-sheet measure and include noncash assets. No comparable unrestricted cash series is available.')
table('source_members',pd.DataFrame([[k,*v] for k,v in sorted(manifest.items())],columns=['archive','member','release or error','SHA-256']),'Archive and selected release. Single available identifies one member with no RV suffix. Missing inputs do not create zero rows.')
# Materialize the requested school panel with a many-to-one school-year join.
for y in [r[0] for r in counts if r[0]>=2010]:
    p=out/f'{y}.parquet';first=pd.read_parquet(p);n=len(first)
    merged=first.merge(cv[cv.year==y],on=['UNITID','year'],how='left',validate='m:1')
    assert len(merged)==n
    merged.to_parquet(p,index=False)
# Publish unique-key analysis views as physical Parquet files; preserve raw doctorate levels above.
import duckdb
con=duckdb.connect()
con.read_parquet(str(DATA/'national.parquet')).create_view('raw')
bn=con.sql("""select year,cip,level,sum(total) as total,sum(nr) as nr,
 sum(total) filter(where major=1) as total_first,sum(nr) filter(where major=1) as nr_first
 from raw group by all order by year,cip,level""").df()
assert not bn.duplicated(['year','cip','level']).any()
bn.to_parquet(DATA/'national_degree_panel.parquet',index=False)
con.read_parquet([str(out/f'{y}.parquet') for y in coverage.year if y>=2010],union_by_name=True).create_view('s')
keep=['UNITID','year','cip','level']
attrs=['cohort','field','form','tuition','core_revenues','core_expenses','instruction','endowment','current_assets','CONTROL','carnegie','pre_nr','pre_stem']
agg=', '.join('first("'+k+'") as "'+k+'"' for k in attrs)
dest=str(DATA/'institution_degree_panel.parquet').replace("'","''")
con.execute(f"""copy (select UNITID,year,cip,level,sum(total) as total,sum(nr) as nr,{agg}
 from s group by UNITID,year,cip,level order by year,UNITID,cip,level) to '{dest}' (format parquet)""")
