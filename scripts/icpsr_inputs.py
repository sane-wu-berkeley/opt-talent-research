"""Verify ICPSR 248186 V1 inventory, rebuild all count outcomes and test the two policy merges."""
import re
import zipfile
from pathlib import Path
from decimal import Decimal
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from pypdf import PdfReader
from common import AUD,DATA,POL,TAB,digest

V1=AUD/'data/icpsr/248186/V1'
CHECK=AUD/'data/icpsr_checks'
CHECK.mkdir(exist_ok=True)
YEARS=[2008,2011,2012,2016]
LISTS=['nces_cip_codes_rule_2008','stem-list-2011','ICE-stem-list-2012','stemList2016']
KEY=['CIPCODE','AWLEVEL','year']

def render(name,frame,desc):
    (TAB/(name+'.md')).write_text('# '+name.replace('_',' ').capitalize()+'\n\n'+desc+'\n\n'+frame.to_markdown(index=False,disable_numparse=True)+'\n')

def inventory():
    files=['1_program.do','readme.txt','ipeds_main.dta','ipeds_cip_panel_ready.dta']+[f'C{y}_A.dta' for y in range(2004,2024)]+[f'{n}.{ext}' for n in LISTS for ext in ('xlsx','pdf')]
    rows=[]
    for name in files:
        p=V1/name
        if p.suffix=='.dta':
            with pd.read_stata(p,iterator=True,convert_categoricals=False) as r:
                r.read(1);size=r._nobs
        elif p.suffix=='.xlsx':
            with zipfile.ZipFile(p) as z:assert z.testzip() is None
            size='workbook'
        elif p.suffix=='.pdf':size=f'{len(PdfReader(p).pages)} pages'
        else:size='text'
        rows.append([name,p.stat().st_size,size,digest(p)])
    assert set(files)<={p.name for p in V1.iterdir()}
    render('icpsr_inventory',pd.DataFrame(rows,columns=['File','Bytes','DTA rows or format','Local SHA-256']),'All 32 expected V1 files. Integrity checks use container readability and downstream data comparisons. Hashes identify this local copy.')

def counts(author):
    """Read the rename statements as data and independently regenerate every national count."""
    source=(V1/'1_program.do').read_text()
    blocks=re.findall(r"if `t'[^\n]*?\{(.*?)\n\s*\}",source,re.S)[:3]
    assert len(blocks)==3
    keys=['CIPCODE','AWLEVEL']
    cols=[c for c in author if re.fullmatch(r'(?:total|natam|black|hisp|white|twomore|unkn|nra|asian)_[tmw]',c)]
    pieces=[];detailed=0
    for y in range(2004,2024):
        block=blocks[0 if y<=2007 else 1 if y<=2010 else 2]
        names=dict(re.findall(r'\brename\s+(\w+)\s+(\w+)',block))
        add=re.findall(r'gen\s+(\w+)\s*=\s*(\w+)\s*\+\s*(\w+)',block)
        zero=re.findall(r'gen\s+(\w+)\s*=\s*0',block)
        req=set(keys)|set(names)|{n for _,a,b in add for n in (a,b)}
        raw=pd.read_stata(V1/f'C{y}_A.dta',columns=sorted(req),convert_categoricals=False)
        raw=raw[raw.CIPCODE.str.len()==7].copy()
        detailed+=len(raw)
        for target,a,b in add:raw[target]=raw[a].astype(float)+raw[b]
        for target in zero:raw[target]=0
        raw=raw.rename(columns=names)
        raw['AWLEVEL']=raw.AWLEVEL.replace({17:9,18:9,19:9,10:9})
        raw=raw[raw.AWLEVEL.isin([3,5,7,9,12,15])]
        part=raw.groupby(keys)[cols].sum().reset_index();part['year']=y;pieces.append(part)
    rebuilt=pd.concat(pieces).set_index(KEY).sort_index()
    given=author.set_index(KEY).sort_index()
    assert list(rebuilt.index)==list(given.index)
    np.testing.assert_array_equal(rebuilt[cols].to_numpy(),given[cols].to_numpy())
    with pd.read_stata(V1/'ipeds_main.dta',iterator=True,convert_categoricals=False) as r:
        r.read(1);assert detailed==r._nobs
    return detailed,len(rebuilt),len(cols)

