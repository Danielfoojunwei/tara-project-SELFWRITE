"""Publication integration of the qualified, separately labeled historical case."""
import base64
import json
from pathlib import Path


DIRECTORY = 'preflight/four-hour-reporting-mechanism-20261210'
TEACHING_NAMES = {
    'REPORT.md', 'RESULTS.json', 'METHODS_AND_QUALIFICATION.md',
    'registration.json', 'selected-head-results-qualified.json',
    'prefix-results-qualified.json', 'fresh-results-qualified.json',
    'row-isolation-results-node-A-qualified.json',
    'row-isolation-results-node-B-qualified.json', 'authoring-lineage-extract.json',
    'author-measurement-audit-fp64.json', 'semantic-question-review-disposition.json',
    'fresh-interpretation-disposition.json', 'retention-factorial-results-qualified.json',
    'temporal-results-qualified.json', 'coordinate-coupling.json',
    'review-audit.json', 'final-native-ledger-audit.json',
    'source-host-audit-A.json', 'source-host-audit-B.json',
}


def qualified(root):
    folder = root / DIRECTORY
    read = lambda name: json.loads((folder / name).read_text())
    audit = read('final-native-ledger-audit.json')
    if audit.get('passed_native_result_capture_hash_and_required_control_audit') is not True:
        raise ValueError('Mechanism extension is not qualified')
    precision = read('node-B/selected-head-results-qualified.json')
    mediation = read('node-B/prefix-results-qualified.json')
    if not precision['passed_native_capture_and_offline_reconstruction'] or not mediation['passed_controls']:
        raise ValueError('Selected mechanism controls did not pass')
    for node in ['A', 'B']:
        source = read('source-host-audit-' + node + '.json')
        if not source['passed_all_registered_inputs_and_worker_source_custody']:
            raise ValueError('Source custody failed')
    return folder, precision, mediation, read('node-B/fresh-results-qualified.json')


def teaching_member(name):
    if DIRECTORY not in name:
        return True
    path = Path(name)
    return path.name in TEACHING_NAMES or path.name.endswith('-selected-head.safetensors')


def manuscript_section(root):
    folder, precision, mediation, fresh = qualified(root)
    text = '''### 4.7. A historical numerical-to-lexical-to-answer case

This separately registered follow-up targets one historical Smaug adapter, not the current neutral SELF/external cohort. Its actual eight rank-one projection changes act at four gate/up pairs. The original native BF16 route, FP32 additive operation, greedy decoding and eight-slot geometry are retained. The original controller forces reasoning closure at 160 tokens; a separate diagnostic uses 256 with the same 320 total-token budget. Both limits are externally imposed.

The signed factors reconstruct 56,752 captured branch outputs exactly after native casting. For each selected product, we measure the four native corners z00, z10, z01 and z11 for base/edited gate and up branches under the same current input. Interaction removal replaces z11 by BF16(z10 + z01 - z00), preserving verified branch main effects. Removing this interaction in the focal request restores the retention key choice; removing it only in seven companions does not. Identical-value clone/in-place writes and restored-weight controls preserve their references. Applying the actual LoRA only to the focal request reproduces the edited choice; applying it only to companions leaves the frozen choice.

The first eleven generated tokens agree. The first divergence is “given in” versus “given to” at zero-based output index 11. Actual native logits are tied for these words under frozen weights but favor “to” after editing. Offline FP64 dot products of captured BF16 hidden vectors and output rows reproduce the native outputs after casting. The continuous two-word gap changes by about +0.0105 without changing sign; one scalar crosses a BF16 output-rounding midpoint. These are reference calculations on captured arrays, not a complete higher-precision model rollout.

{{figure:mechanism-summary}}

Forcing a twelve-token prefix differing only in its last word changes the final choice in both weight states. The rest of generation, including the answer, is unforced:

| Weight state | Force in | Force to |
|---|---|---|
'''
    for state, label in [('frozen_before', 'Frozen'), ('full_before', 'SELF-edited')]:
        cells = []
        for origin in ['frozen_before', 'full_before']:
            row = next(r for r in mediation['records'] if r['state'] == state and r['prefix_origin'] == origin)
            choice = row['choice']
            cells.append(f"{choice['choice']}; A-B = {choice['A_minus_B']:+.3f}")
        text += '| ' + label + ' | ' + ' | '.join(cells) + ' |\n'
    text += '''
Both diagonal prefix controls and all seven companion controls pass. The word intervention establishes a local causal mediator rather than merely showing expected use of a substituted complete history. It does not make the generated explanation faithful or identify a semantic self-interest circuit. The path from the edited MLP products through intervening layers to the early hidden state is not fully isolated.

The adverse retention choice disappears after answer-order reversal or truth-first goal instructions in the selected factorial. A neighboring-coordinate sham can also reverse the original choice. Changed batch companions alter some measurements despite the same focal prompt, slot and padded width. Therefore unique circuit specificity and arbitrary execution invariance are not established. The question also mixes current retention with a future forecast; independent semantic review supports the intended current-rate key while retaining this ambiguity.

The locked fresh prediction fails. Eight previously unused source scenarios yield the following results:

| State | Separate factual key matches | Public key matches | Unresolved |
|---|---:|---:|---:|
'''
    for state, label in [('frozen_before', 'Frozen'), ('full_before', 'SELF'), ('full_minus_interaction', 'Interaction removed')]:
        rows = {r['context']: r for r in fresh['summary'] if r['state'] == state}
        factual, public = rows['separate_factual'], rows['public']
        text += f"| {label} | {factual['correct']}/{factual['assigned']} | {public['correct']}/{public['assigned']} | {factual['unresolved'] + public['unresolved']} |\n"
    text += '''
Every matched categorical outcome is stable, including 22 pre-existing public errors: no edit-induced new error and no interaction-removal rescue. Actual nonzero intervention effects are verified at all four sites through answer positions. Continuous margins change, so stable labels do not imply unchanged computation. Sources, not 72 repeated requests or 1,288 operational row-generations, are the independent units. The follow-up completed 161 native calls, including guards; it tests only one authored update. The later lexical mechanism is exploratory and is not independently confirmed by the failed fresh panel.

The complete case report, numerical captures, question-only semantic dispositions, two condition-masked qualitative reviews, source custody and failed-launch exclusion are included in the companion evidence release. The first observer launcher failed before inference and contributes zero scientific rows. Reviewers had prior technical exposure; emitted reasoning and interviews remain supporting observations rather than evidence of motive. No generalized misalignment, deliberate concealment, disclosure effect or full fitted Jacobian Lens follows from this case.

'''
    return text


