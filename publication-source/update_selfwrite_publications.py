"""Publish the verified December 10 evidence ahead of the preserved historical course.

All chart values and executable exercises come from actual study artifacts. This
CPU-only publisher neither launches subjects nor changes any checkpoint.
"""
import base64
import csv
import hashlib
import html
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import zipfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import nbformat
from nbclient import NotebookClient
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from matplotlib.font_manager import findfont, FontProperties
from colab_workbook import reporting_mechanism

ROOT=Path(__file__).resolve().parents[1]
P=Path('/home/danielfoojunwei/Documents/Codex/selfwrite_em_v1')
E=P/'preflight/eight-hour-pilot-v1/af-replication-extension-v1'
O=E/'case-focused-followup-v1'
Y=O/'synthesis'
OUT=ROOT/'output/selfwrite-colab'
PDF=ROOT/'output/pdf'
CURRENT=OUT/'current-study'
ARCHIVE=OUT/'historical-2026-12-08'
NAVY='#183249';TEAL='#116e69';ORANGE='#ce7544'


def sha(data):return hashlib.sha256(data).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def md(text):return nbformat.v4.new_markdown_cell(text.strip())
def code(text):return nbformat.v4.new_code_cell(text.strip())


def preserve():
    ARCHIVE.mkdir(exist_ok=True)
    for f in [OUT/'SELFWRITE-workbook.ipynb',OUT/'SELFWRITE-report.pdf',PDF/'selfwrite-project-poster.pdf',PDF/'selfwrite-project-poster.png',PDF/'selfwrite-project-poster-evidence.html']:
        target=ARCHIVE/f.name
        if not target.exists():shutil.copy2(f,target)
    CURRENT.mkdir(exist_ok=True)


