import random, json, re, pathlib
from collections import Counter
from wordfreq import zipf_frequency, top_n_list
from english_words import get_english_words_set as g

random.seed(7)
Z = lambda w: zipf_frequency(w, 'en')

raw = g(['web2'], lower=False, alpha=True) | g(['gcide'], lower=False, alpha=True)
base = {w for w in raw if w.islower() and 3 <= len(w) <= 7}
gc = {w for w in g(['gcide'], lower=False, alpha=True) if w.islower()}
base = {w for w in base if (w in gc and Z(w) >= (3.0 if len(w)==3 else 2.6)) or Z(w) >= 3.4}

BLOCK = set("""ass arse arses anal anus bum bums butt butts cock cocks crap cum dick dicks dildo fag fags fuck fucks gay homo jap japs kike nazi nazis negro nig nigs paki piss poo poof porn prick pricks pube pubes rape raped rapes rapist sex sexy shit shits slut sluts spic tit tits titty turd turds twat twats wank wanks whore whores wog wogs fucking fucked fucker fuckin shitty bitchy pissed slavery hostage funeral divorce gilbert orleans walter german germans bitch bastard damn hell hells boob boobs nude nudes semen sperm penis vagina coon coons dyke dykes kill kills drug drugs gun guns gin booze""".split())

valid = set()
for w in base:
    valid.add(w)
cands = set()
for w in list(base):
    forms = [w+'s', w+'es', w+'ed', w+'d', w+'ing', w+'er', w+'ers', w+'est']
    if w.endswith('y'): forms += [w[:-1]+'ies', w[:-1]+'ied']
    if w.endswith('e'): forms += [w[:-1]+'ing']
    if re.search(r'or$', w): forms.append(w[:-2]+'our')
    if re.search(r'ize$', w): forms.append(w[:-3]+'ise')
    if re.search(r'er$', w): forms.append(w[:-2]+'re')
    cands.update(f for f in forms if 3 <= len(f) <= 7)
for f in cands:
    if Z(f) >= 2.9:
        valid.add(f)
valid -= BLOCK
# US spellings out where the Australian one exists
for w in list(valid):
    if w.endswith('or') and (w[:-2]+'our') in valid: valid.discard(w)
    if w.endswith('ors') and (w[:-3]+'ours') in valid: valid.discard(w)
    if 'ize' in w and w.replace('ize','ise') in valid: valid.discard(w)
valid = {w for w in valid if w.isalpha() and w.isascii()}

GRID_BAN = set('''san anti pre rio tho gen dan sam con ing min ben del joe rep tony nick sri est sec rev sub pro june yea tom don ken auto mid ers tis ont tim jim jan los des les une ole oro ref ref rom ron ted dom pat ian lee leo sid sal ted mae ida ana eve ani ida dna ont cia tre las oti eds nos ins ons ens ism ora ria ova pas tae eta mon tues thu fri sat aug oct nov dec feb mar apr hes ill isnt wont cant dont didnt arent shes theyre im ive ole yeah yep hey nah ugh hmm tis eric alan alex anne amer mary marie sara sarah steve kate pete mike mia hugo lima rome peru iran iraq oman chad cuba tha ard das ras ser ent nat nats sen vera ares aes ast nae nar sar tra ret rea dah dha dae hes nepal india paris derek kent essex ale hong nash carl kim troy riley luna lan kay iso gif cox ave dutch sean dean neil glen ross jean joan lou lyn kai rae ray'''.split())
valid -= GRID_BAN
def common(w, t=3.7): return w in valid and Z(w) >= t and w not in GRID_BAN
print('valid', len(valid))

def subwords(letters, pool):
    c = Counter(letters)
    return [w for w in pool if not (Counter(w) - c)]

