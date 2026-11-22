"""Recover dated lists and NCES code lineages; never distribute a split by weight."""
import html
import re
import urllib.parse
import urllib.request
from collections import defaultdict
from pypdf import PdfReader
from common import *

urls = {
    "stem_2008_appendix.pdf":"https://adhe.edu/File/2010_STEM_Report.pdf",
    "stem_list_2011.pdf":"https://www.aila.org/aila-files/83AF8E33-7603-4DEA-B15E-591BDAC16165/11051363.pdf",
    "stem_list_2012.pdf":"https://www.ice.gov/sites/default/files/documents/Document/2014/stem-list.pdf",
    "stem_list_2016.pdf":"https://www.ice.gov/sites/default/files/documents/stem-list-archived.pdf",
    "crosswalk_0010.csv":"https://nces.ed.gov/ipeds/cipcode/Files/Crosswalk2000to2010.csv",
    "crosswalk_1020.download":"https://nces.ed.gov/ipeds/cipcode/resources.aspx?y=56"}
for name,url in urls.items():
    if (POL/name).exists(): continue
    payload=None
    if name.endswith(".download"):
        page=urllib.request.urlopen(url,timeout=15).read().decode()
        fields={k:html.unescape(v) for k,v in re.findall(r'<input type="hidden" name="([^"]+)"[^>]*?value="([^"]*)"',page)}
        fields.update(__EVENTTARGET='ctl00$ctl00$CIPContent$ContentPlaceHolder1$LinkButton_CurrentExcelCrosswalk',__EVENTARGUMENT='')
        payload=urllib.parse.urlencode(fields).encode()
    (POL/name).write_bytes(urllib.request.urlopen(url,data=payload,timeout=15).read())

graph=defaultdict(set)
edges=[]
for fname,old,new in [('crosswalk_0010.csv',2000,2010),('crosswalk_1020.download',2010,2020)]:
    a=pd.read_csv(POL/fname,encoding="latin1",dtype=str).fillna("")
    for _,r in a.iterrows():
        x=r[f'CIPCode{old}'].strip('=" '); y=r[f'CIPCode{new}'].strip('=" ')
        full=lambda c: bool(re.fullmatch(r'\d{2}\.\d{4}',c))
        if not(full(x) or full(y)): continue
        if full(x): graph[(old,x)]
        if full(y): graph[(new,y)]
        if full(x) and full(y):
            graph[(old,x)].add((new,y));graph[(new,y)].add((old,x))
        edges.append((old,x,new,y,r.Action,r[f'CIPTitle{new}']))
edge=pd.DataFrame(edges,columns=['from_year','source','to_year','target','action','instruction'])
edge.to_parquet(DATA/'crosswalk_edges.parquet',index=False)
lists={}
for year,name in zip((2008,2011,2012,2016),list(urls)[:4]):
    pages=PdfReader(POL/name).pages
    pages=pages[16:19] if year==2008 else pages
    txt='\n'.join(p.extract_text() for p in pages)
    if year==2008:
        assert 'Updated September 25, 2008' in txt and 'Actuarial Science' in txt
        rows=re.findall(r'^\s*(\d{1,2})\s+(\d{1,2}(?:\.\d{1,4})?)\s+',txt,re.M)
        assert ('15','15') in rows
        codes={f"{float(c):07.4f}" for fam,c in rows if fam==str(int(float(c)))}
    else:
        codes={f'{float(c):07.4f}' for c in re.findall(r'(?<!\d)(\d{1,2}\.\d{4})(?!\d)',txt)}
    lists[year]=codes
assert len(lists[2012])==422 and len(lists[2016])==220
core={'14','26','27','40'}
seen=set();rows=[];amb=[]
for node in sorted(graph):
    if node in seen: continue
    comp={node};todo=[node]
    while todo:
        extra=graph[todo.pop()]-comp;todo.extend(extra);comp.update(extra)
    seen.update(comp)
    bins={v:sorted(c for t,c in comp if t==v) for v in [2000,2010,2020]}
    ambiguous=any(len(cs)>1 for cs in bins.values())
    if ambiguous: amb.append(' / '.join(', '.join(cs) or '—' for cs in bins.values()))
    c0=next(iter(bins[2000]),''); c1=next(iter(bins[2010]),'')
    flags=[c0 in lists[2008],c1 in lists[2011],c1 in lists[2012],c1 in lists[2016] or c1[:2] in core]
    reversal=any(i and not j for i,j in zip(flags,flags[1:]))
    cohort=next((yr for yr,yes in zip(lists,flags) if yes),0)
    for v,c in comp:
        rows.append((v,c,c1 or f'{node[0]}:{node[1]}',c0,c1,next(iter(bins[2020]),''),ambiguous,reversal,cohort,*flags))
