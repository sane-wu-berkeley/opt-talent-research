"""Recover published input moments. Raw files stay local; tables report aggregates only."""
from pathlib import Path
import hashlib
import io
import json
import re
import subprocess
import zipfile

import numpy as np
import pandas as pd
from lxml import html
from pypdf import PdfReader

from common import AUD, DATA, IPEDS, TAB, table

RAW = AUD / 'data/calibration'
RAW.mkdir(exist_ok=True)
SOURCES = {
    'perm2024.xlsx': 'https://www.dol.gov/sites/dolgov/files/ETA/oflc/pdfs/PERM_Disclosure_Data_FY2024_Q4.xlsx',
    'funding2026.xlsx': 'https://opendoorsdata.org/wp-content/uploads/2026/11/Census_Primary-Source-of-Funding_OD26_Website.xlsx',
    'processing.pdf': 'https://www.uscis.gov/sites/default/files/document/questions-and-answers/NAFSAFall2024RegionalConferences-USCISCurrentIssuesSessionQandA.pdf',
    'decisions.pdf': 'https://www.uscis.gov/sites/default/files/document/data/i765_application_for_employment_fy23.pdf',
    'weighted.html': 'https://www.govinfo.gov/content/pkg/FR-2025-12-29/html/2025-23853.htm',
    'registration.html': 'https://www.uscis.gov/working-in-the-united-states/temporary-workers/h-1b-specialty-occupations/h-1b-electronic-registration-process',
    'efia2023.zip': 'https://nces.ed.gov/ipeds/datacenter/data/EFIA2023.zip',
    'efia2023_dict.zip': 'https://nces.ed.gov/ipeds/datacenter/data/EFIA2023_Dict.zip',
}
SOC = ['15-1252','15-1211','15-2051','17-2071']
REGIMES = ('low_friction','baseline','high_friction')


def fetch():
    for name,url in SOURCES.items():
        path = RAW / name
        if path.exists():
            continue
        tmp = path.with_suffix('.part')
        timeout = '15' if name.startswith('efia') else '150'
        subprocess.run(['curl','-fLsS','--retry','1','--max-time',timeout,url,'-o',str(tmp)],check=True)
        tmp.replace(path)


def revised(path):
    with zipfile.ZipFile(path) as z:
        files = [n for n in z.namelist() if n.lower().endswith('.csv')]
        name = next((n for n in files if '_rv.' in n.lower()), files[0])
        return pd.read_csv(io.BytesIO(z.read(name)),encoding='latin1',na_values=['.',' '],dtype={'UNITID':str}).rename(columns=lambda c:c.lstrip('ï»¿'))


def wage_inputs():
    columns = 'CASE_NUMBER CASE_STATUS PW_SOC_CODE PW_SKILL_LEVEL MINIMUM_EDUCATION WAGE_OFFER_FROM WAGE_OFFER_UNIT_OF_PAY'.split()
    d = pd.read_excel(RAW/'perm2024.xlsx',usecols=columns,engine='calamine')
    assert d.CASE_NUMBER.is_unique
    # OFLC mixes six-digit SOCs and detailed O*NET extensions such as 15-1252.00.
    d['PW_SOC_CODE'] = d.PW_SOC_CODE.str.extract(r'^(\d{2}-\d{4})(?:\.\d{2})?$',expand=False)
    d = d[d.CASE_STATUS.isin(['Certified','Certified-Expired']) & d.PW_SOC_CODE.isin(SOC) &
          d.PW_SKILL_LEVEL.isin(['Level I','Level II']) & d.WAGE_OFFER_UNIT_OF_PAY.eq('Year')].copy()
    d['monthly'] = pd.to_numeric(d.WAGE_OFFER_FROM,errors='coerce') / 12000
    d = d[d.monthly.gt(0)]
    d['level'] = d.PW_SKILL_LEVEL.map({'Level I':1,'Level II':2})
    groups = d.groupby(['PW_SOC_CODE','MINIMUM_EDUCATION','level']).monthly
    info = groups.agg(n='count',p25=lambda x:x.quantile(.25),median='median',p75=lambda x:x.quantile(.75)).reset_index()
    table('calibration_wages',info,'FY2024 DOL legacy PERM certified decisions including expired certifications. Annual lower offered wage, thousands per month; job minimum degree and prevailing-wage level. Absent cells have no qualifying annual-wage records. A certification is an offer, not realized OPT pay.')
    ma = d[d.MINIMUM_EDUCATION.eq("Master's")][['monthly','level']].sort_values(['monthly','level'])
    ma.to_parquet(RAW/'wage_draws.parquet',index=False)
    return ma


