"""Validate source containers and produce file-level coverage, not causal estimates."""
from pathlib import Path
import sys, json, zipfile, io, re, csv
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'.deps'))
import pandas as pd
import openpyxl
OUT=ROOT/'audit'; OUT.mkdir(exist_ok=True)
inventory=[]; schemas={}; summaries=[]; dictionary_rows=[]
for p in sorted((ROOT/'data/ipeds').glob('*/*.zip')):
    if '_dict' in p.name:
        try:
            with zipfile.ZipFile(p) as z:
                n=next(n for n in z.namelist() if n.lower().endswith(('.xls','.xlsx')))
                x=pd.ExcelFile(io.BytesIO(z.read(n)))
                sheet=next(s for s in x.sheet_names if s.lower()=='varlist')
                d=x.parse(sheet)
                d.columns=d.columns.str.strip().str.lower()
                for _,row in d.iterrows():
                    dictionary_rows.append(dict(file=str(p.relative_to(ROOT)),year=int(p.parent.name),variable=row.get('varname'),title=row.get('vartitle'),imputation_variable=row.get('imputationvar')))
        except Exception as e: inventory.append(dict(file=str(p.relative_to(ROOT)),status='dictionary_parse_error',error=str(e)))
        continue
    with zipfile.ZipFile(p) as z:
        member=next(n for n in z.namelist() if n.lower().endswith('.csv'))
        raw=z.read(member)
    for encoding in ('utf-8-sig','cp1252','latin1'):
        try:
            decoded=raw.decode(encoding)
            break
        except UnicodeDecodeError: continue
    d=pd.read_csv(io.StringIO(decoded),low_memory=False,dtype={'CIPCODE':str})
    trimmed_empty_fields=False
    if not isinstance(d.index,pd.RangeIndex):
        rows=list(csv.reader(io.StringIO(decoded)))
        width=len(rows[0])
        assert all(len(r)>=width and all(v.strip()=='' for v in r[width:]) for r in rows[1:]), 'Unexpected extra CSV fields: '+p.name
        d=pd.DataFrame([r[:width] for r in rows[1:]],columns=rows[0])
        trimmed_empty_fields=True
    d.columns=d.columns.str.replace('ï»¿','',regex=False).str.replace('\ufeff','',regex=False).str.strip().str.upper()
    year=int(p.parent.name); cols=list(d.columns)
    family=re.sub(r'\d','',p.stem)
    if p.name.startswith('c'): keys=['UNITID','CIPCODE','AWLEVEL','MAJORNUM']
    elif p.name.startswith('ef'): keys=['UNITID','EFALEVEL']
    else: keys=['UNITID']
    keys=[c for c in keys if c in d]
    r=dict(file=str(p.relative_to(ROOT)),family=family,file_year=year,rows=len(d),institutions=int(d.UNITID.nunique()),columns=len(cols),encoding=encoding,trimmed_extra_empty_fields=trimmed_empty_fields,key='|'.join(keys),duplicate_key_rows=int(d.duplicated(keys).sum()),status='parsed')
    inventory.append(r); schemas[str(p.relative_to(ROOT))]=cols
    if p.name.startswith('c'):
        x=d[(pd.to_numeric(d.MAJORNUM,errors='coerce')==1)&(d.CIPCODE.astype(str).str.strip()=='99')]
        if x.empty: x=d[(pd.to_numeric(d.MAJORNUM,errors='coerce')==1)&(pd.to_numeric(d.CIPCODE,errors='coerce')==99)]
        for level,g in x.groupby('AWLEVEL'):
            summaries.append(dict(file_year=year,award_level=level,institutions=g.UNITID.nunique(),nonresident_awards=pd.to_numeric(g.CNRALT,errors='coerce').sum(min_count=1),total_awards=pd.to_numeric(g.CTOTALT,errors='coerce').sum(min_count=1),source_file=str(p.relative_to(ROOT))))
pd.DataFrame(inventory).to_csv(OUT/'ipeds_file_inventory.csv',index=False)
pd.DataFrame(dictionary_rows).to_csv(OUT/'ipeds_variable_dictionary.csv',index=False)
pd.DataFrame(summaries).to_csv(OUT/'ipeds_award_totals_diagnostic.csv',index=False)
(OUT/'ipeds_schemas.json').write_text(json.dumps(schemas,indent=2))
od=[]
for p in sorted((ROOT/'data/open_doors').glob('Census*.xlsx')):
    w=openpyxl.load_workbook(p,read_only=True,data_only=True)
    for s in w:
        rows=list(s.values)
        years=sorted(set(str(v) for row in rows for v in row if isinstance(v,str) and re.fullmatch(r'\d{4}/\d{2}',v.strip())))
        od.append(dict(file=str(p.relative_to(ROOT)),sheet=s.title,title=rows[0][0],rows=s.max_row,columns=s.max_column,year_labels=years))
        if s.title=='Broad Academic Levels':
            series=[]
            for row in rows:
                if isinstance(row[0],str) and re.fullmatch(r'\d{4}/\d{2}',row[0]) and 2009<=int(row[0][:4])<=2026:
                    series.append(dict(academic_year=row[0],undergraduate=row[1],graduate=row[3],nondegree=row[5],opt=row[7],total=row[9],source_file=p.name))
            a=pd.DataFrame(series)
            a['sum_difference']=a[['undergraduate','graduate','nondegree','opt']].sum(axis=1)-a.total
            a.to_csv(OUT/'open_doors_academic_levels_2009_10_to_latest.csv',index=False)
            assert (a.sum_difference.abs()<1e-6).all(), 'Open Doors categories fail reconciliation'
(OUT/'open_doors_workbook_inventory.json').write_text(json.dumps(od,indent=2))
print(json.dumps({'ipeds_data_files':len([r for r in inventory if r['status']=='parsed']),'dictionary_variables':len(dictionary_rows),'dictionary_errors':[r for r in inventory if r['status']!='parsed'],'open_doors_sheets':len(od)},indent=2))
