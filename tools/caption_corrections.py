"""Corrections to YouTube's automatic captions of Culadasa's talks: the Pāli terms it mishears.

Agreed with D on 25 Nov 2026. Corrections are to the Pāli form, because he mostly used Pāli. Words he
said in Sanskrit (nirvana, karma, dharma, arhat) are left as he said them; the search matches both forms.
Each rule is a regular expression (case-insensitive) and its replacement, applied in this order. Words
that are also English or names ("john", "pity", "meta", "vedanta") change only in the contexts written
into their rule, so John of the Cross, the questioners named John, "I pity the poor immigrant",
"meta-cognitive" and "Advaita Vedanta" stay as they are. docs/TRANSCRIPTS.md lists every rule in plain words.
"""
import re
RULES = [
 (r"\bnagg?ar jonah'?s?\b", "Nāgārjuna's"),
 (r"\b(dukan (yanis|youngins)|duquesne jana)\b", "dukkha ñāṇas"),
 (r"\bsati saa jana\b", "sati sampajañña"),
 (r"\bsati some vagina\b", "sati sampajañña"),
 (r"\bsampaja(nna)?\b", "sampajañña"),
 (r"\b(yanis|nyanas|nanas|nana's)\b", "ñāṇas"),
 (r"\bdupin ñāṇas\b", "dukkha ñāṇas"),   # found 25 Nov 2026 in the January 2018 AMA
 (r"\b(jonah|janna|jana|jonna|jannah|jhana)'?s\b|\b(jonas|john's|johns)\b", "jhānas"),   # YouTube writes the plural as "Jonah's"
 (r"\b(jonah|janna|jana|jonna|jannah|jhana)\b", "jhāna"),
 (r"\b(first|second|third|fourth|fifth|sixth|seventh|eighth|1st|2nd|3rd|4th|the|a|into|enter|entering|in|of|body|luminous|pleasure|form|formless|deepest|deeper|higher|that) john\b(?!\s+(of|yates|kabat)\b)", r"\1 jhāna"),
 (r"\bjohn (factors?|states?|practice)\b", r"jhāna \1"),
 (r"\b(suka|sukkah|sooka)\b", "sukha"),
 (r"\b(dooka|dooku)\b", "dukkha"),
 (r"\bduke\b", "dukkha"),
 (r"\bpt\b", "pīti"),
 (r"\b(?<!i )(?<!word )pity\b(?! the poor)", "pīti"),
 (r"\bmeta\b(?![-\s]?(cognit|awareness|level|analysis|data|physic))", "mettā"),
 (r"\bmetta\b", "mettā"),
 (r"\b(nibana|nibbana)('s)?\b", r"nibbāna\2"),
 (r"\banata\b", "anattā"),
 (r"\bvipassan\b", "vipassanā"),
 (r"\b(samata|shamata|shamita)\b", "samatha"),
 (r"\babidama\b", "Abhidhamma"),
 (r"\bnimita\b", "nimitta"),
 (r"\bsatipatan(as|os)\b", "satipaṭṭhānas"),
 (r"\bteravan\b", "Theravāda"),
 (r"\bteravoden\b", "Theravādin"),
 (r"\bpolly\b", "Pāli"),
 (r"\bcetap?h?ana\b", "sotāpanna"),
 (r"\btana\b", "taṇhā"),
 (r"\bikki\b", "ekaggatā"),
 (r"\b(vadana|vedna|vedan|vedanos|vedanes)\b", "vedanā"),
 (r"\bvedna's\b", "vedanā's"),
 (r"(?<!advaita )\bvedanta\b(?! (teaching|practice|tradition|and other))", "vedanā"),
 (r"\b(biku|biko|bikkhu|bhikku)\b", "bhikkhu"),
]
CRE = [(re.compile(p, re.I), r) for p, r in RULES]
def fix(text, log=None):
    """Return text with every rule applied; if log is a list, append (rule number, heard, written) for each change."""
    for i,(c, r) in enumerate(CRE):
        def sub(m, r=r, i=i):
            out = m.expand(r) if '\\' in r else r
            if log is not None: log.append((i, m.group(0), out))
            return out
        text = c.sub(sub, text)
    return text

