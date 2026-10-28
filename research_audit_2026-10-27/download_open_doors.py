from download_public_data import fetch, ROOT
from concurrent.futures import ThreadPoolExecutor
import urllib.request, re, json, urllib.parse
slugs=['academic-level','international-students-primary-source-of-funding','places-of-origin','fields-of-study','leading-institutions','enrollment-trends','academic-level-and-places-of-origin']
results=[]
def collect(slug):
    url='https://opendoorsdata.org/data/international-students/'+slug+'/'
    r=fetch(('documentation/open_doors_'+slug+'.html',url,'documentation',None)); out=[r]
    if r['status']=='downloaded':
        s=(ROOT/r['file']).read_text(errors='replace')
        urls=set(re.findall(r'https://opendoorsdata.org/wp-content/uploads/[^\s\"<>]+?\.(?:xlsx|pdf)',urllib.parse.unquote(s)))
        for u in sorted(urls):
            if any(x in u.lower() for x in ['census','histor','fast-facts']):
                out.append(fetch(('data/open_doors/'+u.rsplit('/',1)[-1],u,'aggregate_data',None)))
    return out
with ThreadPoolExecutor(max_workers=3) as ex:
    for out in ex.map(collect,slugs): results.extend(out)
(ROOT/'open_doors_manifest.json').write_text(json.dumps(results,indent=2))
print(json.dumps([{k:r.get(k) for k in ['file','status','bytes','error']} for r in results],indent=2))
