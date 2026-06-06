"""Synthetic dataset generator for the 15 Khmer-TN categories.

Produces a JSONL file where each line is one labeled example.
Usage:
    python -m khmer_tn.gen_dataset                   # default ~103k rows
    python -m khmer_tn.gen_dataset --out my.jsonl --scale 0.5
    python -m khmer_tn.gen_dataset --scale 2         # ~200k rows
"""

import argparse, json, random
from datetime import date, timedelta

from .normalizer import KhmerNormalizer, DEFAULT_PIPELINE
from .categories.pause import PauseNormalizer
from .utils.digits import arabic_to_khmer

_NM = KhmerNormalizer([n for n in DEFAULT_PIPELINE if not isinstance(n, PauseNormalizer)])

CARRIERS = {
    "CARDINAL": ["មាន {} ករណី", "ទិញ {} ដុំ", "សៀវភៅ {} ក្បាល", "មនុស្ស {} នាក់",
                 "ផ្ទះ {} ខ្នង", "សិស្ស {} នាក់", "ដឹក {} គ្រាប់", "ឆ្លងកាត់ {} ដង",
                 "ដំណើរ {} ដង", "បានទទួល {} គ្រឿង", "ឃើញ {} ដង", "{} ប្រការ"],
    "ORDINAL":  ["ចំណុច{}", "ថ្ងៃ{}", "លំដាប់{}", "កថាខណ្ឌ{}", "ជើង{}", "មាត្រា{}",
                 "សន្និសីទ{}", "សិក្ខាសាលា{}", "មុខវិជ្ជា{}", "{}បានជោគជ័យ"],
    "DECIMAL":  ["តម្លៃ {}", "ការវាស់ {} ម៉ែត្រ", "កម្ពស់ {} ម៉ែត្រ", "មេគុណ {}",
                 "សម្ពាធ {}", "ល្បឿន {}", "តម្លៃជា {}", "ភាគបែង {}"],
    "FRACTION": ["បានទទួល {}", "ការប្រើ {} នៃថវិកា", "ចំណែក {} នៃ", "{} នៃប្រាក់",
                 "{} នៃប្រជាជន", "យក {} ចេញ", "កាន់កាប់ {}", "{} នៃផ្ទៃដី"],
    "RANGE":    ["អាយុ {} ឆ្នាំ", "ចំនួន {} នាក់", "ពី {} នៃប្រាក់", "តម្លៃ {} ដុល្លារ",
                 "ប្រាក់ {} រៀល", "ការវាយតម្លៃ {}", "ប្រវែង {} ម៉ែត្រ", "ចន្លោះ {}"],
    "DATE":     ["កើតថ្ងៃ {}", "ប្រជុំនៅ {}", "បានបញ្ចប់ {}", "ការផ្សាយ {}", "ថ្ងៃទី {}",
                 "{} នៅភ្នំពេញ", "ចេញលក់ {}", "ការអនុវត្ត {}", "មហោស្រព {}", "ការដាក់ស្នើ {}"],
    "TIME":     ["ប្រជុំ {}", "ចាប់ផ្តើម {}", "ផ្សាយនៅ {}", "ខ្ញុំទៅ {}",
                 "ឈប់ {}", "ដល់ផ្ទះ {}", "ភ្ញាក់ {}", "បិទនៅ {}"],
    "DURATION": ["រត់ {} ហើយ", "សម្រាក {}", "ធ្វើការ {}", "សិក្សា {}",
                 "នៅទីនេះ {}", "ដំណើរ {} ទៅ", "រង់ចាំ {}", "កាន់កាប់ {}"],
    "YEAR":     ["កើតនៅ {}", "សម័យ {}", "ការតាំងពី {}", "{} នៃប្រវត្តិសាស្ត្រ",
                 "ចាប់តាំងពី {}", "បន្ទាប់ពី {}", "នៅ {}", "នៅសម័យ {}"],
    "MONEY":    ["តម្លៃ {}", "ចំណាយ {}", "បានបង់ {}", "ប្រាក់ឧបត្ថម្ភ {}",
                 "ប្រាក់ខែ {}", "ការដាក់ប្រាក់ {}", "ហួសពី {}", "តម្លៃជា {}"],
    "PERCENT":  ["បានកើនឡើង {}", "ការធ្លាក់ចុះ {}", "ប្រាក់ចំណេញ {}", "ការបោះឆ្នោត {}",
                 "ការគាំទ្រ {}", "ការអនុម័ត {}", "ហានិភ័យ {}"],
    "MEASURE":  ["ចម្ងាយ {}", "ទម្ងន់ {}", "កម្ពស់ {}", "សីតុណ្ហភាព {}",
                 "ល្បឿន {}", "ផ្ទៃក្រឡា {}", "ប្រវែង {}", "បរិមាណ {}"],
    "TELEPHONE":["ទូរស័ព្ទ {}", "ហៅទៅ {}", "លេខ {}", "ទាក់ទង {}",
                 "ផ្ញើ SMS ទៅ {}", "ផ្ញើទៅ {}", "ហៅ {}", "ផ្ទះលេខ {}"],
    "EMAIL":    ["ផ្ញើទៅ {}", "អ៊ីមែល {}", "ទាក់ទងតាម {}", "សួរ {}",
                 "ចុះឈ្មោះ {}", "សរសេរទៅ {}", "មើល {}"],
    "ID":       ["លេខ {}", "កូដ {}", "លេខសម្គាល់ {}", "យោង {}",
                 "ឯកសារ {}", "តាមដាន {}", "លេខវិក្កយបត្រ {}"],
}