def full(c):
    return f'{Decimal(str(c)):07.4f}'

def policies(author):
    m=pd.read_parquet(DATA/'eligibility.parquet')
    numeric=[];families=[];summary=[]
    for i,(y,n) in enumerate(zip(YEARS,LISTS)):
        sheet=load_workbook(V1/(n+'.xlsx'),read_only=True,data_only=True).worksheets[0]
        values=[r[1] for r in sheet.values if re.fullmatch(r'\d{1,2}(\.([0-9]{1,4}|XXXX))?',str(r[1]).strip())]
        ws={full(c) for c in values if 'X' not in str(c)}
        fam={c[:2] for c in values if 'X' in str(c)}
        pdf={full(c) for page in PdfReader(V1/(n+'.pdf')).pages for c in re.findall(r'(?<!\d)(\d{1,2}\.\d{4})(?!\d)',page.extract_text())}
        ref=m[m.vintage==(2000 if y==2008 else 2010)]
        ref=set(ref.loc[ref[f's{str(y)[2:]}'],'cip'])
        if y==2016:ref={c for c in ref if c[:2] not in ('14','26','27','40')}
        summary.append([y,len(ws),len(pdf),len(ref),', '.join(sorted(fam)) or '—',', '.join(sorted(ref-ws)) or '—',', '.join(sorted(ws-ref)) or '—',', '.join(sorted(pdf-ws)) or '—'])
        numeric.append(ws);families.append(fam)
    render('icpsr_lists',pd.DataFrame(summary,columns=['List','Workbook explicit','Deposited PDF explicit','Our explicit','Workbook wildcard','Only ours','Only workbook','PDF absent in workbook']),'All literal degree codes normalized to six digits. The 2016 wildcard groups are listed separately.')
    # The do-file converts any xx.0000 to a two-digit family. The first merge contains
    # zeros for other years. Stata merge, update fills missings, preserving those zeros.
    broad=[fam|{c[:2] for c in ns if c.endswith('.0000')} for ns,fam in zip(numeric,families)]
    anyfamily=set.union(*broad)
    codes=author[['CIPCODE','cstreat']].drop_duplicates().set_index('CIPCODE')
    assert codes.index.is_unique
    for c,actual in codes.cstreat.items():
        flags=[c[:2] in fam if c[:2] in anyfamily else c in ns for fam,ns in zip(broad,numeric)]
        cohort=next((y for y,v in zip(YEARS,flags) if v),0)
        assert actual==cohort,(c,actual,cohort)
    m=m[m.vintage==2010].copy()
    m['literal_workbook']=m.cip.map(lambda c:next((y for y,ns,fs in zip(YEARS,numeric,families) if c in ns or c[:2] in fs),0))
    m=m.merge(codes.reset_index().rename(columns={'CIPCODE':'cip','cstreat':'deposit'}),on='cip',how='inner')
    m['deposit']=m.deposit.astype(int)
    render('icpsr_cohort_matrix',pd.crosstab(m.cohort,m.deposit).rename_axis('ours / deposited').reset_index(),'Observed raw CIP codes that are valid in CIP 2010, one row per field before the balance filter. Zero = no listing in the four lists.')
    disagreement=m[m.cohort!=m.deposit][['cip','deposit','literal_workbook','cohort','c00']].copy()
    disagreement.to_parquet(CHECK/'disagreements.parquet',index=False)
    m.to_parquet(CHECK/'classification.parquet',index=False)
    render('icpsr_disagreements',disagreement,'Every discrepancy on the comparison universe. Literal workbook respects explicit xx.0000 entries and genuine wildcard families. Our column (cohort) uses NCES lineages.')
    return len(m),len(disagreement)

if __name__=='__main__':
    inventory()
    a=pd.read_stata(V1/'ipeds_cip_panel_ready.dta',convert_categoricals=False)
    print('Source rows, reconciled cells, count columns:',counts(a),flush=True)
    print('Classification comparison:',policies(a))
