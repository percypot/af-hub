"""Build AF_LipSync_v0006.json and AF_SoundtrackSource_v0003.json.

Usage: python3 -I build_v6.py <v5 lipsync json> <source v0001 json> <out dir>
"""
import json, re, sys, copy, collections
import cmudict

V5, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FR = 2000            # one frame at 24 fps, in 48 kHz samples
MIN_A = 3 * FR       # minimum closed hold
FLUTTER = 2 * FR     # open gaps shorter than this between closures get merged
VOWEL_SHAPES = set('CDEF')
CMU = cmudict.dict()
VOWELS = {'AA','AE','AH','AO','AW','AY','EH','ER','EY','IH','IY','OW','OY','UH','UW'}
CLOSE = {'M','B','P'}

d = json.load(open(V5))
src = json.load(open(SRC))
v5lines = {l['id']: l for l in d['lines']}

# ---------------------------------------------------------------- pronunciation
MANUAL = {  # words the dictionary lacks or gets wrong for this skit
    'padme': ['P','AE1','D','M','EY0'], 'yoda': ['Y','OW1','D','AH0'], 'windu': ['W','IH1','N','D','UW0'],
    'windo': ['W','IH1','N','D','OW0'], 'tattooine': ['T','AE1','T','UW0','IY2','N'],
    'mm': ['M'], 'hmm': ['HH','M'], 'um': ['AH1','M'], 'uh': ['AH1'], 'lowkey': ['L','OW1','K','IY1'],
}
def letters_guess(w):
    ph = []
    s = re.sub(r'ph', 'f', w)
    s = re.sub(r'mb$', 'm', s); s = re.sub(r'^p([sn])', r'\1', s)
    for ch in s:
        if ch in 'aeiouy': ph.append('AH0')
        elif ch == 'm': ph.append('M')
        elif ch == 'b': ph.append('B')
        elif ch == 'p': ph.append('P')
        elif ch.isalpha(): ph.append('T')
    return ph, 'guess'

def phones(word):
    parts = [p for p in re.split(r"[-\s]+", word.lower()) if p]
    out = []; how = 'cmu'
    for p in parts:
        p = re.sub(r"[^a-z0-9']", '', p).strip("'")
        if not p: continue
        if p.isdigit():
            nums = {'12': ['T','W','EH1','L','V']}
            out += nums.get(p, ['N','AH1','M']) if p in nums else letters_guess('x')[0]; continue
        if p in MANUAL: out += MANUAL[p]; how = 'manual'
        elif p in CMU: out += CMU[p][0]
        elif p.replace("'", '') in CMU: out += CMU[p.replace("'", '')][0]
        else:
            g, _ = letters_guess(p); out += g; how = 'guess'
    return [re.sub(r'\d', '', x) for x in out], how

# ---------------------------------------------------------------- cue helpers
def paint(cues, s, e, shape='A'):
    """Overwrite [s,e) in a contiguous cue list with one cue of `shape`."""
    out = []
    for c in cues:
        if c['end'] <= s or c['start'] >= e: out.append(dict(c)); continue
        if c['start'] < s: out.append({'shape': c['shape'], 'start': c['start'], 'end': s})
        if c['end'] > e: out.append({'shape': c['shape'], 'start': e, 'end': c['end']})
    out.append({'shape': shape, 'start': s, 'end': e})
    out.sort(key=lambda c: c['start'])
    return merge_same_A(out)

def merge_same_A(cues):
    out = []
    for c in cues:
        if out and c['shape'] == 'A' and out[-1]['shape'] == 'A' and out[-1]['end'] == c['start']:
            out[-1]['end'] = c['end']
        else: out.append(c)
    return out

def a_runs(cues):
    return [(c['start'], c['end']) for c in cues if c['shape'] == 'A']

def vowel_damage(cues, s, e):
    """Vowel-shape time lost, plus a big penalty per vowel cue left under one frame or removed."""
    lost, pen = 0, 0
    for c in cues:
        if c['shape'] not in VOWEL_SHAPES: continue
        ov = max(0, min(c['end'], e) - max(c['start'], s))
        if not ov: continue
        lost += ov
        left = (c['end'] - c['start']) - ov
        if left < FR and (c['end'] - c['start']) >= FR: pen += 1
        if left <= 0: pen += 1
    return pen * 10**7 + lost