def _kh(s, p=0.5): return arabic_to_khmer(s) if random.random() < p else s

def gen_cardinal():
    mag = random.choices([0,1,2,3,4,5,6,7], weights=[5,12,16,18,18,14,12,5])[0]
    n = random.randint(0,9) if mag==0 else random.randint(10**(mag-1), 10**mag-1)
    s = f"{n:,}" if (n >= 1000 and random.random() < 0.25) else str(n)
    return _kh(s)

def gen_ordinal():
    n = random.randint(1, random.choice([20,100,1000]))
    return f"ទី{' ' if random.random()<0.25 else ''}{_kh(str(n))}"

def gen_decimal():
    w = random.randint(0,1000); fd = random.randint(1,4)
    return _kh(f"{w}.{str(random.randint(0,10**fd-1)).zfill(fd)}")

def gen_fraction():
    num, den = random.randint(1,99), random.randint(2,100)
    if random.random() < 0.2:
        return _kh(f"{random.randint(1,20)} {num}/{den}")
    return _kh(f"{num}/{den}")

def gen_range():
    a = random.randint(0,1000); b = a + random.randint(1,500)
    return _kh(f"{a}{random.choice(['-','-','-','\u2013'])}{b}")

_START = date(1990,1,1); _END = date(2030,12,31); _RD = (_END-_START).days
def gen_date():
    d = _START + timedelta(days=random.randint(0,_RD))
    if random.random() < 1/3:
        return _kh(f"{d.year:04d}-{d.month:02d}-{d.day:02d}", p=0.4)
    sep = random.choice(["/","-"])
    return _kh(f"{d.day:02d}{sep}{d.month:02d}{sep}{d.year}", p=0.4)

def gen_time():
    h, m = random.randint(0,23), random.randint(0,59)
    prefix = random.choice(["ម៉ោង ","ម៉ោង",""])
    body = f"{h}:{m:02d}"
    if random.random() < 0.25:
        body += f":{random.randint(0,59):02d}"
    return _kh(prefix+body, p=0.4)

_DUR = ["h","hr","hrs","hour","hours","min","mins","minute","minutes",
        "sec","secs","second","seconds","day","days","wk","wks","week","weeks",
        "mo","mos","month","months","yr","yrs","year","years"]
_KDUR = ["ម៉ោង","នាទី","វិនាទី","ថ្ងៃ","សប្តាហ៍","ខែ","ឆ្នាំ"]
def gen_duration():
    n = random.randint(1,100)
    if random.random() < 0.45:
        return _kh(f"{n} {random.choice(_KDUR)}", p=0.4)
    sp = " " if random.random()<0.4 else ""
    return _kh(f"{n}{sp}{random.choice(_DUR)}", p=0.25)

def gen_year():
    y = random.randint(1900,2100)
    style = random.choice(["kha-sa","pu-sa","chnam","chnam"])
    if style == "kha-sa": s = f"គ.ស. {y}"
    elif style == "pu-sa": s = f"ព.ស. {y+543}"
    else: s = f"ឆ្នាំ{y}"
    return _kh(s, p=0.55)

_D_CUR = ["$","USD","ដុល្លារ","dollar","dollars"]
_R_CUR = ["៛","KHR","រៀល","riel","riels"]
def gen_money():
    w = random.randint(1,10000); has_c = random.random() < 0.35
    if has_c: amt = f"{w}.{random.randint(0,99):02d}"
    elif w >= 1000 and random.random()<0.3: amt = f"{w:,}"
    else: amt = str(w)
    cur = random.choice(_D_CUR if random.random()<0.6 else _R_CUR)
    sp = " " if random.random()<0.4 else ""
    s = (cur+sp+amt) if random.random()<0.5 else (amt+sp+cur)
    return _kh(s, p=0.25)

