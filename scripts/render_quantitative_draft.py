"""Render the manuscript Markdown to PDF using Pandoc 3 and Tectonic."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

from common import AUD, ROOT

source = (AUD / 'manuscript_blueprint.md').read_text()
# PDF readers can open the supplements from outside a clone of the repository.
def hosted(match):
    label,target=match.groups()
    if '://' in target or target.startswith('#'):
        return match.group(0)
    path=(AUD/target).resolve()
    if not path.exists():
        raise FileNotFoundError(path)
    return f'[{label}](https://github.com/sane-wu-berkeley/opt-talent-research/blob/main/{path.relative_to(ROOT).as_posix()})'

source=re.sub(r'(?<!!)\[([^\]]+)\]\(([^)]+)\)',hosted,source)
source=source.replace('](figures/production_fee_comparison.png)','](figures/production_fee_comparison.pdf)').replace('](figures/production_institution_shares.png)','](figures/production_institution_shares.pdf)')
# LaTeX numbers figure captions when it lays them out.
source=re.sub(r'!\[Figure \d+\. ', '![', source)
env=dict(os.environ,SOURCE_DATE_EPOCH='1795305600')
with tempfile.TemporaryDirectory() as tmp:
    md=Path(tmp)/'manuscript.md'
    md.write_text(source)
    subprocess.run(['pandoc',str(md),'--pdf-engine=tectonic','--resource-path',str(AUD),
                    '-V','geometry:margin=1in','-V','fontsize=11pt','-V','colorlinks=true',
                    '-V','linkcolor=black','-V','urlcolor=teal','-V','linestretch=1.08',
                    '-M','title-meta=Paying before the job offer','-M','author-meta=Sane Wu',
                    '-o',str(AUD/'manuscript_draft.pdf')],cwd=AUD,env=env,check=True)