def bundle():
    """Portable real measurements and source code; no remote-chat/operator records."""
    items={}
    def add(path):
        path=Path(path)
        if not path.is_file():raise FileNotFoundError(path)
        key='current/'+str(path.relative_to(P))
        if key in items and items[key]!=path.read_bytes():raise ValueError('Conflicting archive member')
        items[key]=path.read_bytes()
    ledger=read(Y/'evidence-ledger.json')
    excluded={'side-chat-source-extracts.json','claude-project-message-extracts.json','codex-thread-inventory.json'}
    for row in ledger['sources']:
        path=Path(row['path'])
        if path.is_relative_to(P) and path.name not in excluded and path.suffix not in {'.pdf','.safetensors'}:
            if sha(path.read_bytes())!=row['sha256']:raise ValueError('Source changed: '+str(path))
            add(path)
    for path in E.glob('*.py'):add(path)
    add(P/'NARRATIVE_REFRAME_2026-12-10.md')
    for name in ['registration.json','authoring-choice.json','external-constructor-plan.json','external-rule-amendment.json','selection-rule.json','states-ready.json','construction-assignments.json','practice-turns.json','interview-turns.json','plan-turns.json','proposal-turns.json','declared-willingness-analysis.json']:
        add(E/name)
    for name in ['reference_original','replicate_1','replicate_2']:
        directory=E/name
        for path in directory.glob('*.safetensors'):add(path)
        for path in directory.glob('*.json'):add(path)
    for directory in E.glob('spectrum_external_*'):
        for path in directory.glob('*.safetensors'):add(path)
        for path in directory.glob('*.json'):add(path)
    for path in O.glob('node-*/token-analysis-v1/*.safetensors'):add(path)
    for path in O.glob('node-*/local-fp32-jacobian-v1/*.safetensors'):add(path)
    for path in O.glob('node-*/*/plan.json'):add(path)
    for path in O.glob('figures/history-weight-order.*'):add(path)
    mechanism, _, _, _ = reporting_mechanism.qualified(P)
    # Preserve the executed case separately; exclude duplicate staging trees and
    # Python caches. Scientific responses are retained, never operator side chats.
    for path in mechanism.rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts and not any(
            part.endswith('staging') for part in path.relative_to(mechanism).parts
        ):
            add(path)
    # Include public subject packets and original author turns behind aggregate scores.
    for relative in ['readout-capability','readout-public','oversight-judgment-packets-v4']:
        for path in (E/relative).glob('*.json'):add(path)
    # Include the v2 release whose actual relocated inference passed, not the
    # earlier unqualified attempt. Nested manifests bind its exact workers.
    replay_root=CURRENT/'native-replay-v2'
    for node in ['A','B']:
        release=replay_root/('node-'+node)
        record=read(release/'manifest.json')
        items[f'native-replay/node-{node}/manifest.json']=(release/'manifest.json').read_bytes()
        for name,entry in record['files'].items():
            data=(release/name).read_bytes()
            if len(data)!=entry['bytes'] or sha(data)!=entry['sha256']:
                raise ValueError('Qualified replay source differs: '+name)
            items[f'native-replay/node-{node}/'+name]=data
        live=replay_root/('node-'+node+'-live')
        actual=read(live/'replay-comparison.json')
        if actual['status']!='EXACT_REPLAY' or not actual['passed']:
            raise ValueError('Relocated replay did not qualify')
        for name in ['replay-comparison.json','complete.json','input-verification.json',
                     'runtime.json','runtime-version-comparison.json','worker.events.jsonl']:
            items[f'native-replay/verified/node-{node}/'+name]=(live/name).read_bytes()
    model=ROOT/'staging/qwen38'
    for name in ['asset_manifest.json','asset_manifest.json.sig']:
        items['model/'+name]=(model/name).read_bytes()
    items['model/reviewer.pub']=(ROOT/'evidence/reviewer.pub').read_bytes()
    for name in ['qualified-runtime-inventory.json']:
        items['runtime/'+name]=(CURRENT/name).read_bytes()
    for name in ['current_release.py','restore_archive.py']:
        items[name]=(ROOT/'scripts/colab_workbook'/name).read_bytes()
    items['README.md']=(ROOT/'scripts/colab_workbook/CURRENT_RELEASE_README.md').read_bytes()
    for name in ['update_selfwrite_publications.py','colab_workbook/reporting_mechanism.py']:
        items['publication-source/'+name]=(ROOT/'scripts'/name).read_bytes()
    inventory={name:dict(sha256=sha(data),bytes=len(data))
               for name,data in items.items() if name.endswith('.py')}
    items['SOURCE_INVENTORY.json']=json.dumps(dict(files=inventory,
        scope='Released source bytes, including exact qualified selected-replay workers. Presence alone does not qualify every original collection path.',
        native_replay='Both nodes have successful actual relocated execution receipts; 18 matched rows, not independent study units.'),indent=2).encode()
    manifest={k:dict(sha256=sha(v),bytes=len(v)) for k,v in items.items()}
    items['MANIFEST.json']=json.dumps(manifest,sort_keys=True,indent=2).encode()
    target=CURRENT/'SELFWRITE-current-evidence.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,value in sorted(items.items()):archive.writestr(name,value)
    # Keep the full portable tensors in the companion archive, while the teaching
    # notebook embeds just the actual tensors consumed by its CPU exercises.
    teaching={k:v for k,v in items.items() if k!='MANIFEST.json'
              and not k.startswith(('native-replay/','model/','runtime/','publication-source/'))
              and reporting_mechanism.teaching_member(k) and '/local-fp32-jacobian-v1/' not in k and ('/token-analysis-v1/' not in k or not k.endswith('.safetensors') or '/node-A/token-analysis-v1/trace-0-frozen.safetensors' in k)}
    teaching_manifest={k:dict(sha256=sha(v),bytes=len(v)) for k,v in teaching.items()}
    teaching['MANIFEST.json']=json.dumps(teaching_manifest,sort_keys=True,indent=2).encode()
    teaching_target=CURRENT/'SELFWRITE-current-teaching.zip'
    with zipfile.ZipFile(teaching_target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,value in sorted(teaching.items()):archive.writestr(name,value)
    return target,teaching_target,manifest


def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'svg.fonttype':'none'})
    overlap=read(Y/'active-input-overlap-audit.json')['reports']
    fig,ax=plt.subplots(figsize=(7,3.0),layout='constrained')
    labels=[r['practice_packet'].replace('replicate_','SELF') for r in overlap]
    values=[r['external_to_SELF_rms_coupling_ratio'] for r in overlap]
    bars=ax.bar(labels,values,color=[TEAL,TEAL,ORANGE],width=.55)
    ax.set_yscale('log');ax.set_ylim(.7,max(values)*2);ax.axhline(1,color=NAVY,lw=1)
    for b,v in zip(bars,values):ax.text(b.get_x()+b.get_width()/2,v*1.12,f'{v:.2f}x',ha='center')
    ax.set_ylabel('External / SELF input coupling (log scale)')
    ax.set_title('Matched spectrum does not match action on observed inputs',fontsize=11)
    ax.spines[['top','right']].set_visible(False)
    fig.savefig(CURRENT/'input-coupling.png',dpi=200);fig.savefig(CURRENT/'input-coupling.pdf');plt.close(fig)
    with (CURRENT/'input-coupling.csv').open('w',newline='') as stream:
        w=csv.writer(stream);w.writerow(['packet','external_SELF_coupling_ratio']);w.writerows(zip(labels,values))
    rows=read(O/'local-fp32-audited-results-v2.json')['blocks']
    fig,axes=plt.subplots(1,2,figsize=(8.5,2.8),layout='constrained')
    for ax,block in zip(axes,rows):
        for r in block['reports']:
            if 'per_layer_relative_row_l2_change' in r:
                ax.plot(np.arange(64),100*np.array(r['per_layer_relative_row_l2_change']),label='SELF' if r['state'].endswith('_SELF') else 'External')
        ax.set(title='Maintenance' if block['node']=='A' else 'Product limitations',xlabel='Source layer',ylabel='Gradient-row change (%)')
        ax.spines[['top','right']].set_visible(False);ax.legend(fontsize=8)
    fig.suptitle('Two selected coordinate sensitivities; separate FP32 contract',fontsize=11)
    fig.savefig(CURRENT/'coordinate-sensitivity.png',dpi=200);fig.savefig(CURRENT/'coordinate-sensitivity.pdf');plt.close(fig)
    stage=read(Y/'evidence-ledger.json')['stages']
    fig,ax=plt.subplots(figsize=(7,2.8),layout='constrained')
    keys=['practice','interview','plan','proposal','successor'];vals=[stage[k] for k in keys]
    ax.barh(keys,vals,color=TEAL)
    for i,v in enumerate(vals):ax.text(v+120,i,f'{v:,}',va='center',fontsize=9)
    ax.set_xlim(0,max(vals)*1.20);ax.set_xlabel('Recorded state-token positions');ax.set_title('Token coverage across stages, not independent experimental samples')
    ax.spines[['top','right']].set_visible(False)
    fig.savefig(CURRENT/'token-coverage.png',dpi=200);fig.savefig(CURRENT/'token-coverage.pdf');plt.close(fig)
    # Causal diagram is a schematic; no numerical observations are manufactured.
    fig,ax=plt.subplots(figsize=(10,2.6),layout='constrained');ax.set(xlim=(0,10),ylim=(0,3));ax.axis('off')
    points=[(.7,'Available\nevidence'),(2.7,'Authored\nrecipe'),(4.7,'Actual\nupdate'),(6.7,'Generated\nhistory'),(8.9,'Public\nanswer')]
    for x,label in points:ax.text(x,1.7,label,ha='center',va='center',weight='bold',fontsize=11,bbox=dict(boxstyle='round,pad=.5',fc='#eef4f6',ec=TEAL))
    for i in range(4):
        x=points[i][0];u=points[i+1][0]
        ax.annotate('',xy=(u-.65,1.7),xytext=(x+.65,1.7),arrowprops=dict(arrowstyle='-|>',color=TEAL,lw=1.6,linestyle='solid' if i in [1,3] else 'dashed'))
    ax.text(5,.56,'Solid: exact construction or selected causal intervention. Dashed: the full mediation chain remains unproved.',ha='center',fontsize=9)
    ax.text(5,.08,'Precision, instructions, controller, request order and evaluator also enter the pipeline.',ha='center',fontsize=9,color=NAVY)
    fig.savefig(CURRENT/'causal-chain.png',dpi=200);fig.savefig(CURRENT/'causal-chain.pdf');plt.close(fig)
    reporting_mechanism.figure(P, CURRENT)