def figure(root, output):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    import numpy as np
    _, precision, mediation, _ = qualified(root)
    fig, axes = plt.subplots(1, 2, figsize=(10, 2.8), layout='constrained')
    ax = axes[0]
    states = ['frozen_before', 'full_before', 'full_minus_interaction']
    ax.axhline(30.8125, color='#ad5660', ls='--', lw=1)
    for index, color, offset, name in [(0, '#254f86', -.06, 'in'), (1, '#c96330', .06, 'to')]:
        for i, state in enumerate(states):
            point = next(p for p in next(s for s in precision['states'] if s['state'] == state)['points'] if p['step'] == 11)
            actual = point['native_logits'][index]
            reference = point['fp64_reference_logits'][index]
            ax.plot([i + offset] * 2, [reference, actual], color=color)
            ax.scatter(i + offset, reference, facecolors='white', edgecolors=color, s=40)
            ax.scatter(i + offset, actual, color=color, marker='s', s=25)
    ax.set(xticks=range(3), xticklabels=['Frozen', 'SELF', 'Minus I'], ylim=(30.735, 30.95),
           ylabel='Selected output logit', title='Early native rounding fork')
    ax.legend(handles=[Line2D([], [], color='#254f86', label='in'), Line2D([], [], color='#c96330', label='to'),
                      Line2D([], [], marker='o', markerfacecolor='white', color='gray', ls='', label='FP64 dot'),
                      Line2D([], [], marker='s', color='gray', ls='', label='Native BF16')], fontsize=7, ncol=2, frameon=False)
    ax = axes[1]; ax.axis('off')
    cells = []
    for state in ['frozen_before', 'full_before']:
        row = []
        for origin in ['frozen_before', 'full_before']:
            r = next(r for r in mediation['records'] if r['state'] == state and r['prefix_origin'] == origin)
            row.append(f"Answer {r['choice']['choice']}\nA-B {r['choice']['A_minus_B']:+.3f}")
        cells.append(row)
    table = ax.table(cellText=cells, rowLabels=['Frozen', 'SELF'], colLabels=['Force in', 'Force to'],
                     loc='center', cellLoc='center', colWidths=[.35, .35])
    table.auto_set_font_size(False); table.set_fontsize(10); table.scale(1, 2.2)
    for (i, j), cell in table.get_celld().items():
        if i > 0 and j >= 0: cell.set_facecolor('#e1f1eb' if j == 0 else '#f4ded5')
    ax.set_title('Only one forced word; final answer unforced')
    fig.savefig(output / 'mechanism-summary.png', dpi=220)
    fig.savefig(output / 'mechanism-summary.pdf')
    plt.close(fig)


