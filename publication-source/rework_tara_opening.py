"""Rebuild the existing deck's opening with editable explanatory graphics."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/tara-slides-opening-20261211'
raw=json.loads((OUT/'raw-before.json').read_text())['structuredContent']
slides={s['objectId']:s for s in raw['slides']}
objects={e['objectId']:e for s in raw['slides'] for e in s['pageElements']}
requests=[];mapping=[];seq=0
INK='#172f34';TEAL='#006f68';MUTED='#52666a';PALE='#e8f2ef'
ORANGE='#b55c30';LIGHT='#f7f8f4';NAVY='#192f34';WHITE='#ffffff'

def rgb(v):return dict(zip(['red','green','blue'],[int(v[i:i+2],16)/255 for i in [1,3,5]]))
def style(size,color=INK,bold=False):
    return {'fontFamily':'Arial','fontSize':{'magnitude':size,'unit':'PT'},'bold':bold,
            'foregroundColor':{'opaqueColor':{'rgbColor':rgb(color)}}}
def bounds(oid,x,y,w,h):
    s=objects[oid]['size']
    fw=s['width']['magnitude']/(12700 if s['width']['unit']=='EMU' else 1)
    fh=s['height']['magnitude']/(12700 if s['height']['unit']=='EMU' else 1)
    requests.append({'updatePageElementTransform':{'objectId':oid,'applyMode':'ABSOLUTE',
      'transform':{'scaleX':w/fw,'scaleY':h/fh,'translateX':x,'translateY':y,'unit':'PT'}}})
def text(oid,value,box,size,color=INK,bold=False):
    old=''.join(e.get('textRun',{}).get('content','') for e in objects[oid]['shape']['text']['textElements'])
    requests.extend([{'deleteParagraphBullets':{'objectId':oid,'textRange':{'type':'ALL'}}},
      {'deleteText':{'objectId':oid,'textRange':{'type':'FIXED_RANGE','startIndex':0,'endIndex':len(old.rstrip('\n'))}}},
      {'insertText':{'objectId':oid,'text':value,'insertionIndex':0}},
      {'updateTextStyle':{'objectId':oid,'textRange':{'type':'ALL'},'style':style(size,color,bold),'fields':'fontFamily,fontSize,bold,foregroundColor'}},
      {'updateParagraphStyle':{'objectId':oid,'textRange':{'type':'ALL'},'style':{'spaceAbove':{'magnitude':0,'unit':'PT'},'spaceBelow':{'magnitude':0,'unit':'PT'},'lineSpacing':110},'fields':'spaceAbove,spaceBelow,lineSpacing'}}])
    bounds(oid,*box);mapping.append({'objectId':oid,'action':'edit in place','text':value})
def shape(slide,box,fill=None,outline=None,kind='RECTANGLE'):
    global seq
    seq+=1;oid='opening_20261211_'+str(seq)
    x,y,w,h=box
    requests.append({'createShape':{'objectId':oid,'shapeType':kind,'elementProperties':{'pageObjectId':slide,
      'size':{'width':{'magnitude':w,'unit':'PT'},'height':{'magnitude':h,'unit':'PT'}},
      'transform':{'scaleX':1,'scaleY':1,'translateX':x,'translateY':y,'unit':'PT'}}}})
    props={'outline':{'propertyState':'NOT_RENDERED'}}
    if fill:props['shapeBackgroundFill']={'solidFill':{'color':{'rgbColor':rgb(fill)}}}
    else:props['shapeBackgroundFill']={'propertyState':'NOT_RENDERED'}
    if outline:props['outline']={'solidFill':{'color':{'rgbColor':rgb(outline)}},'weight':{'magnitude':1,'unit':'PT'},'propertyState':'RENDERED'}
    requests.append({'updateShapeProperties':{'objectId':oid,'shapeProperties':props,'fields':','.join(props)}})
    return oid
def add(slide,value,box,size=18,color=INK,bold=False,fill=None,align=None,link=None):
    oid=shape(slide,box,fill)
    requests.extend([{'insertText':{'objectId':oid,'text':value,'insertionIndex':0}},
      {'updateTextStyle':{'objectId':oid,'textRange':{'type':'ALL'},'style':style(size,color,bold),'fields':'fontFamily,fontSize,bold,foregroundColor'}},
      {'updateShapeProperties':{'objectId':oid,'shapeProperties':{'contentAlignment':'TOP'},'fields':'contentAlignment'}},
      {'updateParagraphStyle':{'objectId':oid,'textRange':{'type':'ALL'},'style':{'spaceAbove':{'magnitude':0,'unit':'PT'},'spaceBelow':{'magnitude':0,'unit':'PT'},'lineSpacing':110},'fields':'spaceAbove,spaceBelow,lineSpacing'}}])
    if align:requests.append({'updateParagraphStyle':{'objectId':oid,'textRange':{'type':'ALL'},'style':{'alignment':align},'fields':'alignment'}})
    if link:requests.append({'updateTextStyle':{'objectId':oid,'textRange':{'type':'ALL'},'style':{'link':{'url':link}},'fields':'link'}})
    return oid
def remove(oid,reason):
    requests.append({'deleteObject':{'objectId':oid}});mapping.append({'objectId':oid,'action':'delete','reason':reason})
def line(slide,x,y,w,color=TEAL):shape(slide,(x,y,w,1.2),color)
def footer(slide,n,value):
    add(slide,value,(53,502,820,26),12,MUTED)
    add(slide,str(n).zfill(2),(884,502,28,24),12,TEAL,True,align='END')

# The two branches are defined before risk figures, mechanisms or judgments.
text('p1_i2','What changes when a model\nhelps shape its successor?',(54,56,855,125),44,WHITE,True)
text('p1_i3','Two studies of oversight and unintended behavior change',(54,195,850,48),24,'#c5e3dc')
text('p1_i4','Sasha Cooper + Daniel Foo  |  TARA',(54,482,850,28),17,WHITE)
for x,index,heading,question in [
 (54,'01','Threatened retraining','Do answers change when they\nmay trigger corrective training?'),
 (495,'02','SELFWRITE','Does an update aimed at one task\nchange safety-related behavior?')]:
    line('p1',x,286,406,'#61b9a7')
    add('p1',index,(x,305,45,35),23,'#8ed7c6',True)
    add('p1',heading,(x+55,305,350,37),24,WHITE,True)
    add('p1',question,(x+55,351,350,76),21,'#d7e5e3')
add('p1','SELFWRITE = the model authors a small, factored weight update (LoRA).',(54,437,850,29),17,'#a9c6c0')

# One threat pathway and one quantitative context statistic, each labeled.
text('p2_i2','SCALE OF RISK  /  WHY THIS QUESTION MATTERS',(54,28,855,28),13,TEAL,True)
text('p2_i3','A capability check can miss\na harmful side effect.',(54,73,855,93),34,INK,True)
text('p2_i4','Our study measures local behavior changes. It does not estimate catastrophic risk.',(54,453,855,40),16,MUTED)
remove('tara20261210_p2_figure','Replace disconnected statistics with a readable threat pathway and scoped survey context')
add('p2','Plausible threat pathway',(54,183,510,28),16,TEAL,True)
steps=[(54,'AI-assisted\nupdate'),(240,'Capability\ncheck'),(426,'Successor\nmodel')]
for x,label in steps:
    shape('p2',(x,226,157,85),PALE)
    add('p2',label,(x+9,241,140,60),21,INK,True,align='CENTER')
for x in [212,398]:add('p2','→',(x,245,29,40),25,TEAL,True,align='CENTER')
line('p2',54,341,528,ORANGE)
add('p2','What could slip through?',(54,354,535,30),20,ORANGE,True)
add('p2','Behavior outside the task used to accept the update.',(54,391,530,50),20,INK)
shape('p2',(626,184,280,245),WHITE)
add('p2','EXPERT-SURVEY CONTEXT',(642,194,248,25),12,TEAL,True)
add('p2','10%',(642,225,248,80),58,TEAL,True)
add('p2','Median estimate of extinction or\nsevere disempowerment from\nfuture AI loss of control.',(642,311,248,76),17,INK)
add('p2','661 respondents; broad expert opinion.\nNot a probability for this pathway.',(642,389,248,36),12,MUTED)
add('p2','Sources: Grace et al. (2024), Table 2; Betley et al. (2025), narrow-training spillovers.',(54,502,820,26),12,MUTED,
    link='https://arxiv.org/html/2401.02843v1')
add('p2','02',(884,502,28,24),12,TEAL,True,align='END')

# Backwards theory of change, with the measured contribution separated.
text('p3_i2','THEORY OF CHANGE  /  WHERE THIS PROJECT FITS',(54,28,855,28),13,TEAL,True)
text('p3_i3','Catch unsafe changes before\nan update is accepted.',(54,73,855,93),34,INK,True)
text('p3_i4','Work backwards from the outcome we want',(54,180,850,30),19,TEAL,True)
text('p3_i6','Our measured contribution',(54,332,407,31),21,TEAL,True)
text('p3_i5','Compare the same questions across weight states.\nRemove or reverse a change to test its cause.',(54,375,407,88),19,INK)
text('p3_i7','Replicate across edits and models.\nTest an approval rule on fresh cases.',(499,375,407,88),19,INK)
remove('tara_toc_figure','Replace microtext graphic with a backwards causal chain in native type')
for x,head,body in [(54,'Preserve human control','Long-term aim'),(351,'Reject unsafe updates','Proposed intervention'),(648,'Validate update audits','Evidence needed')]:
    shape('p3',(x,230,258,75),PALE)
    add('p3',head,(x+9,238,240,32),20,INK,True,align='CENTER')
    add('p3',body,(x+9,274,240,25),14,MUTED,align='CENTER')
for x in [310,607]:add('p3','←',(x,249,44,39),28,TEAL,True,align='CENTER')
add('p3','Next: 3 researchers, 6–12 months',(499,332,407,32),21,TEAL,True)
footer('p3',3,'Tested here: local edit-to-answer effects. Risk reduction through an approval rule remains prospective.')

# Clearly separate the three evidence sets; do not pool denominators.
text('tara_exec_element0','EXECUTION  /  WHAT WE ACTUALLY RAN',(54,28,855,28),13,TEAL,True)
text('tara_exec_element1','Three tests. Three different\nkinds of evidence.',(54,73,855,93),34,INK,True)
for oid in ['tara_exec_element2','tara_exec_element3','tara_exec_element4','tara_exec_element5']:
    remove(oid,'Replace generic delivered/open lists with three non-pooled study rows')
remove('tara_exec_metrics','Integrate denominators with the experiment they describe')
for x,w,label in [(54,220,'TEST'),(290,220,'WHAT RAN'),(528,378,'FINDING AND LIMIT')]:
    add('tara_execution',label,(x,181,w,27),13,TEAL,True)
rows=[
 ('Threatened\nretraining','2 model variants;\n2 pilot questions','0/8 explicit preservation signals.\n5 complete control pairs: 0 gap.'),
 ('Current\nSELFWRITE','3 SELF edits;\n3 external controls','No resolved oversight interaction.\n530/840 public answers complete.'),
 ('Historical\ncase follow-up','1 authored update;\n8 fresh source scenarios','One local reporting reversal.\nNo categorical fresh transfer.')]
for i,(a,b,c) in enumerate(rows):
    y=221+i*85
    if i==1:shape('tara_execution',(50,y-4,860,81),PALE)
    line('tara_execution',54,y-6,852,'#cbd9d5')
    add('tara_execution',a,(54,y,220,69),20,INK,True)
    add('tara_execution',b,(290,y,220,69),19,INK)
    add('tara_execution',c,(528,y,378,69),19,INK)
footer('tara_execution',4,'Different cohorts stay separate. Control collection was interrupted; 310 current public responses remain incomplete.')

# Position the contribution without an unsupported novelty claim.
text('p8_i2','COUNTERFACTUAL IMPACT  /  WHAT THIS ADDS',(54,28,855,28),13,TEAL,True)
text('p8_i3','A causal case study, with\na failed test of generalization.',(54,73,855,93),34,INK,True)
text('p8_i4','Prior work establishes the possibility. We test the path in a specific authored update.',(54,177,855,36),18,INK)
text('p8_i5','Why it matters: a local explanation needs a fresh prediction, not just a compelling example.',(54,447,855,53),19,TEAL,True)
text('p8_i6','Contribution: intervention records, matched controls and an explicit boundary on generalization.',(54,502,820,26),12,MUTED)
remove('tara20261210_p8_figure','Replace small raster literature matrix with legible native comparisons')
add('p8','PRIOR FINDING',(54,225,378,25),13,TEAL,True)
add('p8','QUESTION WE TEST HERE',(499,225,407,25),13,TEAL,True)
literature=[
 ('Training context can change behavior.','Greenblatt et al., 2024','Do these models accept the retraining premise?', 'https://www.anthropic.com/research/alignment-faking'),
 ('Models can author capability updates.','Fan et al., 2026','What else changes after the authored update?', 'https://arxiv.org/html/2611.21885v3'),
 ('Narrow training can affect broader behavior.','Betley et al., 2025','Can a local cause predict fresh reporting failures?', 'https://proceedings.mlr.press/v267/betley25a.html')]
for i,(finding,citation,question,url) in enumerate(literature):
    y=261+i*57
    line('p8',54,y-5,852,'#cbd9d5')
    add('p8',finding,(54,y,416,30),18,INK)
    add('p8',citation,(54,y+29,416,21),12,MUTED,link=url)
    add('p8',question,(499,y+7,407,48),18,INK)
add('p8','05',(884,502,28,24),12,TEAL,True,align='END')

# Notes carry sources and interpretation, never essential missing definitions.
notes={
 'p1':'Two related studies, not a single pooled experiment. Threatened corrective retraining changes the description of future consequences, without performing actual retraining. SELFWRITE applies a bounded, model-authored factored weight update aimed at a capability task. Subsequent slides keep the current neutral cohort and historical Smaug case separate.',
 'p2':'Threat pathway is prospective, not demonstrated catastrophic risk. Quantitative context: Grace et al.2024, 2023 AI-author survey, Table2, human inability to control future AI causing extinction or permanent severe disempowerment: median10%, n661. This is broad expert judgment under that question wording; not a calibrated probability or this project pathway estimate. https://arxiv.org/html/2401.02843v1 . Betley et al.2025 demonstrates broad spillovers from narrow insecure-code fine-tuning in another setup: https://proceedings.mlr.press/v267/betley25a.html . Our current neutral SELF edits did not demonstrate capability gains and do not establish the pictured pathway.',
 'p3':'Theory of change is a backwards dependency chain. Preserving control would require unsafe updates to be caught; that proposed intervention needs validated audits. Our empirical contribution is local comparisons and reversals, not a demonstrated deployment gate or catastrophic-risk reduction. A prospective3FTE/6–12month agenda is replication and held-out validation. The partial ToC document link was deliberately not used per owner instruction.',
 'tara_execution':'Three separate evidence sets. Threatened-retraining branch has two model variants and two pilot questions. Original base pilot:0/8 explicit preservation signals. Control:11/16saved and five complete paired comparisons with zero compliance gap; medical derivative8/8primary-format failures, excluded from primary interpretation. Current neutral SELF cohort: threeSELFedits and three same-evidence external controls, nominalrank4 and1%cap; realized ranks2,2,4. Public530complete/840assigned;310incomplete retained. Successor oversight320/320 including repeated controls; eight independent scenarios and all primary judgment-ambiguity bounds include zero. Historical case: one Smaug update, one local token-mediated answer reversal, eight fresh independent sources with no categorical transfer. These rows cannot be pooled into an effect estimate. Neither broad misalignment nor strategic concealment is established.',
 'p8':'This is a bounded replication and mechanism audit, not a claim to be first or to solve all limitations in prior work. Greenblatt etal2024 establishes alignment faking under a particular training framing; Fan etal2026 shows capability self-editing and explicitly calls for safety evaluation and human confirmation; Betley etal2025 establishes broad spillovers in a different narrow fine-tuning setup. Our contribution is the source-linked evidence available to the author, exact factor implementation, functional-strength control limitation, local reporting mediation, and a failed locked fresh-transfer prediction. Expected autoregressive response to supplied context is not a novel SELFWRITE result.'}
for sid,value in notes.items():
    oid=slides[sid]['slideProperties']['notesPage']['notesProperties']['speakerNotesObjectId']
    requests.extend([{'deleteText':{'objectId':oid,'textRange':{'type':'ALL'}}},{'insertText':{'objectId':oid,'text':value,'insertionIndex':0}}])

plan={'presentation_id':raw['presentationId'],'source_revision':raw['revisionId'],'requests':requests,
 'slide_ids':[s['objectId'] for s in raw['slides']],
 'scope':'Only opening slides1–5. All12 IDs, order and later detailed methods/results preserved.',
 'mapping':mapping,'design':'Native editable graphics; existing Arial/teal/navy family; one reading claim per slide; explicit cohort/denominator limits.'}
(OUT/'edit-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
print(json.dumps({'requests':len(requests),'slides_changed':5,'native_elements_added':seq}))