def finance_inputs():
    cov = pd.read_parquet(DATA/'covariates.parquet')
    cells = pd.read_parquet(DATA/'ma_cells.parquet')
    sub = cells[cells.year.isin([2012,2013,2014,2017,2018,2019]) & cells.cohort.isin([0,2008])]
    schools = sub.groupby(['school','field']).year.nunique()
    schools = schools[schools.eq(6)].index.get_level_values('school').unique().astype(str)
    z = cov[cov.year.between(2012,2014) & cov.UNITID.isin(schools) & cov.PRCH_F.eq('-2')].copy()
    z['cap'] = np.arcsinh(z.endowment / z.expenses.where(z.expenses>0))
    g = z.groupby('UNITID')
    valid = g.cap.count().eq(3) & g.form.nunique().eq(1) & g.CONTROL.nunique().eq(1)
    a = g[['cap']].mean().loc[valid].join(g[['CONTROL','form']].last())
    sec = a.groupby(['CONTROL','form']).cap
    a['z'] = (a.cap-sec.transform('mean'))/sec.transform('std').replace(0,np.nan)
    a = a.dropna(subset=['z'])
    a['quartile'] = pd.qcut(a.z,4,labels=['Q1','Q2','Q3','Q4'])
    annual = cov[cov.year.eq(2023) & cov.PRCH_F.eq('-2')].set_index('UNITID')
    fte = revised(RAW/'efia2023.zip')
    fte['UNITID'] = fte.UNITID.astype(str)
    for col in ['FTEUG','FTEGD','FTEDPP']:
        # NCES flag A means not applicable. Preserve any other missing observations.
        fte.loc[fte['X'+col].eq('A'),col] = 0
    fte['fte'] = fte[['FTEUG','FTEGD','FTEDPP']].sum(axis=1,min_count=3)
    ic = revised(IPEDS/'2022/ic2022_ay.zip').set_index('UNITID')
    f = a.join(annual[['tuition','expenses','revenues','instruction','endowment','current_assets']]).join(fte.set_index('UNITID').fte).join(ic[['TUITION7','FEE7']])
    f['capacity_ratio'] = np.sinh(f.cap)
    f['endow_exp'] = f.endowment/f.expenses.where(f.expenses>0)
    f['asset_exp'] = f.current_assets/f.expenses.where(f.expenses>0)
    f['tuition_share'] = f.tuition/f.revenues.where(f.revenues>0)
    per_fte = f.instruction/f.fte.where(f.fte>0)
    scaler = 2*313.689/304.702/1000
    f['sticker_margin'] = (f.TUITION7+f.FEE7-per_fte)*scaler
    f['net_margin'] = (f.tuition/f.fte.where(f.fte>0)-per_fte)*scaler
    cols = ['capacity_ratio','endow_exp','asset_exp','tuition_share','sticker_margin','net_margin']
    stats = f.groupby('quartile',observed=True)[cols].agg(['count','median'])
    stats.columns = [' '.join(x) for x in stats.columns]
    table('calibration_finance',stats.reset_index(),'Fixed 2012–14 capacity quartiles in the historical continuing-cell sample. Capacity ratio is sinh(mean asinh(endowment/expenses)); remaining measures FY2023 or AY2022–23. Separate finance reporters. Dollar proxies in thousands of 2024 dollars for two years. Sticker uses graduate out-of-state tuition and required fees; net uses all-student net tuition revenue per reported FTE. Both subtract average instruction per FTE; neither identifies marginal costs or realized nonresident tuition. Current assets include noncash assets. Counts vary by item.')
    # Check the historical top-group crosswalk against the original award numerator.
    high = a.index[a.quartile.eq('Q4')]
    obs = cells[cells.year.eq(2019) & cells.cohort.eq(2008)]
    assert obs[obs.school.astype(str).isin(high)].nr.sum()==20427
    return f