m=pd.DataFrame(rows,columns=['vintage','cip','field','c00','c10','c20','ambiguous','reversal','cohort','s08','s11','s12','s16']).sort_values(['vintage','cip'])
m.to_parquet(DATA/'eligibility.parquet',index=False)
summary=pd.DataFrame([(y,len(v),len(v-{c for yr,c in graph if yr==(2000 if y==2008 else 2010)})) for y,v in lists.items()],columns=['year','explicit codes','outside vintage dictionary'])
table('eligibility_counts',summary,'2016 also covers the four core families.')
deleted=edge[edge.action=='Deleted']
moved=edge[edge.action=='Moved to']
unknown=[(year,c) for year,cs in lists.items() for c in sorted(cs-{k for yr,k in graph if yr==(2000 if year==2008 else 2010)})]
(AUD/'eligibility_crosswalk_audit.md').write_text(
"""# Dated STEM OPT eligibility and CIP crosswalk audit

Independent reconstruction. The 2008 source is the September update of the ICE numerical list reproduced in Appendix F of the Arkansas higher education report (PDF pages 17–19). The April rule names families 11 (excluding 11.06), 14, 15, 26, 27, 29, 40 and 41, plus 51.1401 (MS/PhD) and 52.1304. Use explicit September entries for annual eligibility. Interpret the printed integer 15 as 15.0000 because its title is Engineering Technology, General. Pad shortened decimals to four places. The 2011 ICE document is archived by AILA. The 2012 and 2016 documents come from ICE. In 2016, 14, 26, 27 and 40 are whole families. All other designations use listed codes. First eligibility is a field-level measure. The special 2008 graduate-only designation of 51.1401 requires a degree-specific adjustment for bachelor's analyses.

NCES supplies directed crosswalk rows. We retain explicit moves and unchanged pairs. New or retired codes have an open end. Deleted-code instructions below may suggest several destinations or a broad field. They lack assignment weights. We leave their lineages disconnected. Components with multiple codes in one vintage are excluded from harmonized estimates. We require an observable predecessor for historical comparisons and restrict the duration analysis to the 2010 taxonomy through 2019. A new code can divide an existing reporting category even when NCES gives no explicit split. The crosswalk cannot recover individual institutions' reassignment decisions. The four-list cohort is frozen at 2016 and never represents realized post-2016 eligibility additions.

## Sources and input fingerprints

"""+'\n'.join(f'- [{n}]({u})  SHA-256 {digest(POL/n)}' for n,u in urls.items())+
'\n\n[April 2008 rule](https://www.govinfo.gov/content/pkg/FR-2008-04-08/html/E8-7427.htm)\n\n'+summary.to_markdown(index=False)+
'\n\n## Multi-code components (2000 / 2010 / 2020)\n\n'+('\n'.join('- '+s for s in amb) or 'None.')+
'\n\n## List entries outside the corresponding NCES vintage\n\n'+str(unknown)+
'\n\n## Observed reversals across dated lists (2010 code)\n\n'+', '.join(sorted(m.loc[m.reversal & (m.vintage==2010),'cip']))+
'\n\n## Deleted codes and official reporting instructions\n\n'+deleted.to_markdown(index=False,disable_numparse=True)+
'\n\n## Explicit six-digit moves\n\n'+moved[['from_year','source','to_year','target']].to_markdown(index=False,disable_numparse=True)+'\n')

v00=m[m.vintage==2000]
family_rule=(v00.cip.str[:2].isin(['11','14','15','26','27','29','40','41']) & ~v00.cip.str.startswith('11.06')) | v00.cip.isin(['51.1401','52.1304'])
uncertain=v00.loc[family_rule!=v00.s08,['cip','c10','cohort']].copy()
with (AUD/'eligibility_crosswalk_audit.md').open('a') as f:
    f.write('\n## April family language versus the September enumeration\n\nApplying the April rule at the family level to the full CIP 2000 dictionary yields '+str(int(family_rule.sum()))+' codes. The September numerical list identifies '+str(int(v00.s08.sum()))+'. Below are all disagreements. The independent benchmark follows the September enumeration. The [national benchmark sensitivity](tables/list_definition_sensitivity.md) drops these lineages from each side. The [archived ICE list](https://www.faegredrinker.com/webfiles/stemlist.pdf) also confirms the full code 15.0000 for Engineering Technology, General.\n\n'+uncertain.to_markdown(index=False,disable_numparse=True)+'\n')