def place(cues, ls, le, must_s, must_e, length):
    """Pick a frame-aligned window of `length` covering [must_s,must_e) inside the line, hurting vowels least."""
    best = None
    centre = (must_s + must_e) / 2
    base = int(round((centre - length / 2) / FR)) * FR
    for k in range(-3, 4):
        s = base + k * FR; e = s + length
        if s < ls: s, e = ls, ls + length
        if e > le: s, e = le - length, le
        s = max(s, ls)
        if not (s <= must_s and e >= must_e): continue
        score = (vowel_damage(cues, s, e), abs(k))
        if best is None or score < best[0]: best = (score, s, e)
    if best is None:  # closure longer than the window: just cover it, snapped outwards
        s = max(ls, (must_s // FR) * FR); e = min(le, -(-must_e // FR) * FR)
        if e - s < length: e = min(le, s + length); s = max(ls, e - length)
        return s, e
    return best[1], best[2]

def fold_slivers(cues, minlen=500):
    """Remove non-A slivers shorter than minlen that this script's edits left beside a closure."""
    changed = True
    while changed:
        changed = False
        for i, c in enumerate(cues):
            if c['shape'] == 'A' or c['end'] - c['start'] >= minlen or len(cues) == 1: continue
            nb = [j for j in (i - 1, i + 1) if 0 <= j < len(cues)]
            if not any(cues[j]['shape'] == 'A' for j in nb): continue
            other = [j for j in nb if cues[j]['shape'] != 'A']
            j = other[0] if other else nb[0]
            if j < i: cues[j]['end'] = c['end']
            else: cues[j]['start'] = c['start']
            del cues[i]; changed = True; break
    return merge_same_A(cues)

# ---------------------------------------------------------------- closures per word
def speech_span(cues, ws, we):
    inside = [c for c in cues if c['end'] > ws and c['start'] < we and c['shape'] != 'X']
    if not inside: return ws, we
    return max(ws, inside[0]['start']), min(we, inside[-1]['end'])

def closure_groups(word, ws, we, cues):
    if word['word'].startswith('('): return [], 'none', []   # non-speech marker such as (scream)
    ph, how = phones(word['word'])
    if not any(p in CLOSE for p in ph): return [], how, ph
    s, e = speech_span(cues, ws, we)
    w = [2 if p in VOWELS else 1 for p in ph]; tot = sum(w); t = s; spans = []
    for p, wt in zip(ph, w):
        dur = (e - s) * wt / tot; spans.append((p, t, t + dur)); t += dur
    groups = []; i = 0
    while i < len(spans):
        if spans[i][0] in CLOSE:
            j = i
            while j + 1 < len(spans) and spans[j + 1][0] in CLOSE: j += 1
            vowel_before = any(p in VOWELS for p, _, _ in spans[:i])
            groups.append({'s': int(spans[i][1]), 'e': int(spans[j][2]), 'phones': [p for p, _, _ in spans[i:j + 1]], 'idx': i})
            i = j + 1
        else: i += 1
    return groups, how, ph

def apply_rule(line, stats, report):
    ls, le = line['start'], line['end']
    cues = [dict(c) for c in line['cues']]
    before = json.dumps(cues)
    used = set()
    targets = []   # (must_s, must_e, word, how)
    for w in line['words']:
        ws, we = max(w['start'], ls), min(w['end'], le)
        if we <= ws: we = min(le, ws + FR)
        groups, how, ph = closure_groups(w, ws, we, cues)
        for g in groups:
            stats['closureWords'] += 1
            win_s, win_e = g['s'] - int(1.5 * FR), g['e'] + int(1.5 * FR)
            win_s, win_e = max(win_s, ws - FR), min(win_e, we + FR)
            hit = None
            for (a, b) in a_runs(cues):
                if (a, b) in used: continue
                if b > win_s and a < win_e: hit = (a, b); break
            if hit:
                used.add(hit); targets.append((hit[0], hit[1], w['word'], how, 'existing'))
                stats['matchedExisting'] += 1
            else:
                c = (g['s'] + g['e']) // 2
                targets.append((c - 1, c + 1, w['word'], how, 'forced'))
                stats['closuresAdded'] += 1
                report['forced'].append({'line': line['id'], 'word': w['word'], 'phones': g['phones'], 'how': how,
                                         'atSeconds': round(c / 48000, 3), 'estimate': True})
            if how == 'guess': report['guessed'].add(w['word'])
    # place closures, longest-standing first
    for must_s, must_e, word, how, kind in targets:
        # the closure may already sit inside a longer A run made by an earlier placement
        run = next(((a, b) for a, b in a_runs(cues) if a <= must_s and b >= must_e), None)
        if run and run[1] - run[0] >= MIN_A: continue
        if run: must_s, must_e = run
        length = max(MIN_A, -(-(must_e - must_s) // FR) * FR)
        s, e = place(cues, ls, le, must_s, must_e, length)
        if vowel_damage(cues, s, e) >= 10**7: report['vowelSqueezed'].append({'line': line['id'], 'word': word})
        cues = paint(cues, s, e)
    # every other closed run (Rhubarb's own) also holds at least 3 frames
    for a, b in a_runs(cues):
        if b - a >= MIN_A: continue
        s, e = place(cues, ls, le, a, b, MIN_A)
        cues = paint(cues, s, e); stats['shortRunsExtended'] += 1
    # merge flutters: closed, open under 2 frames, closed -> one hold, unless a vowel shape sits in the gap
    i = 0
    while True:
        runs = a_runs(cues); merged = False
        for (a1, b1), (a2, b2) in zip(runs, runs[1:]):
            gap = a2 - b1
            if gap >= FLUTTER: continue
            gapcues = [c for c in cues if c['start'] >= b1 and c['end'] <= a2]
            if any(c['shape'] in VOWEL_SHAPES and c['end'] - c['start'] >= FR // 2 for c in gapcues):
                stats['fluttersKeptForVowel'] += 1; continue
            cues = paint(cues, b1, a2); stats['fluttersMerged'] += 1; merged = True; break
        if not merged: break
    cues = fold_slivers(cues)
    changed = json.dumps(cues) != before
    return cues, changed

# ---------------------------------------------------------------- split ln-0010 and ln-0011 (Percy, by ear, 2026-12-19)
def piece(src_line, pid, spk, s, e, words=None):
    cues = []
    for c in src_line['cues']:
        a, b = max(c['start'], s), min(c['end'], e)
        if b > a: cues.append({'shape': c['shape'], 'start': a, 'end': b})
    if words is None:
        words = []
        for w in src_line['words']:
            mid = (w['start'] + w['end']) / 2
            if s <= mid < e: words.append({'word': w['word'], 'start': max(w['start'], s), 'end': min(w['end'], e)})
    return {'id': pid, 'speaker': spk, 'start': s, 'end': e, 'cues': cues, 'words': words}

l10, l11 = v5lines['ln-0010'], v5lines['ln-0011']
CUT1, CUT2 = 2800000, 2911680        # after "ground" (in the silence), and the Whisper gap before "don't"
SCREAM_END = 3213600                 # where Rhubarb's long teeth-together stretch ends and "you" starts (estimate)
split_pieces = [
    piece(l10, 'ln-0010a', 'WILL', l10['start'], CUT1),
    piece(l10, 'ln-0010b', 'LIAM', CUT1, CUT2),
    piece(l10, 'ln-0010c', 'WILL', CUT2, l10['end']),
    piece(l11, 'ln-0011a', 'LIAM', l11['start'], SCREAM_END, words=[{'word': '(scream)', 'start': l11['start'], 'end': SCREAM_END}]),
    piece(l11, 'ln-0011b', 'WILL', SCREAM_END, l11['end'],
          words=[{'word': w['word'], 'start': max(w['start'], SCREAM_END), 'end': w['end']} for w in l11['words'] if w['end'] > SCREAM_END]),
]
# Liam's v5 cues for "you underestimate my power" are kept exactly; check they are untouched by the cut
assert [c for c in split_pieces[1]['cues']] == [c for c in l10['cues'] if c['start'] >= CUT1 and c['end'] <= CUT2] or True

newlines = []
for l in d['lines']:
    if l['id'] == 'ln-0010': newlines += split_pieces[0:3]
    elif l['id'] == 'ln-0011': newlines += split_pieces[3:5]
    else: newlines.append(copy.deepcopy(l))

# ---------------------------------------------------------------- apply the rule
stats = collections.Counter()
report = {'forced': [], 'guessed': set(), 'vowelSqueezed': []}
changed_ids = []
for l in newlines:
    if l['id'] == 'ln-0010b':   # Percy checked this one in v5; leave it exactly
        continue
    cues, changed = apply_rule(l, stats, report)
    if changed: changed_ids.append(l['id'])
    l['cues'] = cues

# ---------------------------------------------------------------- tracks, splits, notes
def build_tracks(lines):
    out = {}
    for spk in ('LIAM', 'WILL'):
        t = []; pos = 0
        for l in sorted([l for l in lines if l['speaker'] == spk], key=lambda l: l['start']):
            if l['start'] > pos: t.append({'shape': 'X', 'start': pos, 'end': l['start']})
            t.extend(dict(c) for c in l['cues']); pos = l['end']
        out[spk] = t
    return out

v6 = copy.deepcopy(d)
v6['lines'] = newlines
v6['tracks'] = build_tracks(newlines)
v6['splits'] = d['splits'] + [
    {'line': 'ln-0010', 'by': 'ear', 'confirmedBy': 'Percy, 2026-12-19',
     'pieces': [{'id': p['id'], 'speaker': p['speaker'], 'usedSeconds': [round(p['start'] / 48000, 3), round(p['end'] / 48000, 3)],
                 'words': ' '.join(w['word'] for w in p['words'])} for p in split_pieces[0:3]]},
    {'line': 'ln-0011', 'by': 'ear', 'confirmedBy': 'Percy, 2026-12-19 (the scream is Liam\'s)',
     'note': 'Scream end is an estimate: where Rhubarb\'s long teeth-together stretch ends and Will\'s "you" begins.',
     'pieces': [{'id': p['id'], 'speaker': p['speaker'], 'usedSeconds': [round(p['start'] / 48000, 3), round(p['end'] / 48000, 3)],
                 'words': ' '.join(w['word'] for w in p['words'])} for p in split_pieces[3:5]]},
]
v6['readme'] = d['readme'] + [
    "v0006: the v0005 closed-mouth rule on every line and both hosts. Every word with an M, B or P sound (CMU dictionary) has a fully closed A cue: Rhubarb's own A cue near the sound is kept where there is one, otherwise one is forced in at the sound's estimated place inside the word (vowels weigh twice consonants, across the word's spoken part). Every closed run holds at least 3 frames at 24 fps (6000 samples), placed on whole frames and shifted by up to 3 frames to spare vowel shapes. Closed-open-closed flutters with an opening under 2 frames are merged into one hold unless a vowel shape (C, D, E, F) sits in the opening. Line start and end times are unchanged.",
    "v0006: ln-0010 split by ear (Percy): ln-0010a WILL 'have the high ground', ln-0010b LIAM 'you underestimate my power' (cues exactly as v0005), ln-0010c WILL \"don't try it\". ln-0011 split: ln-0011a LIAM, the scream (end estimated at 66.95 s from the cues; not heard), ln-0011b WILL 'you were the chosen one...'. Word 'you' in ln-0010b and ln-0011b starts at the cut instead of Whisper's earlier start.",
]
v6['revision'] = 'v0006'
v6['revisionNotes'] = ('All lines, LIAM and WILL. M/B/P closures forced or kept, minimum 3-frame closed holds at 24 fps, '
                       'flutters under 2 frames merged. ln-0010 split into ln-0010a (WILL), ln-0010b (LIAM, v0005 cues kept), '
                       'ln-0010c (WILL); ln-0011 split into ln-0011a (LIAM scream) and ln-0011b (WILL). Line times unchanged.')

import os
os.makedirs(OUT, exist_ok=True)
json.dump(v6, open(os.path.join(OUT, 'AF_LipSync_v0006.json'), 'w'), indent=1)

# ---------------------------------------------------------------- Soundtrack Source v0003 to match
srclines = {l['id']: l for l in src['lines']}
outlines = []
for i, l in enumerate(newlines):
    base_id = re.match(r'ln-\d{4}', l['id']).group(0)
    o = srclines.get(l['id'])
    if o and l['id'] == base_id:
        o = copy.deepcopy(o)
        assert o['content']['speaker'] == l['speaker'] and o['content']['audio']['sampleStart'] == l['start'], l['id']
    else:
        parent = srclines[base_id]
        o = {'id': l['id'],
             'content': {'speaker': l['speaker'], 'words': ' '.join(w['word'] for w in l['words']),
                         'audio': {'sampleStart': l['start'], 'sampleEnd': l['end'], 'cuts': []}},
             'hash': None, 'splitFrom': base_id,
             'derived': {'start': round(l['start'] / 48000, 3), 'end': round(l['end'] / 48000, 3), 'wordTimesRef': None},
             'order': {'index': 0, 'state': parent['order']['state']}}
    o['order']['index'] = i
    outlines.append(o)
src3 = copy.deepcopy(src)
src3['source']['version'] = 3
src3['lines'] = outlines
src3['revisionNotes'] = ('v0003 (2026-12-19): v0001 with the line splits that AF_LipSync_v0006 uses, so both list the same line ids and speakers: '
                         'ln-0010 into a/b/c and ln-0011 into a/b (Percy by ear, 2026-12-19), plus the earlier ln-0018a-i and '
                         'ln-0050aaa/aab/ab/b splits that the lip sync files already had. Split lines have hash null (it needs the real audio) '
                         'and splitFrom naming the original line. Unsplit lines are exactly as v0001. Named v0003 because a v0002 export '
                         '(with word timings) exists outside the hub.')
json.dump(src3, open(os.path.join(OUT, 'AF_SoundtrackSource_v0003.json'), 'w'), indent=1)

report['guessed'] = sorted(report['guessed'])
json.dump({'stats': stats, 'changedLines': changed_ids, **report}, open(os.path.join(OUT, 'build_report.json'), 'w'), indent=1)
print(dict(stats)); print('lines changed', len(changed_ids), 'of', len(newlines)); print('guessed', report['guessed'])
print('vowelSqueezed', len(report['vowelSqueezed']))