def public_inputs():
    fetch()
    ma = wage_inputs()
    f = finance_inputs()
    sheet = pd.read_excel(RAW/'funding2026.xlsx',engine='calamine',header=None)
    start = next(i for i,v in sheet.iloc[1].items() if v=='2025/26')
    graduate = next(i for i in range(start,len(sheet.columns)) if sheet.iloc[2,i]=='Graduate')
    shares = {str(sheet.iloc[i,1]).strip().rstrip('*'):float(sheet.iloc[i,graduate]) for i in [5,6,7,8,11,12,13,14,16]}
    table('calibration_funding',pd.DataFrame(shares.items(),columns=['Primary source','Graduate share (%)']),'IIE Open Doors 2026, AY2025–26, graduate column. Published rounded shares; current employment and university support are different categories.')
    decision = '\n'.join(p.extract_text() for p in PdfReader(RAW/'decisions.pdf').pages)
    rates = {}
    for cat in ['C03B','C03C']:
        line = next(line for line in decision.splitlines() if line.startswith(cat+' '))
        receipts,approved,denied = map(int,line.replace(',','').split()[-3:])
        rates[cat] = dict(receipts=receipts,approved=approved,denied=denied,rate=approved/(approved+denied))
    processing = ' '.join(' '.join(p.extract_text() for p in PdfReader(RAW/'processing.pdf').pages).split())
    assert '1.2 months' in processing and '2.1 months' in processing
    raw = html.fromstring((RAW/'registration.html').read_bytes())
    registrations = []
    for tr in raw.xpath('//tr'):
        values = [' '.join(c.text_content().split()).replace(',','') for c in tr.xpath('./th|./td')]
        if len(values)==6 and re.fullmatch(r'(?:FY )?20\d\d',values[0]):
            fy=int(values[0][-4:])
            if fy<=2026:
                eligible,selected=int(values[2]),int(values[-1])
                registrations.append([fy,eligible,selected,selected/eligible])
    assert registrations[-1][:3]==[2026,343981,120141]
    table('calibration_registration',pd.DataFrame(registrations,columns=['year','eligible registrations','selected registrations','selected / eligible']),'USCIS H-1B electronic registration historical table. Registration counts differ from unique people, petitions approved, and caps. DHS FY2027 wage-specific probabilities are regulatory projections.')
    weighted = (RAW/'weighted.html').read_text(errors='ignore')
    assert all(str(v) in weighted for v in (15.29,30.58,45.87,61.16))
    info = dict(wages=ma.monthly.quantile([.75,.5,.25]).tolist(),wage_n=len(ma),funding=shares,decisions=rates,
                sticker=float(f.sticker_margin.median()),net=float(f.net_margin.median()),
                finance_by_quartile=f.groupby('quartile',observed=True)[['capacity_ratio','sticker_margin','net_margin']].median().T.to_dict(),
                registrations=registrations)
    (RAW/'moments.json').write_text(json.dumps(info,indent=2))
    manifest = []
    for name,url in SOURCES.items():
        digest = hashlib.sha256((RAW/name).read_bytes()).hexdigest()
        manifest.append([name,url,digest])
    table('calibration_sources',pd.DataFrame(manifest,columns=['file','public URL','SHA-256']),'Files used for the November 22, 2026 extraction. Live USCIS pages may change; the historical series is retained in the companion table.')
    return info


if __name__=='__main__':
    print(json.dumps(public_inputs(),indent=2))