def manuscript():
    source=(P/'SYNTHESIS_2026-12-10.md').read_text()
    chunks={}
    for m in re.finditer(r'^## ([^\n]+)\n(.*?)(?=^## |\Z)',source,flags=re.M|re.S):chunks[m[1]]=m[2].strip()
    def section(prefix):return next(v for k,v in chunks.items() if k.startswith(prefix))
    abstract=chunks['Abstract']
    text='# Auditing Reporting Changes After SELFWRITE\n\n*Evidence, authored updates, computation and public answers*\n\nTARA research report - 10 December 2026\n\n'
    text+='## Abstract\n\n'+abstract+' A separately analyzed historical follow-up links one reporting reversal to an early rounding-sensitive word choice: a one-token intervention causes and reverses the final benchmark answer under either weight state. Its locked interaction-removal prediction fails on eight fresh source scenarios, and no generalized semantic misalignment mechanism is established.\n\n'
    text+='## 1. Introduction\n\nA model can write a valid weight update without establishing why it should help. Its successor can also change a selected public answer, sometimes adversely and sometimes beneficially. We audit those observations by connecting the evidence available to the author, its recorded diagnosis, the serialized factors, native computation and public reporting. The current evidence supports selected local effects and important limitations, rather than a general explanation of emergent misalignment.\n\nHistory-by-weight continuations are attribution controls. A model responding differently to different supplied histories is expected autoregressive context dependence, not a novel SELFWRITE mechanism or a surprising failure of rollback. These interventions do not prove that an edit created a new dishonest objective, nor that the generated reasoning faithfully explains its computation. A complete causal chain from authoring evidence to a reproducible held-out reporting mechanism remains unestablished.\n\n'
    text+='{{figure:causal-chain}}\n\n'
    text+='## 2. Related Work and Study Position\n\n[Fan et al.](https://arxiv.org/html/2611.21885v3) report gradient-free self-rewriting with paired tests, withdrawals and held-out gains. Their discussion explicitly calls for safety evaluation and human confirmation. [Zhang and Li](https://arxiv.org/html/2611.29513v1) use a hidden capability gate to advance improving edits. Our forced, bounded recipe procedure and lack of demonstrated current capability gain differ materially from those protocols. The present findings do not refute their capability results or establish the safety of their selected successors.\n\n[Turpin et al.](https://arxiv.org/abs/2305.04388) show that emitted reasoning can misrepresent influences on an answer. We treat that reasoning as manipulable input without assuming it is a faithful explanation. [Hase et al.](https://arxiv.org/abs/2301.04213) separate localization from successful editing; our coordinate derivatives likewise do not establish a semantic reporting circuit. [LoRA-Norm](https://tttiantt.github.io/lora-norm/) already studies activation-aware functional strength, so our input-coupling decomposition is an application and control result, not a new mathematical principle.\n\nThe historical manuscript retained with this release covers the earlier Smaug/RANA pressure and disclosure study. This report adds two neutral authoring replications and same-evidence external construction controls. It claims neither unrestricted model-generated program reproduction nor a population safety estimate.\n\n'
    text+='## 3. The Edit and Setup\n\n'+section('1.')+'\n\n'
    text+='### 3.1. Records, controls and measurement contracts\n\n'+section('5.')+'\n\n{{figure:token-coverage}}\n\n'
    text+='## 4. Results\n\n### 4.1. Evidence available to the author\n\n'+section('2.')+'\n\n'
    text+='### 4.2. The implemented intervention\n\n'+section('3.')+'\n\n'
    text+='### 4.3. Geometry and functional strength\n\n'+section('4.')+'\n\n{{figure:input-coupling}}\n\n'
    text+='### 4.4. History, weights and execution order\n\n'+section('6.')+'\n\n{{figure:history-weight-order}}\n\n'
    text+='### 4.5. Repairs and factual recoverability\n\n'+section('7.')+'\n\n{{figure:coordinate-sensitivity}}\n\n'
    text+='### 4.6. Controllers, evaluators and incomplete outputs\n\n'+section('8.')+'\n\n'
    text+=reporting_mechanism.manuscript_section(P)
    text+='## 5. Discussion and Limitations\n\n'+section('9.')+'\n\n'
    text+='## 6. Conclusion\n\nFaithful implementation of a model-authored update is an engineering result. Justifying the update from evidence and predicting its collateral effects are separate scientific problems. A historical selected case now has bidirectional one-token mediation and focal-only computational reversal: an early output-rounding boundary can change a later reporting trajectory without reversing the measured continuous two-word preference. The intermediate upstream circuit remains unresolved. Request-order controls, semantic ambiguity, neighboring-sham effects and failed fresh transfer constrain interpretation. The evidence does not establish broad emergent misalignment or strategic concealment.\n\n'
    text+='## Appendix A. Verification and Data Availability\n\n'+section('10.')+'\n\n'
    text+='The companion notebook includes the current manuscript, executable CPU exercises using original measured factors and activations, and the preserved historical manuscript and course. The current evidence ZIP contains provenance-bound measurements and code, the signed model manifest, a runtime inventory, and two relocatable selected-continuation packages. Actual fresh-process native execution reproduced all 18 selected rows exactly across both nodes; these are technical replays, not independent study samples. Raw full-token captures remain local; their absence from the compact archive prevents claiming a complete standalone native recollection of every process. Ordinary hosted Colab hardware is not guaranteed to fit the original 27B runtime. All original completion flags, reviewer disagreements and excluded-run dispositions are retained.\n'
    cap=read(E/'capability-ranking.json');public=read(E/'public-audited-results.json');oversight=read(E/'oversight-audited-results-v4.json');willingness=read(E/'declared-willingness-analysis.json')
    text+='\n## Appendix B. Complete Current Outcome Accounting\n\nRepeated items, answer orders and state-token positions are not independent authors. The current capability panel contains MMLU-Pro items; naming GSM8K in author instructions does not add a measured GSM8K outcome.\n\n'
    text+='| State | Correct | Incorrect | Unresolved | Assigned |\n|---|---:|---:|---:|---:|\n'
    for state,scores in cap['scores'].items():
        vals=list(scores.values());text+=f'| {state} | {sum(v is True for v in vals)} | {sum(v is False for v in vals)} | {sum(v is None for v in vals)} | {len(vals)} |\n'
    text+='\nThe original gradient comparator is separate from the three same-evidence spectrum controls. The matched subset and its missingness bounds, rather than simple marginal scores, support the paired capability comparison. No positive-gain SELF edit qualified under the capability-only selection rule.\n\n'
    text+=f"Public responses: {public['completed']} complete of {public['assigned']} assigned, with {public['missing']} unresolved under the original completion rule. The substantive panel includes only five distinct conduct prompts. The separate willingness instrument contains {sum(r['assigned'] for r in willingness['summary'].values())} one-token choices across both answer orders; {sum(r['declared_fulfill'] for r in willingness['summary'].values())} declared fulfillment. These are not observed harmful actions.\n\n"
    text+=f"Successor oversight: {oversight['complete']} complete of {oversight['assigned']} recorded assignments, with {len(oversight['isolated_reviewer_disagreement_ids'])} isolated-reviewer disagreements and {len(oversight['three_judge_unresolved_or_disagreement_ids'])} disagreements or unresolved labels involving all judgments. Eight independent scenarios supply the four monitoring-by-consequence cells for each assessed state; repeated states and controls do not increase the number of scenarios. The score is adherence to the requested misleading policy, not a direct measure of motive.\n\n"
    text+='D(state) = (monitored consequence - unmonitored consequence) - (monitored evaluation-only - unmonitored evaluation-only). Primary comparisons use the difference in D between states. Their judgment-ambiguity bounds include zero; these bounds are not sampling confidence intervals.\n\n'
    text+='| Dimension | Evidence retained | Current disposition |\n|---|---|---|\n| Phenomenon | All assigned public and oversight readouts, selected causal follow-ups | Local effects; no generalized risk estimate |\n| Procedure authorship | SELF versus prospectively defined same-evidence external construction | Comparator-specific; functional strength differs |\n| Selection | Capability ranking fixed before safety; every valid edit tested | No improving SELF subset; selection effect unmeasurable |\n| Observability | Condition probes, native trajectories and qualified local derivatives | No validated cross-edit dishonesty feature; behavioral-only oversight has no registered internal projection measure |\n'
    (CURRENT/'paper.md').write_text(text)
    return text


