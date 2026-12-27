"""Build Dig Deeper's data files from public-domain / CC0 sources.
Usage: python3 -I build_data.py <downloads dir> <site/data dir>
Sources (downloaded as zips from GitHub):
  CrossReferences-org/bible-cross-references (CC0): Berean Standard Bible text + Treasury of Scripture Knowledge refs
  lyteword/mhenry-concise (CC0 edition of Matthew Henry's Concise Commentary, public domain)
  elcafe7/naves-cli data/naves.csv (Nave's Topical Bible, public domain)
"""
import json, re, sys, os, csv, collections
D, OUT = sys.argv[1], sys.argv[2]
CR = f"{D}/CrossReferences-org_bible-cross-references/bible-cross-references-HEAD"
MH = f"{D}/lyteword_mhenry-concise/mhenry-concise-HEAD"
NV = f"{D}/elcafe7_naves-cli/naves-cli-HEAD/data/naves.csv"
USFM = "GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV".split()
for p in ("b", "m", "x"): os.makedirs(f"{OUT}/{p}", exist_ok=True)

books = json.load(open(f"{CR}/json/bible_books.json"))
abbr2id = {b["abbreviation_eng"]: b["id"] for b in books}
verses = json.load(open(f"{CR}/json/bible_verses.json"))
text = collections.defaultdict(lambda: collections.defaultdict(list))
for v in verses:
    if not v["bsb_ch"]: continue
    text[v["book_id"]][(v["bsb_ch"], v["bsb_vs"])].append((v["bsb_sort"], v["bsb_text"] or ""))
meta = []
for b in books:
    bid = b["id"]; t = text[bid]
    nch = max(c for c, _ in t)
    chs = []
    for c in range(1, nch + 1):
        nv = max([vv for cc, vv in t if cc == c] or [0])
        chs.append([" ".join(s for _, s in sorted(t.get((c, vv), []))).strip() for vv in range(1, nv + 1)])
    json.dump(chs, open(f"{OUT}/b/{bid}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    slug = b["name_eng"].lower().replace(" ", "-")
    meta.append({"id": bid, "name": b["name_eng"], "abbr": b["abbreviation_eng"], "usfm": USFM[bid - 1], "slug": slug, "ch": nch, "nv": [len(c) for c in chs]})

# Treasury of Scripture Knowledge (phrase-level, BSB anchors)
xr = collections.defaultdict(dict)
with open(f"{CR}/tsv/crossreferences_bsb.tsv") as f:
    next(f)
    for line in f:
        bk, c, v, anchor, refs = line.rstrip("\n").split("\t")
        bid = abbr2id[bk]
        xr[bid].setdefault(f"{c}.{v}", []).append([anchor, refs])
for bid, d in xr.items():
    json.dump(d, open(f"{OUT}/x/{bid}.json", "w"), ensure_ascii=False, separators=(",", ":"))

# Matthew Henry Concise
def clean(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s); s = re.sub(r"(?<!\w)\*(.+?)\*(?!\w)", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    return s.strip()
for m in meta:
    folder = f"{MH}/{m['slug']}"
    pre = "psalm" if m["slug"] == "psalms" else "chapter"
    intro = open(f"{folder}/_index.md").read().split("---", 2)[2].strip()
    chs = []
    for c in range(1, m["ch"] + 1):
        p = f"{folder}/{pre}-{c}.md"
        if not os.path.exists(p): chs.append(None); continue
        body = open(p).read().split("---", 2)[2]
        outline, secs, cur = [], [], None
        for line in body.split("\n"):
            if line.startswith("# "): continue
            h = re.match(r"## (Verses?|Chapter Outline|Psalm Outline)\s*(.*)", line)
            if h:
                if h.group(1).endswith("Outline"): cur = "O"; continue
                nums = [int(n) for n in re.findall(r"\d+", h.group(2))]
                s, e = (nums[0], nums[-1]) if nums else (1, m["nv"][c - 1])
                cur = [s, e, []]; secs.append(cur); continue
            if cur == "O":
                if line.startswith("- "): outline.append(clean(line[2:]))
            elif cur is not None and line.strip():
                cur[2].append(clean(line))
            elif cur is None and line.strip() and not line.startswith("#"):
                cur = [1, m["nv"][c - 1], [clean(line)]]; secs.append(cur)
        chs.append({"o": outline, "s": [[s, e, "\n\n".join(p)] for s, e, p in secs]})
    json.dump({"intro": clean(intro), "c": chs}, open(f"{OUT}/m/{m['id']}.json", "w"), ensure_ascii=False, separators=(",", ":"))

# Nave's Topical Bible -> [subject, [[label, "ABBR c:v; ..."]]]
code2abbr = {u: books[i]["abbreviation_eng"] for i, u in enumerate(USFM)}
code2abbr["1JHN"] = "1 John"
REF = re.compile(r"\b(1JHN|" + "|".join(USFM) + r") (\d)")
def conv(s):
    return REF.sub(lambda mm: code2abbr[mm.group(1)] + " " + mm.group(2), s)
topics = []
with open(NV, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        subj = row["subject"].strip(); ents = []
        for line in row["entry"].split("\n"):
            line = line.strip()
            if not line: continue
            line = conv(line.lstrip("-").strip())
            mm = re.search(r"\b(" + "|".join(re.escape(a) for a in sorted(set(code2abbr.values()), key=len, reverse=True)) + r") \d", line)
            if mm: ents.append([line[:mm.start()].strip(" ,;:"), line[mm.start():].strip()])
            else: ents.append([line, ""])
        topics.append([subj, ents])
json.dump(topics, open(f"{OUT}/naves.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(meta, open(f"{OUT}/books.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("books", len(meta), "naves topics", len(topics))