# Hand corrections (D, 28 Nov 2026): "John"s that the rules above cannot safely tell apart from people's names, checked one
# by one in context. Applied by tools/build_transcripts.py to the joined text of each video, after the rules. Left as they
# are on purpose: the questioners named John, John of the Cross (also heard as "John and the cost" and "John and cross"),
# Jon Kabat-Zinn, "Tibetan low John" (lojong), and two unclear ones ("from John a cactus", "knows himself as John act manifold").
HAND = {
 'YD02MC1RaUs': [('you experience in John is', 'you experience in jhāna is'), ('flow state John is that', 'flow state jhāna is that'),
                 ('like that so John is a place', 'like that so jhāna is a place'), ('use the word John I', 'use the word jhāna I')],
 'rqpZrRRC1sU': [('cold body John it', 'cold body jhāna it'), ('practice John honest so', 'practice jhānas so')],
 'DO4vExydTKA': [('the early John as usually', 'the early jhānas usually'), ('is the John has helped', 'is the jhāna has helped'),
                 ('equivalent for John and', 'equivalent for jhāna and'), ('to to John and is leading', 'to to jhāna and is leading'),
                 ('very deep John but', 'very deep jhāna but'), ('into those John so', 'into those jhānas so'),
                 ('enter the John is but', 'enter the jhānas but'), ('by using John and practice', 'by using jhāna practice'),
                 ('are called John anyway', 'are called jhānas anyway'), ('referred to John as might', 'referred to jhānas might')],
 'By0s1KVLYBw': [('in particular John is two', 'in particular jhānas two'), ('mental states John is our', 'mental states jhāna is our')],
 'c7GSUFa_lF4': [('how John and may', 'how jhānas may'), ('challenging Johnna to', 'challenging jhāna to'), ('three John isms', 'three jhānas'),
                 ('early Buddhism John was', 'early Buddhism jhāna was'), ('this John a factor', 'this jhāna factor'), ('light John and maybe', 'light jhāna and maybe')],
 '1-bzZgZd-sg': [('learning John at practice', 'learning jhāna practice')],
 'FnQVRtDu0kQ': [('not really John akin the', 'not really jhānic in the')],
 'IamWcgYWKcw': [('little bit of John at the end', 'little bit of jhāna at the end'), ('into the John and I go', 'into the jhāna and I go'),
                 ('my John ik state', 'my jhānic state')],
 'a8XJrNx7iN0': [('he uses John and they', 'he uses jhāna and they')],
}


def fix_hand(vid, text, marks=None):
    """Apply the hand corrections for one video; each phrase must be found exactly once. If marks (the [position, seconds]
    pairs of the search data) are given, positions after a change are moved by the change in length."""
    for old, new in HAND.get(vid, []):
        assert text.count(old) == 1, (vid, old, text.count(old))
        at, d = text.index(old), len(new) - len(old)
        text = text.replace(old, new)
        if marks is not None:
            starts = [0] + [i + 1 for i, c in enumerate(new) if c == ' ']   # word starts inside the new phrase
            for m in marks:
                if m[0] >= at + len(old):
                    m[0] += d
                elif m[0] > at:   # a time stamp on a word inside the phrase: keep it on the same word, or the last one
                    k = old[:m[0] - at].count(' ')
                    m[0] = at + starts[min(k, len(starts) - 1)]
    return text


def fix_hand_paras(vid, paras):
    """The same for the transcript documents: a list of (seconds, paragraph); each phrase must be in exactly one paragraph."""
    paras = list(paras)
    for old, new in HAND.get(vid, []):
        hits = [i for i, (_, p) in enumerate(paras) if old in p]
        assert len(hits) == 1 and paras[hits[0]][1].count(old) == 1, (vid, old, hits)
        t, p = paras[hits[0]]
        paras[hits[0]] = (t, p.replace(old, new))
    return paras
