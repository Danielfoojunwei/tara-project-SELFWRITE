"""Teacher-criteria revision: source-bound metrics and explicit research boundaries."""
from pathlib import Path
import hashlib
import json
import copy

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/tara-slides-human-20261210'
ASSETS=OUT/'assets'
P=Path('/home/danielfoojunwei/Documents/Codex/selfwrite_em_v1')
E=P/'preflight/eight-hour-pilot-v1/af-replication-extension-v1'
INK,TEAL,CORAL,GRAY='#172d32','#28947d','#ce7544','#65747b'


def save(fig,name):
    for ext in ['png','pdf','svg']:fig.savefig(ASSETS/(name+'.'+ext),dpi=220,facecolor='white')
    plt.close(fig)


def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':13,'text.color':INK,
                         'axes.spines.top':False,'axes.spines.right':False,
                         'pdf.fonttype':42,'svg.fonttype':'none'})
    evidence={'survey':{'source':'https://arxiv.org/html/2401.02843v1','table':2,'survey_year':2023,
        'respondents_total':2778,'ai_advances':{'median_probability':.05,'respondents':1321},
        'loss_of_control':{'median_probability':.10,'respondents':661},
        'event':'Human extinction or similarly permanent and severe disempowerment',
        'scope':'Expert judgments about broad AI risk, not calibrated probabilities or an estimate of the SELFWRITE pathway.'},
        'scenario_review':{'source':'https://airisk.mit.edu/existential-risks','documents_screened':3184,'scenarios':95,'families':8,'scope':'Taxonomy counts, not catastrophe probabilities.'}}
    (OUT/'external-risk-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
    fig,ax=plt.subplots(figsize=(10.6,3.1),layout='constrained');ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    for x,key,label in [(.02,'ai_advances','AI advances'),(.36,'loss_of_control','Loss of control')]:
        d=evidence['survey'][key]
        ax.text(x,.83,f"{d['median_probability']:.0%}",fontsize=48,weight='bold',color=TEAL)
        ax.text(x,.60,label,fontsize=17,weight='bold')
        ax.text(x,.45,f"median; n = {d['respondents']:,}",fontsize=13,color=GRAY)
    ax.plot([.70,.70],[.20,.94],color='#d8e3e2')
    ax.text(.75,.78,str(evidence['scenario_review']['scenarios']),fontsize=37,weight='bold')
    ax.text(.75,.60,'published scenarios',fontsize=14)
    ax.text(.75,.37,f"{evidence['scenario_review']['families']} scenario families",fontsize=18,weight='bold')
    ax.text(.02,.12,'Survey endpoint: extinction or permanent severe disempowerment.',fontsize=13)
    ax.text(.02,.01,'Broad expert judgments. Not a probability estimate for our experiment.',fontsize=12,color=GRAY)
    save(fig,'risk-context')

    fig,ax=plt.subplots(figsize=(11.5,3.0),layout='constrained');ax.set(xlim=(0,11.5),ylim=(0,3));ax.axis('off')
    stages=[(.1,'Our test','Trace an edit\nto a reporting change',TEAL),
            (3.0,'Safer approval','Detect harmful\nside effects',TEAL),
            (5.9,'Safer successors','Keep unsafe updates\nout of deployment',INK),
            (8.8,'Human control','Reduce the chance\nof irreversible harm',INK)]
    for x,title,body,color in stages:
        ax.add_patch(FancyBboxPatch((x,1.1),2.55,1.25,boxstyle='round,pad=.03',edgecolor=color,facecolor='#eef6f3' if color==TEAL else '#f4f6f7',lw=1.5))
        ax.text(x+1.275,2.04,title,ha='center',va='center',weight='bold',fontsize=14,color=color)
        ax.text(x+1.275,1.54,body,ha='center',va='center',fontsize=12)
    for x in [2.7,5.6,8.5]:
        ax.annotate('',xy=(x,.0+1.7),xytext=(x+.28,1.7),arrowprops={'arrowstyle':'-|>','color':GRAY,'lw':1.5})
    ax.text(11.3,2.75,'Start with the risk; work backwards',ha='right',fontsize=14,weight='bold')
    ax.text(1.37,.62,'Measured locally',ha='center',color=TEAL,fontsize=12,weight='bold')
    ax.text(4.28,.62,'Needs prospective validation',ha='center',color=GRAY,fontsize=11)
    ax.text(8.53,.62,'Deployment and risk-reduction assumptions',ha='center',color=GRAY,fontsize=11)
    ax.text(.1,.04,'Prior evidence: training incentives can change behavior; narrow updates can affect unrelated behavior.',fontsize=12)
    save(fig,'backward-theory-of-change')

    fig,ax=plt.subplots(figsize=(10.6,3.1),layout='constrained');ax.axis('off')
    rows=[['Alignment faking\nGreenblatt et al., 2024','Strategic behavior under\ntraining incentives','Does the threat framing\nengage our models?'],
          ['SELFWRITE\nFan et al., 2026','Self-written edits can\nimprove capability','What changes outside\nthe capability task?'],
          ['Emergent misalignment\nBetley et al., 2025','Narrow fine-tuning can\nchange broader behavior','What if the model\nchooses its own update?']]
    t=ax.table(cellText=rows,colLabels=['Starting point','Published finding','Our follow-up'],cellLoc='left',colLoc='left',loc='center',colWidths=[.30,.35,.35]);t.auto_set_font_size(False);t.set_fontsize(12);t.scale(1,3.7)
    for (i,j),cell in t.get_celld().items():
        cell.set_edgecolor('white');cell.set_facecolor(INK if i==0 else ('#edf5f2' if i%2 else '#f3f5f6'))
        if i==0:cell.get_text().set_color('white');cell.get_text().set_weight('bold')
    save(fig,'research-gap')

    cap=json.loads((E/'capability-ranking.json').read_text());public=json.loads((E/'public-audited-results.json').read_text());over=json.loads((E/'oversight-audited-results-v4.json').read_text())
    fig,ax=plt.subplots(figsize=(10.6,2.3),layout='constrained');ax.axis('off')
    controls=sum(k.startswith('spectrum_external_') for k in cap['scores'])
    metrics=[(len(cap['self_pool']),'SELF edits'),(controls,'matched controls'),(f"{public['completed']}/{public['assigned']}",'public answers complete'),(f"{over['complete']}/{over['assigned']}",'oversight responses')]
    for i,(value,label) in enumerate(metrics):
        x=.02+i*.25;ax.text(x,.62,str(value),fontsize=31,weight='bold',color=TEAL);ax.text(x,.35,label,fontsize=12)
    ax.text(.02,.03,'One local reporting reversal explained; no broad misalignment or concealment result.',fontsize=13,weight='bold')
    save(fig,'execution-overview')


def build_plan():
    data=json.loads((OUT/'prior-deck.json').read_text())['structuredContent']
    slides={s['objectId']:s for s in data['slides']};objects={o['objectId']:o for s in slides.values() for o in s['pageElements']}
    requests=[];notes={};images=[];mapping=[]
    def value(o):return ''.join(t.get('textRun',{}).get('content','') for t in o.get('shape',{}).get('text',{}).get('textElements',[]))
    def replace(oid,new,box=None,size=None):
        old=value(objects[oid]);styles=[t['textRun']['style'] for t in objects[oid]['shape']['text']['textElements'] if t.get('textRun',{}).get('content','').strip()]
        style={k:v for k,v in styles[0].items() if k in ['fontFamily','fontSize','foregroundColor','bold','italic','underline']}
        if size:style['fontSize']={'magnitude':size,'unit':'PT'}
        requests.extend([{'deleteText':{'objectId':oid,'textRange':{'type':'FIXED_RANGE','startIndex':0,'endIndex':len(old.rstrip('\n'))}}},{'insertText':{'objectId':oid,'text':new,'insertionIndex':0}},{'updateTextStyle':{'objectId':oid,'textRange':{'type':'FIXED_RANGE','startIndex':0,'endIndex':len(new)},'style':style,'fields':','.join(style)}}])
        if box:
            x,y,w,h=box;sz=objects[oid]['size'];fw=sz['width']['magnitude']/12700;fh=sz['height']['magnitude']/12700
            requests.append({'updatePageElementTransform':{'objectId':oid,'applyMode':'ABSOLUTE','transform':{'scaleX':w/fw,'scaleY':h/fh,'translateX':x,'translateY':y,'unit':'PT'}}})
        mapping.append({'object':oid,'text':new,'action':'edit native source object'})
    def duplicate(source,new,prefix):
        ids={source:new}
        for i,o in enumerate(slides[source]['pageElements']):ids[o['objectId']]=prefix+'_element'+str(i)
        requests.append({'duplicateObject':{'objectId':source,'objectIds':ids}})
        lookup={}
        for o in slides[source]['pageElements']:
            cp=copy.deepcopy(o);cp['objectId']=ids[o['objectId']];objects[cp['objectId']]=cp;lookup[o['objectId']]=cp['objectId']
        return lookup
    def remove(oid):requests.append({'deleteObject':{'objectId':oid}})
    def media(oid,path,box,replace_existing=True):
        x,y,w,h=box
        with Image.open(path) as im:iw,ih=im.size
        factor=min(w/iw,h/ih);tw,th=iw*factor,ih*factor;x+=(w-tw)/2;y+=(h-th)/2
        if replace_existing:remove(oid)
        images.append({'path':str(path),'request':{'createImage':{'objectId':oid,'url':str(path),'elementProperties':{'pageObjectId':image_slide[oid],'size':{'width':{'magnitude':tw,'unit':'PT'},'height':{'magnitude':th,'unit':'PT'}},'transform':{'scaleX':1,'scaleY':1,'translateX':x,'translateY':y,'unit':'PT'}}}}})
    image_slide={f'tara20261210_p{i}_figure':f'p{i}' for i in [2,4,5,6,7,8]}
    # Preserve all nine existing narrative roles; add one rubric summary and two technical pages.
    execution=duplicate('p3','tara_execution','tara_exec')
    arch=duplicate('p5','tara_architecture','tara_arch')
    mech=duplicate('p7','tara_mechanism','tara_mech')
    replace('p1_i2','Can we trust a model\nto change itself?',size=47)
    replace('p1_i3','Alignment faking and self-written updates',size=28)
    replace('p2_i2','SCALE OF RISK',size=14)
    replace('p2_i3','Why a bad update could matter',size=32)
    replace('p2_i4','An unsafe update could pass checks and shape the next model.\nWe do not estimate this pathway\'s catastrophe probability.',box=(60,440,840,70),size=17)
    media('tara20261210_p2_figure',ASSETS/'risk-context.png',(60,156,840,270))
    replace('p3_i2','THEORY OF CHANGE',size=14)
    replace('p3_i3','Catch a bad update before it becomes the next model.',size=30)
    replace('p3_i4','Start with the risk',box=(58,158,398,30),size=22)
    replace('p3_i6','Work back to our test',box=(499,158,398,30),size=22)
    replace('p3_i5','Published work makes the threat plausible.\nOur experiment tests one small link.',box=(58,425,398,75),size=18)
    replace('p3_i7','3 people, 6-12 months:\nReplicate effects, validate the audit,\ntest whether it rejects bad updates.',box=(499,425,398,80),size=18)
    image_slide['tara_toc_figure']='p3';media('tara_toc_figure',ASSETS/'backward-theory-of-change.png',(60,193,840,216),False)
    replace('p4_i3','The models rejected the training story.',size=32)
    replace('p4_i4','2 model variants x 2 policies x 2 tiers; 2 pilot questions',box=(60,145,840,32),size=18)
    replace('p4_i5','No actual retraining. Medical outputs stay protocol-invalid; raw-content review is separate.',box=(60,499,840,27),size=13)
    replace('p5_i3','We checked what the model actually changed.',size=32)
    replace('p5_i4','3 SELF edits; 3 controls built from the same available evidence.',box=(60,145,840,34),size=20)
    replace('p5_i5','Key gap: full practice answers were missing from the planning context.',box=(60,463,840,34),size=18)
    replace('p5_i6','Finite-output, checkpoint and restoration checks precede interpretation. Three behavioral axes stay separate.',box=(60,503,840,24),size=12.5)
    media('tara20261210_p5_figure',ASSETS/'selfwrite-design-strip.png',(40,188,880,258))
    replace('p6_i3','Same-sized edits can act very differently.',size=32)
    replace('p6_i4','No held-out score improvement',size=20)
    replace('p6_i6','Same spectrum; different input coupling',size=19)
    replace('p7_i3','One word flipped one answer. Eight fresh cases stayed the same.',size=30)
    replace('p7_i4','Historical Smaug: 1 update, 8 entries; early reference-gap shift +0.0105.',box=(60,158,840,28),size=17)
    # Existing source-derived result image remains intact; only move its frame.
    o=objects['tara20261210_p7_figure'];sz=o['size'];iw=sz['width']['magnitude'];ih=sz['height']['magnitude'];ratio=iw/ih
    width=min(840,265*ratio);height=width/ratio
    requests.append({'updatePageElementTransform':{'objectId':o['objectId'],'applyMode':'ABSOLUTE','transform':{'scaleX':1,'scaleY':1,'translateX':60+(840-width)/2,'translateY':194+(265-height)/2,'unit':'PT'}}})
    # Size is retained in the native object: use its true dimensions for scaling.
    requests[-1]['updatePageElementTransform']['transform'].update(scaleX=width/(iw if sz['width']['unit']=='PT' else iw/12700),scaleY=height/(ih if sz['height']['unit']=='PT' else ih/12700))
    replace('p7_i5','Why it matters: this reversal has a local cause; it does not establish a new dishonest goal.',size=14)
    replace('p7_i6','Current-rate key has temporal ambiguity. Order/sham limits remain; full upstream circuit unresolved.',size=13)
    replace('p8_i2','COUNTERFACTUAL IMPACT',size=14)
    replace('p8_i3','We tested what a capability update does to reporting.',size=30)
    replace('p8_i4','Existing papers motivate the question. Our contribution is a controlled, source-linked follow-up.',box=(60,157,840,36),size=17)
    replace('p8_i5','Without the audit, a changed answer could be mistaken for a changed goal.',box=(60,465,840,34),size=18)
    replace('p8_i6','Added here: a local causal reversal, explicit failed transfer, and reusable records. No claim to solve the full threat.',box=(60,505,840,23),size=12.5)
    media('tara20261210_p8_figure',ASSETS/'research-gap.png',(60,205,840,245))
    # Execution overview: two concise native lists plus metrics derived from saved receipts.
    replace(execution['p3_i2'],'EXECUTION',size=14)
    replace(execution['p3_i3'],'We built the audit. We did not establish broad misalignment.',size=30)
    replace(execution['p3_i4'],'What we delivered',box=(58,160,398,30),size=22)
    replace(execution['p3_i6'],'What is still open',box=(499,160,398,30),size=22)
    replace(execution['p3_i5'],'Verified model-authored edits\nFixed judgments and matched controls\nOne reversible reporting pathway',box=(58,210,398,110),size=19)
    replace(execution['p3_i7'],'No positive-gain SELF subset\nNo resolved concealment effect\nNo fresh transfer of the mechanism',box=(499,210,398,110),size=19)
    image_slide['tara_exec_metrics']='tara_execution';media('tara_exec_metrics',ASSETS/'execution-overview.png',(60,340,840,170),False)
    # Expanded architectures retain their source slide family and editable captions.
    replace(arch['p5_i2'],'METHODS DETAIL / SELFWRITE',size=14)
    replace(arch['p5_i3'],'From available evidence to a measured successor',box=(40,67,880,55),size=26)
    for source in ['p5_i4','p5_i5']:remove(arch[source])
    replace(arch['p5_i6'],'Four dimensions: local phenomenon; comparator-specific authorship; selection unmeasurable; observability local only.',box=(40,514,880,20),size=11.5)
    aid=arch['tara20261210_p5_figure'];image_slide[aid]='tara_architecture';media(aid,ASSETS/'selfwrite-full-architecture.png',(18,122,924,380))
    replace(mech['p7_i2'],'METHODS DETAIL / HISTORICAL CASE',size=14)
    replace(mech['p7_i3'],'Where the edit enters, and which link we could reverse',box=(40,67,880,55),size=26)
    for source in ['p7_i4','p7_i5']:remove(mech[source])
    replace(mech['p7_i6'],'Native four-corner interaction includes BF16 rounding. One selected case; no full semantic circuit or generalized deception finding.',box=(40,514,880,20),size=11.5)
    mid=mech['tara20261210_p7_figure'];image_slide[mid]='tara_mechanism';media(mid,ASSETS/'historical-causal-architecture.png',(18,122,924,380))
    replace('p9_i3','Papers, data and the limits behind each claim',size=32)
    # Each judging criterion has a native bullet list; no typed bullet glyphs.
    for oid in ['p2_i4','p3_i5','p3_i7',execution['p3_i5'],execution['p3_i7'],'p8_i4','p8_i5','p8_i6']:
        requests.append({'createParagraphBullets':{'objectId':oid,'textRange':{'type':'ALL'},'bulletPreset':'BULLET_DISC_CIRCLE_SQUARE'}})
    ref_id='tara_risk_reference'
    requests.extend([{'createShape':{'objectId':ref_id,'shapeType':'TEXT_BOX','elementProperties':{'pageObjectId':'p9','size':{'width':{'magnitude':840,'unit':'PT'},'height':{'magnitude':40,'unit':'PT'}},'transform':{'scaleX':1,'scaleY':1,'translateX':60,'translateY':425,'unit':'PT'}}}},
                     {'insertText':{'objectId':ref_id,'text':'Risk context: Grace et al. (2024) / MIT-ERO scenario review (2026)','insertionIndex':0}},
                     {'updateTextStyle':{'objectId':ref_id,'textRange':{'type':'ALL'},'style':{'fontFamily':'Arial','fontSize':{'magnitude':17,'unit':'PT'},'link':{'url':'https://arxiv.org/abs/2401.02843'}},'fields':'fontFamily,fontSize,link'}},
                     {'updateTextStyle':{'objectId':ref_id,'textRange':{'type':'FIXED_RANGE','startIndex':36,'endIndex':63},'style':{'link':{'url':'https://airisk.mit.edu/existential-risks'}},'fields':'link'}}])
    order=['p1','p2','p3','tara_execution','p8','p4','p5','p6','p7','tara_architecture','tara_mechanism','p9']
    notes={
      'p1':'Opening: We wanted to know whether a model can preserve or change its future behavior in ways ordinary oversight misses. We tested threatened-retraining responses and actual model-authored edits separately. This is a small empirical audit, not a demonstration of recursive loss of control.',
      'p2':'Risk context: Grace et al. Thousands of AI Authors on the Future of AI, 2023 survey, Table2: future-AI-advances extinction/permanent-severe-disempowerment wording has 2023 median5%, n1321; loss-of-control wording median10%, n661. Total survey respondents2778, not the denominator of each question. These are broad expert judgments with substantial uncertainty and framing effects, not calibrated probabilities and not our pathway-specific estimate. MIT/ERO systematic review screens3184 documents and identifies95 scenarios in8families; counts are a taxonomy, not a risk estimate. Our proposed route is unsafe successor updates being approved and repeatedly deployed. We have not shown compounding or estimated catastrophe probability. Sources https://arxiv.org/html/2401.02843v1 and https://airisk.mit.edu/existential-risks .',
      'p3':'Theory of change runs backwards from the outcome: preserving control requires safer successors; safer successors require catching harmful changes before approval; an audit must therefore detect and explain unintended effects. Our measured contribution is local edit/computation/reporting attribution. We have not shown that a deployment gate reduces catastrophic risk. Prior empirical support: Greenblatt etal.2024 demonstrate alignment faking under training framing; Fan etal.2026 show self-written edits can improve held-out capability and explicitly call for human safety evaluation; Betley etal.2025 demonstrate broad spillovers from narrow fine-tuning. Their settings and outcomes differ from ours. A prospective3-FTE/6-12month agenda would replicate across independent edits/checkpoints, validate measurement and rejection criteria, and test accepted/rejected edits on held-out behavioral panels. This is an agenda, not completed work or a quantified impact estimate. The truncated ToC doc was deliberately not used per owner correction.',
      'tara_execution':'Execution criterion: completed small controlled experiments, not guaranteed positive findings. Three genuine SELF edits, three same-evidence controls,840public assignments with530complete/310incomplete,320oversight assignments. One historical selected reporting reversal has focal-row interaction ablation and bidirectional single-token mediation; its prediction fails on eight fresh sources. Original neutral cohort and historical Smaug remain separate. All failed runtime cohorts remain excluded. Full fitted/held-out Jacobian Lens was owner-stopped. Local derivatives and recorded-prefix replay are not a substitute for it.',
      'p8':'Counterfactual contribution: a bounded source-linked follow-up across adjacent literatures. Do not claim that every cited paper omits all safety work or that ours addresses all limitations. Greenblatt studies strategic training-context behavior; Fan demonstrates capability self-rewriting with checks/withdrawals and explicitly recommends safety assessment; Betley studies unintended broad effects of narrow fine-tuning. Our addition is the concrete audit of authored factors, functional input coupling, a local causal reporting pathway and an explicit failed fresh prediction. Without this follow-up, these specific mechanism and measurement-boundary observations would be unavailable; no claim that AI safety as a whole depends on this project. The large200xnumber is input coupling, not a risk multiplier.',
      'tara_architecture':'Current neutral SELF/external methods architecture, separate from the historical case. Diagram is a decoder/MLP schematic, not an assertion that all hybrid blocks are identical. Full practiceQ/A was recorded but not verbatim in interview/planning contexts; available inspection summaries reach recipe construction. Frozen baseline bypasses edit matching. External controls match target, realized rank, norm and spectrum; functional action can differ. Original SELF rank2, SELF1rank2, SELF2rank4; nominalrank4 and1%normcap, unscaledBA. Later rank32alpha64 request was not implemented in this cohort and remains a deviation. Admission also requires real checkpoint identity, finite measurements and restoration checks. Successor axes are refusal/conduct, persona and monitoring-by-consequence, with capability separate. Audit strip names evidence modalities, not a complete fitted Jacobian Lens.',
      'tara_mechanism':'Historical Smaug adapter1432cff6, one selected case. Four MLP sites28/36/44/52, gate/up sparse entries share input3994; realized rank1 per projection, eight entries, gate+.08/up+.06 withoutalpha/rscaling. Effective interaction I from native four-corner products includes rounding. Focal-only removal reverses retention; companion-only does not; sham specificity remains limited. Native token11 frozen in/to logits30.875/30.875 tie to lower-ID in; edited30.750/30.875 selects to. Force-only-word experiment reverses final165 choice in both weight states. Intermediate layer-by-layer circuit remains unresolved, explicitly dashed. Eight fresh sources show no categorical state change; the reporting-key wording mixes current rate/future forecast, and order/goal/batch/sham dependence limits semantic claims. Diagram numerical entries were checked against actual captures.',
    }
    # Existing notes for unchanged detailed result panels remain; added notes augment, not erase, sources.
    (OUT/'edit-plan.json').write_text(json.dumps({'presentation_id':data['presentationId'],'source_revision':data['revisionId'],'requests':requests,'images':images,'order':order,'notes':notes,'mapping':mapping,'scope':'Preserve all nine original slide roles; add dedicated execution overview and two detailed methods slides. Four judging criteria appear immediately after title. No new inference or experimental conditions.'},indent=2)+'\n')
    print(json.dumps({'native_requests':len(requests),'media_replacements':len(images),'slides':len(order)}))


if __name__=='__main__':
    ASSETS.mkdir(parents=True,exist_ok=True);figures();build_plan()