def gen_percent():
    w = random.randint(0,100)
    amt = f"{w}.{random.randint(1,99)}" if random.random()<0.3 else str(w)
    sign = random.choice(["%","%","%","‰"])
    sp = " " if random.random()<0.25 else ""
    return _kh(f"{amt}{sp}{sign}", p=0.35)

_MU = ["km","cm","mm","m","kg","mg","g","ml","l","L","ha","km/h","km²","m²","°C","°F","°","t"]
def gen_measure():
    u = random.choice(_MU)
    w = random.randint(0,200) if u in ("°C","°F","°","km/h") else random.randint(1,5000)
    if u in ("km","kg","m","cm","°C","km/h") and random.random()<0.3:
        amt = f"{w}.{random.randint(0,99):02d}"
    else: amt = str(w)
    sp = " " if random.random()<0.4 else ""
    return _kh(f"{amt}{sp}{u}", p=0.25)

def gen_telephone():
    style = random.choice(["space","hyphen","plus855","nosep"])
    n = random.choice([9,10])
    digits = "0" + str(random.randint(1,9)) + "".join(str(random.randint(0,9)) for _ in range(n-2))
    if style == "plus855":
        rest = digits[1:]; sep = random.choice([" ","-"])
        parts, i = [], 0
        while i < len(rest):
            g = random.choice([2,3,4]); parts.append(rest[i:i+g]); i += g
        s = f"+855{sep}" + sep.join(parts)
    elif style in ("space","hyphen"):
        sizes = [3,3,3] if n==9 else [3,3,4]
        parts, i = [], 0
        for sz in sizes: parts.append(digits[i:i+sz]); i += sz
        s = (" " if style=="space" else "-").join(parts)
    else: s = digits
    return _kh(s, p=0.3)

_LOCAL  = ["sok","dara","srey","puthy","admin","info","contact","support","hello","sales","user","team","office"]
_DOMAIN = ["gmail","yahoo","hotmail","outlook","example","company","ngo","kh","anbk"]
_TLD    = ["com","org","net","kh","com.kh","org.kh","edu","gov"]
def gen_email():
    local = random.choice(_LOCAL)
    if random.random() < 0.3: local += str(random.randint(1,999))
    if random.random() < 0.2: local += "." + random.choice(_LOCAL)
    return f"{local}@{random.choice(_DOMAIN)}.{random.choice(_TLD)}"

_UP = "ABCDEFGHJKLMNPQRSTUVWXYZ"
def gen_id():
    letters = "".join(random.choice(_UP) for _ in range(random.randint(1,4)))
    digits  = "".join(str(random.randint(0,9)) for _ in range(random.randint(2,8)))
    style = random.choice(["LD","DL","L-D","D-L","LDLD"])
    if style=="L-D":  return f"{letters}-{digits}"
    if style=="D-L":  return f"{digits}-{letters}"
    if style=="DL":   return f"{digits}{letters}"
    if style=="LDLD": return f"{letters}{digits}-{letters[:2]}{digits[:2]}"
    return f"{letters}{digits}"

COUNTS = {
    "CARDINAL":7000,"ORDINAL":7000,"DECIMAL":7000,"FRACTION":7000,"RANGE":7000,
    "DATE":8000,"TIME":7000,"DURATION":7000,"YEAR":6000,"MONEY":8000,
    "PERCENT":6000,"MEASURE":8000,"TELEPHONE":6000,"EMAIL":6000,"ID":6000,
}
GENERATORS = {
    "CARDINAL":gen_cardinal,"ORDINAL":gen_ordinal,"DECIMAL":gen_decimal,
    "FRACTION":gen_fraction,"RANGE":gen_range,"DATE":gen_date,"TIME":gen_time,
    "DURATION":gen_duration,"YEAR":gen_year,"MONEY":gen_money,
    "PERCENT":gen_percent,"MEASURE":gen_measure,"TELEPHONE":gen_telephone,
    "EMAIL":gen_email,"ID":gen_id,
}

def make_record(cat):
    span = GENERATORS[cat]()
    carrier = random.choice(CARRIERS[cat])
    sentence = carrier.replace("{}", span)
    start = sentence.index(span); end = start + len(span)
    return {"label":cat,"span":span,"sentence":sentence,
            "start":start,"end":end,"normalized":_NM.normalize(span)}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="dataset.jsonl")
    p.add_argument("--scale", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    random.seed(args.seed)
    counts = {c: max(1, int(round(n*args.scale))) for c,n in COUNTS.items()}
    records = [make_record(c) for c,n in counts.items() for _ in range(n)]
    random.shuffle(records)
    with open(args.out, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(records):,} examples to {args.out}")
    for c,n in counts.items(): print(f"  {c:10s} {n:>6,}")

if __name__ == "__main__":
    main()