# ---------- crossword layout ----------
def layout(words, base_word, tries=80, maxdim=10):
    best = None
    for t in range(tries):
        order = [w for w in words if w != base_word]
        random.shuffle(order)
        order.sort(key=lambda w: -len(w) + random.random()*1.5)
        grid = {}
        placed = []
        def put(w, r, c, d):
            for i, ch in enumerate(w):
                rr, cc = (r, c+i) if d == 'H' else (r+i, c)
                grid[(rr, cc)] = ch
            placed.append((w, r, c, d))
        def ok(w, r, c, d):
            dr, dc = (0, 1) if d == 'H' else (1, 0)
            pr, pc = (1, 0) if d == 'H' else (0, 1)
            if grid.get((r-dr, c-dc)) or grid.get((r+dr*len(w), c+dc*len(w))): return False
            cross = 0
            for i, ch in enumerate(w):
                rr, cc = r+dr*i, c+dc*i
                g0 = grid.get((rr, cc))
                if g0:
                    if g0 != ch: return False
                    # must not overlap parallel word
                    for (pw, prr, pcc, pd) in placed:
                        if pd == d:
                            for j in range(len(pw)):
                                if (prr+(0 if pd=='H' else j), pcc+(j if pd=='H' else 0)) == (rr, cc): return False
                    cross += 1
                else:
                    if grid.get((rr+pr, cc+pc)) or grid.get((rr-pr, cc-pc)): return False
            if cross == 0: return False
            cells = list(grid) + [(r+dr*i, c+dc*i) for i in range(len(w))]
            rs = [x[0] for x in cells]; cs = [x[1] for x in cells]
            if max(rs)-min(rs)+1 > maxdim or max(cs)-min(cs)+1 > maxdim: return False
            return True
        put(base_word, 0, 0, 'H' if random.random() < .6 else 'V')
        for w in order:
            opts = []
            for (pw, r, c, d) in placed:
                for i, ch in enumerate(pw):
                    rr, cc = (r, c+i) if d == 'H' else (r+i, c)
                    for j, wc in enumerate(w):
                        if wc != ch: continue
                        nd = 'V' if d == 'H' else 'H'
                        sr, sc = (rr-j, cc) if nd == 'V' else (rr, cc-j)
                        if ok(w, sr, sc, nd): opts.append((sr, sc, nd))
            if opts:
                put(w, *random.choice(opts))
        rs = [x[0] for x in grid]; cs = [x[1] for x in grid]
        h, wd = max(rs)-min(rs)+1, max(cs)-min(cs)+1
        score = len(placed)*10 - (h*wd)/8 - abs(h-wd)*0.5
        if not best or score > best[0]:
            best = (score, placed, min(rs), min(cs), h, wd)
    _, placed, r0, c0, h, wd = best
    return [(w, r-r0, c-c0, d) for (w, r, c, d) in placed], h, wd

# ---------- level plan ----------
plan = []
def band(n, count, nletters, lo, hi):
    for i in range(count):
        tgt = lo + round((hi-lo) * i / max(1, count-1))
        plan.append((nletters, tgt))
band('b', 60, 5, 5, 6)
band('c', 170, 6, 6, 8)
band('d', 400, 7, 7, 9)

pool_valid = sorted(valid)
used_sets = set()
levels = []
bases_by_len = {}
for n in (5, 6, 7):
    bs = [w for w in valid if len(w) == n and len(set(w)) == n and Z(w) >= (3.9 if n < 6 else 3.6)]
    bs.sort(key=lambda w: -Z(w))
    bases_by_len[n] = bs

for n in (5, 6, 7):
    need = [p for p in plan if p[0] == n]
    cands = []
    for b in bases_by_len[n]:
        key = ''.join(sorted(b))
        if key in used_sets: continue
        subs = [w for w in subwords(b, pool_valid) if len(w) >= 3]
        grid_pool = [w for w in subs if common(w, 3.5)]
        if len(grid_pool) < need[0][1]: continue
        cands.append((b, subs, grid_pool))
        used_sets.add(key)
        if len(cands) >= len(need) * 4: break
    # easier first: more common grid words
    def ease(c):
        gp = sorted(c[2], key=lambda w: -Z(w))
        return sum(Z(w) for w in gp[:5]) / min(5, len(gp))
    cands.sort(key=lambda c: -ease(c))
    ci = 0
    for (nl, tgt) in need:
        while ci < len(cands):
            b, subs, gp = cands[ci]; ci += 1
            gp = sorted(gp, key=lambda w: -Z(w))
            # choose words: base + most common, cap at tgt
            chosen = [b] + [w for w in gp if w != b][:tgt+3]
            placed, h, wd = layout(chosen, b)
            if len(placed) < tgt: continue
            placed = placed[:]  # keep all placed but trim to tgt+1
            if len(placed) > tgt:
                keep = [p[0] for p in placed if p[0] != b][:tgt-1]
                placed, h, wd = layout([b] + keep, b)
                if len(placed) < tgt: continue
            words_in = {p[0] for p in placed}
            bonus = sorted(w for w in subs if w not in words_in)
            letters = list(b); random.shuffle(letters)
            levels.append({'l': ''.join(letters), 'h': h, 'w': wd,
                           'g': [[p[0], p[1], p[2], 0 if p[3]=='H' else 1] for p in placed],
                           'b': bonus})
            break
        else:
            print('ran out at', n, tgt)
print('levels', len(levels))
for i in (0, 5, 14, 20, 64, 100, 204, 400, len(levels)-1):
    L = levels[i]; print(i+1, L['l'], [x[0] for x in L['g']], L['h'], L['w'], len(L['b']))
json.dump(levels, open(pathlib.Path(__file__).resolve().parent / 'levels.json', 'w'), separators=(',', ':'))