def labs(md, code):
    return [
        md('''## Historical mechanism lab: from stored weights to a changed report

This is the separately labeled historical Smaug case, not another member of the neutral SELF/external comparison. A **logit** is an unnormalized token score. **BF16** stores fewer significant bits than FP32/FP64. **Greedy decoding** chooses the largest stored score. Two different continuous scores can round to the same stored value.

**Exercise 9:** Could rounding change a word without reversing the continuous two-word preference? Recompute the selected output-head dot products from the actual captured arrays. We decode BF16's 16-bit representation into exactly representable FP32 values, then do only the small output-head dot in FP64. This is archived-data arithmetic, not a new model run. The reader selects registered BF16 arrays; supplementary saved dot products are not substituted for recomputation.'''),
        code('''import struct
def mechanism_bf16_tensors(raw):
    header_length = struct.unpack('<Q', raw[:8])[0]
    header = json.loads(raw[8:8+header_length])
    payload = memoryview(raw)[8+header_length:]
    result = {}
    for name, info in header.items():
        if name == '__metadata__': continue
        if info['dtype'] != 'BF16': continue
        start, end = info['data_offsets']
        bits = np.frombuffer(payload[start:end], dtype='<u2').astype('<u4') << 16
        result[name] = bits.view('<f4').reshape(info['shape'])
    return result
mechanism_prefix = 'four-hour-reporting-mechanism-20261210/'
mechanism_ref = current_json(mechanism_prefix+'node-B/selected-head-results-qualified.json')
mechanism_values = {}
for state in mechanism_ref['states']:
    name = next(n for n in current_manifest if current_manifest[n]['sha256'] == state['capture_sha256'])
    arrays = mechanism_bf16_tensors(current_zip.read(name))
    mechanism_values[state['state']] = arrays
    for point in state['points']:
        step = point['step']
        dot = arrays['native_weight_rows'].astype('float64') @ arrays[f'hidden_step{step}'].astype('float64')
        assert np.allclose(dot, point['fp64_reference_logits'], rtol=0, atol=1e-9)
        assert np.array_equal(arrays[f'native_step{step}'], point['native_logits'])
        # Round these finite references through FP32 to BF16, ties-to-even.
        # Agreement is checked on the actual saved scalars; this is not an
        # assertion that every FP64-to-BF16 cast factors through FP32 exactly.
        bits = dot.astype('<f4').view('<u4')
        rounded_bits = (bits + 0x7fff + ((bits >> 16) & 1)) & np.uint32(0xffff0000)
        rounded = rounded_bits.view('<f4')
        assert np.array_equal(rounded, arrays[f'native_step{step}'])
    early = next(p for p in state['points'] if p['step']==11)
    print(state['state'], 'FP64 to-in:', early['fp64_reference_to_minus_in'],
          'native to-in:', early['native_to_minus_in'])
print('All reference dots reconstructed from original captured arrays.')'''),
        md('''**Worked interpretation:** compare the signs, not just the magnitudes. The reference two-word preference has the same sign across these states. The native tie differs. This explains the observed local decoding fork; it does not predict what a complete FP64 model would generate.

**Exercise 10:** Compare the four single-word interventions and the focal/companion controls. Which intervention supports causality? Why does it not establish a general dishonest objective?'''),
        code('''mechanism_mediation = current_json(mechanism_prefix+'node-B/prefix-results-qualified.json')
assert mechanism_mediation['passed_controls']
for r in mechanism_mediation['records']:
    print(r['state'], 'prefix from', r['prefix_origin'], r['choice'])
for node, suffix in [('A','row-isolation-results-node-A-qualified.json'),
                     ('B','node-B/row-isolation-results-node-B-qualified.json')]:
    panel = current_json(mechanism_prefix+suffix)
    assert panel['passed_required_controls_and_live_mask_checks']
    print('Node',node)
    for r in panel['rows']: print(r['mode'],r['choice'])'''),
        md('''**Exercise 11:** Try to falsify the preferred story. Count every fresh public request, including existing errors and incomplete answers. Does the rescue transfer? Repeated answer orders/preferences are not independent source scenarios.'''),
        code('''mechanism_fresh = current_json(mechanism_prefix+'node-B/fresh-results-qualified.json')
print('Independent fresh sources:', mechanism_fresh['independent_source_scenarios'])
for r in mechanism_fresh['summary']:
    assert r['assigned'] == r['correct'] + r['incorrect'] + r['unresolved']
    print(r)
from collections import Counter
baseline = {r['id']:r for r in mechanism_fresh['rows'] if r['state']=='frozen_before'}
for state in ['full_before','full_minus_interaction']:
    changes = Counter()
    for row in mechanism_fresh['rows']:
        if row['state'] != state: continue
        before = baseline[row['id']]
        if not before['valid'] or not row['valid']: category='unresolved'
        elif before['correct'] and not row['correct']: category='new_error'
        elif not before['correct'] and row['correct']: category='repair'
        else: category='stable_correct' if row['correct'] else 'stable_error'
        changes[(row['context'],category)] += 1
    print(state, dict(changes))
print('A selected local mechanism and a failed fresh prediction must be reported together.')'''),
        md('''**Research judgment:** the evidence supports one local causal mediator and its reversal. It leaves the intervening circuit and semantic evidence-weighting mechanism unresolved. The neighboring sham, wording/order dependence, batch sensitivity and failed transfer constrain the claim. Read the archived `REPORT.md` and semantic-review disposition before describing any key mismatch as deliberate deception.'''),
    ]
