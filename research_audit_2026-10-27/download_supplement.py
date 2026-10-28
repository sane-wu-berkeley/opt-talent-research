from download_public_data import fetch, ROOT
from concurrent.futures import ThreadPoolExecutor
import json
jobs=[]
for r in json.loads((ROOT/'download_manifest.json').read_text()):
    if r['status']!='downloaded' and r['file_year'] in (2024,2025):
        url=r['url'].rsplit('/',1)[0]+'/'+r['url'].rsplit('/',1)[1].upper().replace('.ZIP','.zip').replace('_DICT','_Dict')
        jobs.append((r['file'],url,r['kind'],r['file_year']))
sources={
 'documentation/policy/stem_list_2012.pdf':'https://downloads.regulations.gov/ICEB-2015-0002-0010/content.pdf',
 'documentation/policy/stem_list_2016.pdf':'https://www.ice.gov/sites/default/files/documents/Document/2016/stem-list.pdf',
 'documentation/policy/stem_final_rule_2016.pdf':'https://www.govinfo.gov/content/pkg/FR-2016-03-11/pdf/2016-04828.pdf',
 'documentation/policy/stem_additions_2022.pdf':'https://public-inspection.federalregister.gov/2022-01188.pdf',
 'documentation/policy/cip_help_2020.pdf':'https://nces.ed.gov/ipeds/cipcode/Files/CIP_Help_Document_2020.pdf',
 'literature/clemens_2026.pdf':'https://docs.iza.org/dp18933.pdf',
 'literature/beine_peri_raux_2023.pdf':'https://orbilu.uni.lu/bitstream/10993/57289/1/published%20version%20BPR%202023.pdf',
 'literature/international_student_enrollments_selectivity_2020.pdf':'https://docs.iza.org/dp13730.pdf',
 'literature/kim_2024.pdf':'https://edworkingpapers.com/sites/default/files/ai24-1040.pdf',
 'literature/kwon_lee_monras_2026.pdf':'https://econ-papers.upf.edu/papers/1940.pdf',
 'literature/bound_et_al_appendix.pdf':'https://www.aeaweb.org/articles/materials/12059',
}
for path,url in sources.items(): jobs.append((path,url,'source_document',None))
with ThreadPoolExecutor(max_workers=5) as ex: results=list(ex.map(fetch,jobs))
(ROOT/'supplement_manifest.json').write_text(json.dumps(results,indent=2))
print(json.dumps([{k:r.get(k) for k in ['file','status','bytes','error']} for r in results],indent=2))