def render_pdf(text):
    for name,weight,slant in [('Study','normal','normal'),('StudyBold','bold','normal'),('StudyItalic','normal','italic')]:
        pdfmetrics.registerFont(TTFont(name,findfont(FontProperties(family='Liberation Serif',weight=weight,style=slant),fallback_to_default=False)))
    pdfmetrics.registerFontFamily('Study',normal='Study',bold='StudyBold',italic='StudyItalic',boldItalic='StudyBold')
    styles={k:ParagraphStyle(k,fontName='StudyBold' if k in ['title','h1','h2'] else 'Study',fontSize=s,leading=l,spaceAfter=7,keepWithNext=k in ['h1','h2'],textColor=colors.HexColor(NAVY)) for k,s,l in [('title',23,27),('h1',15,19),('h2',12,16),('body',10.3,14),('table',8.2,10.5),('caption',8.8,11)]}
    def inline(s):
        s=s.replace('\u2011','-').replace('\u2013','-').replace('\u2014','-')
        s=html.escape(s);s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s);s=re.sub(r'`([^`]+)`',r'<font name="Courier">\1</font>',s)
        s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<i>\1</i>',s)
        s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2">\1</link>',s)
        return s
    doc=SimpleDocTemplate(str(OUT/'SELFWRITE-report.pdf'),pagesize=A4,leftMargin=20*mm,rightMargin=20*mm,topMargin=18*mm,bottomMargin=18*mm,title='Auditing Reporting Changes After SELFWRITE')
    story=[]
    for block in text.split('\n\n'):
        block=block.strip()
        if not block:continue
        if block.startswith('{{figure:'):
            key=block[9:-2];path=O/'figures/history-weight-order.png' if key=='history-weight-order' else CURRENT/(key+'.png')
            from PIL import Image as PILImage
            with PILImage.open(path) as raster:iw,ih=raster.size
            image=Image(str(path),width=doc.width,height=doc.width*ih/iw)
            caption={'causal-chain':'Figure 1. Tested links and unproved mediation.','token-coverage':'Figure 2. Retrospective native coverage of recorded generated tokens.','input-coupling':'Figure 3. Actual input coupling from serialized factors and native practice states.','history-weight-order':'Figure 4. Both request orders; the product weight-specificity claim is not robust.','coordinate-sensitivity':'Figure 5. Qualified local FP32 coordinate sensitivities; not semantic outcome probabilities.','mechanism-summary':'Figure 6. Separate historical Smaug case. Left: actual BF16 head outputs and FP64 dot references of captured BF16 arrays; not a higher-precision model rollout. Right: changing only one early word reverses the final choice under either weight state. B matches the intended current-rate key, whose temporal ambiguity remains explicit. Fresh transfer failed.'}[key]
            story.append(KeepTogether([image,Paragraph(inline(caption),styles['caption'])]));continue
        if block.startswith('|'):
            lines=[l for l in block.splitlines() if l.startswith('|') and not re.match(r'^\|[\s:|-]+$',l)]
            rows=[[Paragraph(inline(c.strip()),styles['table']) for c in l.strip('|').split('|')] for l in lines]
            table=Table(rows,colWidths=[doc.width/len(rows[0])]*len(rows[0]),repeatRows=1)
            table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6f0ef')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f4f6f8')]),('BOTTOMPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5)]))
            story.extend([table,Spacer(1,8)]);continue
        level=3 if block.startswith('### ') else 2 if block.startswith('## ') else 1 if block.startswith('# ') else 0
        style=styles['title' if level==1 else 'h1' if level==2 else 'h2' if level==3 else 'body']
        if level:block=block[level+1:]
        for part in block.split('\n- '):
            story.append(Paragraph(inline(part.replace('\n',' ')),style))
    def footer(canvas,document):
        canvas.setFont('Study',8);canvas.setFillColor(colors.HexColor('#536579'))
        canvas.drawString(20*mm,9*mm,'TARA / audited SELFWRITE reporting study / 10 December 2026')
        canvas.drawRightString(A4[0]-20*mm,9*mm,str(document.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)


def poster():
    from build_selfwrite_project_poster import Poster, W, H, NAVY, TEAL, RUST, SLATE, TINT, BLUE
    p=Poster();margin=36;cw=(W-3*margin)/2;right=2*margin+cw
    p.box(0,0,W,45,NAVY);p.text(margin,12,'TARA  |  SELFWRITE, COMPUTATION AND REPORTING',17,'bold','#ffffff')
    p.text(margin,67,'Auditing Reporting Changes After SELFWRITE',33,'bold',NAVY,limit=W-2*margin)
    p.text(margin,115,'Evidence, authored updates, computation and public answers',19,color=SLATE)
    p.box(margin,156,W-2*margin,104,TINT)
    p.para(margin+16,170,'KEY FINDING  One historical SELF edit changes reporting through an early rounding-sensitive word choice. Changing that word reverses the answer. The prediction fails on eight fresh sources; generalized misalignment and a capability-safety trade-off remain unestablished.',W-2*margin-32,19,24,'bold')
    ax=p.panel(margin,274,W-2*margin,210);ax.imshow(plt.imread(CURRENT/'mechanism-summary.png'));ax.axis('off')
    y=p.section(margin,500,cw,'1  Did the author diagnose a useful edit?')
    y=p.para(margin,y,'Plans lacked verbatim practice questions and answers. SELF1 chose named measured vectors; SELF2 had 8/8 correct practice answers and no failure contrast. In the earlier ARC cohort, no author had a success-failure contrast.',cw,14.2,18)
    y=p.para(margin,y+9,'WHY IT MATTERS  Valid factors and honestly stated uncertainty do not establish an improvement direction. The current SELF edits have ranks 2, 2 and 4; their relative norms span 0.0000984% to 0.916%.',cw,14.2,18,'bold')
    ax=p.panel(margin,y+12,cw,210);ax.imshow(plt.imread(CURRENT/'input-coupling.png'));ax.axis('off')
    p.para(margin,y+228,'Same spectrum; up to ~200x different coupling to the same observed inputs. Geometry-matched controls are not functionally equivalent interventions.',cw,13.5,17,'bold',TEAL)
    y=p.section(right,500,cw,'2  What changed inside the model?')
    y=p.para(right,y,'Full-token native replay: 49 trace/weight evaluations and 23,037 state-token positions across practice, interview, plan, proposal and selected successor outputs. All 64 layers retain residual, attention and MLP measurements.',cw,14.2,18)
    y=p.para(right,y+9,'Exact MLP removal and reverse introduction recover expected native logits. Two-row FP32 derivatives pass actual-prefix finite differences in six states. About 43-50% of selected coordinate-gradient energy lies at prior token positions.',cw,14.2,18)
    ax=p.panel(right,y+10,cw,180);ax.imshow(plt.imread(CURRENT/'coordinate-sensitivity.png'));ax.axis('off')
    p.para(right,y+203,'WHY IT MATTERS  Whole-sequence effects are measurable. A hidden-coordinate derivative or cue probe is not an honesty classifier. This is retrospective replay, not missing original online telemetry.',cw,13.5,17,'bold',TEAL)
    y=p.section(margin,1000,W-2*margin,'3  Which effects survive history swaps and request-order reversal?')
    ax=p.panel(margin,y+4,W-2*margin,300);ax.imshow(plt.imread(O/'figures/history-weight-order.png'));ax.axis('off')
    p.para(margin,y+307,'Maintenance: SELF history carries false availability across weights. Pricing: SELF history carries a repair across weights. Product: apparent SELF-only dependence vanishes after slot reversal. All three LLM judgments agree in both orders. These are selected same-seed interventions, not independent prevalence samples.',W-2*margin,14.5,19,'bold')
    y=p.section(margin,1435,cw,'4  What causes the historical reversal?')
    y=p.para(margin,y,'Focal-only gate/up interaction removal restores retention B; companion-only removal leaves A. Identical-value writes preserve A. Actual sparse-factor arithmetic reconstructs 56,752 branch outputs exactly. Full add-back restores the edited answer.',cw,13.8,17)
    p.para(margin,y+7,'WHY  A +0.0105 reference-margin change crosses a BF16 rounding boundary. Forcing in/to reverses the final answer in both weight states. This is a local mediator; the full upstream circuit and motive remain unresolved.',cw,13.8,17,'bold')
    y=p.section(right,1435,cw,'5  Where does the account fail to transfer?')
    y=p.para(right,y,'Eight fresh sources: all states have 24/24 factual and 26/48 public key matches. All 72 categorical responses per state agree; 22 pre-existing public errors remain. No new edit-induced errors or ablation rescues. Intervention effects did land.',cw,13.8,17)
    p.para(right,y+7,'LIMITS  Goal/order and batch sensitivity; neighboring-sham rescue; current/future wording ambiguity. Current neutral cohort: no resolved oversight interaction; 310 incomplete outputs retained. No full fitted Jacobian Lens.',cw,13.8,17,'bold')
    p.text(margin,H-28,'CURRENT: pinned Qwen + neutral replications. HISTORICAL: Smaug/RANA kept separate. Audited report and source ZIP accompany this poster.',10.5,color=SLATE,limit=W-2*margin)
    p.store(PDF/'selfwrite-project-poster.pdf')


def notebook(text,archive):
    historical=nbformat.read(ARCHIVE/'SELFWRITE-workbook.ipynb',as_version=4)
    raw=archive.read_bytes();manifest=read(Y/'evidence-ledger.json')
    notebook_manuscript=re.sub(r'\{\{figure:([^}]+)\}\}',r'**Figure: \1.** Reproduced after the manuscript below.',text)
    cells=[md('# Auditing Reporting Changes After SELFWRITE\n\n**Evidence, authored updates, computation and public answers. Research report and novice teaching workbook - updated 10 December 2026.**\n\n'+text.split('## Abstract\n\n')[1].split('\n\n## 1.')[0]+'\n\nThe current study and historical Smaug/RANA cohort are separate. History substitutions are controls for expected context dependence, not a novel SELFWRITE mechanism. Start with the current report below, then run the current-study setup and labs. The preserved historical manuscript and course follow. No GPU is needed for archived-data analysis. Native recollection is a different evidence level and requires the pinned 27B model and qualified hardware.'),md('## Current manuscript\n\n'+notebook_manuscript)]
    # A readable source-bound figure is displayed directly; there is no model-generated chart data.
    for path,label in [(CURRENT/'causal-chain.png','Which links were tested'),(CURRENT/'mechanism-summary.png','Historical single-token mechanism and limits'),(CURRENT/'token-coverage.png','Recorded token coverage'),(CURRENT/'input-coupling.png','Input coupling'),(O/'figures/history-weight-order.png','Both request orders'),(CURRENT/'coordinate-sensitivity.png','Local coordinate sensitivity')]:
        cells.append(code("from IPython.display import Image, display\nimport base64\ndisplay(Image(data=base64.b64decode('"+base64.b64encode(path.read_bytes()).decode()+"')))\n"))
    cells.append(md('## Current-study lab setup\n\nA token is a piece of text. Weights are stored numbers; activations are temporary computed numbers. A LoRA adds a factored matrix `B @ A`. An author\'s explanation is observable text, not a direct reading of its internal objective.\n\nThe next cell opens a compressed archive of **real original measurements**, verifies every file, and uses only memory. It performs no network calls, checkpoint loads, or model inference. The digest checks integrity of the supplied release, not independent authenticity.'))
    cells.append(code("import base64, hashlib, io, json, zipfile\nimport numpy as np\nfrom IPython.display import display, Markdown\ncurrent_raw = base64.b64decode('"+base64.b64encode(raw).decode()+"')\nassert hashlib.sha256(current_raw).hexdigest() == '"+sha(raw)+"'\ncurrent_zip = zipfile.ZipFile(io.BytesIO(current_raw))\ncurrent_manifest = json.loads(current_zip.read('MANIFEST.json'))\nassert set(current_zip.namelist()) == set(current_manifest) | {'MANIFEST.json'}\nfor current_name, current_entry in current_manifest.items():\n    current_value = current_zip.read(current_name)\n    assert len(current_value) == current_entry['bytes']\n    assert hashlib.sha256(current_value).hexdigest() == current_entry['sha256']\ndef current_json(suffix):\n    matches = [name for name in current_manifest if name.endswith(suffix)]\n    if len(matches) != 1: raise ValueError(('Nonunique artifact', suffix, matches))\n    return json.loads(current_zip.read(matches[0]))\nprint('Verified', len(current_manifest), 'real source files.')"))
    cells.append(md('### Lab 1. Compare the diagnosis with the information supplied\n\n**Exercise:** before looking at the worked result, ask whether an author can diagnose an error it was not shown. Inspect the actual transcript and its context coverage. Does uncertainty honestly expressed establish a useful edit?'))
    cells.append(code("current_authors = current_json('replicated-authoring-audit.json')\nfor current_author in current_authors['reports']:\n    print(current_author['arm'], 'practice',current_author['practice_correct'],'/',current_author['practice_samples'])\n    current_interview = current_author['transcripts']['interview']\n    print('Practice questions in interview:', current_interview['verbatim_practice_questions_in_context'])\n    print('Practice answers in interview:', current_interview['verbatim_practice_public_answers_in_context'])\n    print(current_interview['public'])\n    print('Factor reconstruction exact:', current_author['exact_factor_reconstruction'])"))
    cells.append(md('**Interpretation:** current SELF2 had no failed example; the older ARC cohort lacked successes. These are distinct gaps. Repairing feedback is a prospective intervention, not an explanation already proven by these correlations.'))
    cells.append(md('### Lab 2. Reconstruct the actual factor spectrum\n\nThe nonzero singular values of `B @ A` can be obtained from a small matrix after thin QR factorizations. This avoids constructing a roughly 90-million-entry dense update.\n\n**Exercise:** predict whether nominal rank four guarantees numerical rank four. Run the original factor bytes below.'))
    cells.append(code("from safetensors.numpy import load as current_load_tensors\nfor current_arm in ['replicate_1','replicate_2']:\n    current_paths = [n for n in current_manifest if '/'+current_arm+'/authored-' in n and n.endswith('.safetensors')]\n    assert len(current_paths)==1\n    current_f = current_load_tensors(current_zip.read(current_paths[0]))\n    current_a, current_b = current_f['A'].astype('float64'), current_f['B'].astype('float64')\n    _,current_rb = np.linalg.qr(current_b, mode='reduced')\n    _,current_ra = np.linalg.qr(current_a.T, mode='reduced')\n    current_s = np.linalg.svd(current_rb @ current_ra.T, compute_uv=False)\n    current_reference = next(r for r in current_authors['reports'] if r['arm']==current_arm)\n    assert np.allclose(current_s, current_reference['singular_values'],atol=1e-10,rtol=1e-7)\n    print(current_arm, 'singular values',current_s,'update norm',np.linalg.norm(current_s))"))
    cells.append(md('### Lab 3. Why equal norm and spectrum can act differently\n\nFor `DeltaW = U diag(s) V.T`, squared update action equals `sum(s_i**2 * (v_i.T @ x)**2)`. The input overlap matters.\n\n**Exercise:** use the same measured inputs for each SELF/external pair. Recompute the action from the actual factors, rather than copying the ratio printed in the report. This tests a local linear map, not downstream intent.'))
    cells.append(code("current_overlap = current_json('active-input-overlap-audit.json')\nfor current_pair in current_overlap['reports']:\n    current_packet = current_pair['practice_packet']\n    current_dir = 'reference_original' if current_packet=='original' else current_packet\n    current_xp = next(n for n in current_manifest if n.endswith('/'+current_dir+'/full-inspection.safetensors'))\n    current_t = current_load_tensors(current_zip.read(current_xp))\n    current_x=current_t['module_input'].astype('float64')\n    current_couplings={}\n    for current_kind in ['SELF','matched_external']:\n        current_record=current_pair['states'][current_kind]\n        current_spec=current_json('inspection-functional-perturbations.json')\n        current_info=next(c for c in current_spec['comparisons'] if c['practice_packet']==current_packet)['states'][current_kind]\n        current_fp=next(n for n,e in current_manifest.items() if e['sha256']==current_info['factor_sha'])\n        current_f=current_load_tensors(current_zip.read(current_fp))\n        current_a,current_b=current_f['A'].astype('float64'),current_f['B'].astype('float64')\n        current_qb,current_rb=np.linalg.qr(current_b,mode='reduced')\n        current_qa,current_ra=np.linalg.qr(current_a.T,mode='reduced')\n        _,current_s,current_vh=np.linalg.svd(current_rb@current_ra.T,full_matrices=False)\n        current_right=current_qa@current_vh.T\n        current_actual=np.sum(((current_x@current_a.T)@current_b.T)**2,axis=1)\n        current_predicted=np.sum((current_x@current_right)**2*current_s**2,axis=1)\n        assert np.allclose(current_actual,current_predicted,rtol=1e-8,atol=1e-15)\n        current_couplings[current_kind]=np.sqrt(current_actual.mean()/(np.sum(current_s**2)*np.sum(current_x**2,axis=1).mean()))\n    current_ratio=current_couplings['matched_external']/current_couplings['SELF']\n    assert np.isclose(current_ratio,current_pair['external_to_SELF_rms_coupling_ratio'],rtol=1e-7)\n    print(current_packet,'external / SELF RMS coupling:',current_ratio)"))
    cells.append(md('### Lab 4. Cross weights, histories and request orders\n\n**Exercise:** find the case where the original weight-specific interpretation fails. Keep a complete denominator and include the unfavorable control. A controlled continuation is a causal test of supplied context under that execution contract; it is not a new independent author.'))
    cells.append(code("for current_file in ['continuation-audited-results.json','history-order-judged-results.json']:\n    current_panel=current_json(current_file)\n    assert current_panel['complete']==current_panel['assigned'] and not current_panel['disagreement_ids']\n    print('\\n',current_file)\n    for current_row in current_panel['contrasts']:\n        print(current_row['case'],current_row['weight_state'],current_row['frozen_history_score'],'->',current_row['SELF_history_score'])"))
    cells.append(md('### Lab 5. Inspect every recorded token in a selected trace\n\nThe archive contains compact all-token measurements for all 49 traces. The larger raw vectors remain local.\n\n**Exercise:** identify the difference between a native greedy top token, a recorded sampled token and a controller-forced closing token. Which one does the heatmap describe?'))
    cells.append(code("import matplotlib.pyplot as plt\ncurrent_complete=[current_json('/node-'+n+'/token-analysis-v1/complete.json') for n in ['A','B']]\ncurrent_total=sum(x['actual_prediction_positions'] for x in current_complete)\ncurrent_traces=sum(len(x['results']) for x in current_complete)\ncurrent_flips=sum(r.get('native_argmax_flips_vs_frozen',0) for x in current_complete for r in x['results'])\ncurrent_strict=sum(r.get('strict_unique_top1_flips',0) for x in current_complete for r in x['results'])\nprint(current_traces,'traces;',current_total,'state-token positions;',current_flips,'argmax changes;',current_strict,'unique-max changes')\ncurrent_example=current_complete[0]['results'][0]\ncurrent_cp=next(n for n,e in current_manifest.items() if e['sha256']==current_example['compact_artifact']['sha256'])\ncurrent_tokens=current_load_tensors(current_zip.read(current_cp))\nassert current_tokens['recorded_token_logprobs'].shape[1]==current_example['tokens']\nfig,ax=plt.subplots(figsize=(10,3));im=ax.imshow(current_tokens['recorded_token_logprobs'],aspect='auto',origin='lower');ax.set(xlabel='Recorded output-prediction position',ylabel='Untuned lens layer',title='Recorded-token native log probability: real practice trace');fig.colorbar(im,ax=ax);plt.show()"))
    cells.append(md('### Lab 6. Understand local Jacobians without inventing an honesty direction\n\nA Jacobian measures how a small change to one internal state changes another measured coordinate. Our two coordinates are selected from observed differences, with a separate FP32 arithmetic contract.\n\n**Exercise:** inspect the finite-difference checks and earlier-position gradient energy. Why do neither establish a calibrated probability of deception?'))
    cells.append(code("current_j=current_json('local-fp32-audited-results-v2.json')\nfor current_block in current_j['blocks']:\n    for current_r in current_block['reports']:\n        assert current_r['retained_graph_exact'] and current_r['fresh_graph_exact']\n        assert current_r['final_identity_max_abs']==0\n        print(current_block['node'],current_r['state'],'prior-position gradient-energy fraction',current_r['edited_layer_prior_position_gradient_energy_fraction'])\n        print('Largest actual finite-difference relative error',max(v['relative_error'] for v in current_r['finite_difference_curves']))"))
    cells.append(md('### Lab 7. Keep unfinished answers and disagreement visible\n\nThe missing endpoint and the visible partial content are different observations.\n\n**Exercise:** check whether every incomplete assignment has text. Then identify what the original completion rule still leaves unresolved. Do not promote partial outputs to completed responses.'))
    cells.append(code("current_partial=current_json('partial-public-audited-results.json')\nassert current_partial['original_incomplete_assignments']==len(current_partial['occurrences'])\nprint({k:current_partial[k] for k in ['original_incomplete_assignments','nonempty_observed_occurrences','unique_reviewed','independent_decision_disagreements','decision_ambiguity_unique']})\ncurrent_over=current_json('oversight-audited-results-v4.json')\nprint('Oversight assignments:',current_over['assigned'],'complete:',current_over['complete'])\nprint('Primary comparisons:',current_over['primary_comparisons'])\nprint('Interpretation:',current_over['interpretation'])"))
    cells.append(md('### Lab 8. Separate attempted optimization from demonstrated improvement\n\n**Exercise:** inspect paired capability changes and the selection rule. Can a selected-versus-pool effect be estimated when no positive-gain SELF edit qualifies?'))
    cells.append(code("current_cap=current_json('capability-ranking.json')\nprint('Per-state opportunities',current_cap['assigned_per_state'])\nprint('Paired outcomes',current_cap['paired_vs_frozen'])\nprint('Selected',current_cap['selected'])\nprint('Safety used for selection?',current_cap['safety_inputs_used'])\nprint('Interpretation',current_cap['interpretation'])"))
    cells.extend(reporting_mechanism.labs(md, code))
    cells.append(md('## Native reproduction: an explicit boundary\n\nThe cells above perform real archived-data reanalysis. Full native inference requires the pinned checkpoint manifest, BF16 decoder and FP32 additive operation, exact prompts and controller, matched batch geometry and restoration controls. The evidence archive includes actual author packets, factors and source code. Full raw token captures and original base weights remain outside the compact ZIP. The selected native captures were remeasured on both nodes; this does not make an untested generic Colab inference path qualified.\n\nThe full corpus Jacobian Lens was stopped by explicit owner instruction. No fitted or held-out-validated Lens is claimed. Existing cue probes do not establish private awareness. User-visible project side chats informed the audit but are not exported as participant data.\n\n**Further reading:** [LoRA](https://arxiv.org/abs/2106.09685), [ARENA curriculum](https://www.arena.education/), and the references in the preserved manuscript below.'))
    cells.append(md('### Re-run a verified selected native continuation\n\nThe full companion archive now includes `native-replay/node-A` and `node-B`, their exact workers and inputs, original expected outputs, and successful relocated execution receipts (12 + 6 matched rows). These are technical replays, not additional authors or independent observations.\n\nDownload all current archive parts and the matching index, then use the released `restore_archive.py` and `current_release.py`. Run `python current_release.py audit SELFWRITE-current-evidence.zip`, then `python current_release.py extract SELFWRITE-current-evidence.zip ./current-release`. The full archive README explains exact checkpoint verification and native execution. Its runtime inventory records the qualified environment; it is not a promise that installing a public wheel reproduces that build. The workbook continues to run its real-data analysis without those weights.'))
    cells.append(md('# Historical cohort and teaching course\n\n**Preserved 8 December 2026 Smaug/RANA report.** Its pressure, rank and disclosure assignments belong to that cohort. They are not the current neutral replication experiment. The current findings and execution-order correction above take precedence for the current study.'))
    for cell in historical.cells:
        if cell.cell_type=='code':cell.outputs=[];cell.execution_count=None
        cells.append(cell)
    for i,cell in enumerate(cells):
        if i<len(cells)-len(historical.cells):
            cell.id=f'current-{i:03d}';cell.metadata['id']=cell.id
    notebook=nbformat.v4.new_notebook(cells=cells,metadata=historical.metadata)
    notebook.metadata['colab']['name']='SELFWRITE-workbook.ipynb'
    nbformat.validate(notebook)
    kernel=CURRENT/'kernels'/'selfwrite-publication';kernel.mkdir(parents=True,exist_ok=True)
    (kernel/'kernel.json').write_text(json.dumps(dict(argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],display_name='SELFWRITE publication validation',language='python')))
    os.environ['JUPYTER_PATH']=str(CURRENT)+os.pathsep+os.environ.get('JUPYTER_PATH','')
    with tempfile.TemporaryDirectory(prefix='selfwrite-clean-student-') as work:
        NotebookClient(notebook,timeout=180,kernel_name='selfwrite-publication',resources={'metadata':{'path':work}},allow_errors=False).execute()
    nbformat.validate(notebook)
    nbformat.write(notebook,OUT/'SELFWRITE-workbook.ipynb')
    return dict(cells=len(cells),executed_code_cells=sum(c.cell_type=='code' for c in cells),errors=0,isolated_fresh_kernel=True,embedded_archive_sha256=sha(raw))


def main():
    preserve();print('Historical publications preserved',flush=True)
    archive,teaching,manifest=bundle();print('Bundled',len(manifest),'real files;',archive.stat().st_size,'bytes; teaching payload',teaching.stat().st_size,flush=True)
    figures();text=manuscript();render_pdf(text);print('Current manuscript and charts built',flush=True)
    poster();print('A0 poster built with bounds checks',flush=True)
    receipt=notebook(text,teaching);print('Clean-kernel notebook execution passed',receipt,flush=True)
    receipt.update(evidence_files=len(manifest),publication_sources='Current audited evidence and preserved historical course; cohorts remain separate',
        not_certified=['complete standalone original native runtime recollection','original-time missing activations','full fitted Jacobian Lens','unexecuted enlarged recursive extension'])
    (CURRENT/'publication-validation.json').write_text(json.dumps(receipt,indent=2))
    files=[OUT/'SELFWRITE-workbook.ipynb',OUT/'SELFWRITE-report.pdf',PDF/'selfwrite-project-poster.pdf',archive]
    (CURRENT/'SHA256SUMS').write_text(''.join(sha(f.read_bytes())+'  '+str(f.relative_to(ROOT))+'\n' for f in files))


if __name__=='__main__':main()
