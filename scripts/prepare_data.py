"""
Build data/cooc_data.json from the two raw archives.

Usage:
    python scripts/prepare_data.py path/to/metadata.zip path/to/texts.zip

Each text keeps its token sequence (vocabulary ids, in order), the token index where each
sentence starts, and the French translation of each sentence. Tokens without a
transliteration (lacunae, notes) are not stored, so they do not count as positions.
Vocabulary entries are (French gloss or null, transliteration) pairs.
"""
import io, json, re, sys, zipfile, os
import openpyxl

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'cooc_data.json')

REIGN_ORDER = [
    "Amosis (Iahmès)", "Touthmosis Ier", "Touthmosis II", "Hatshepsout", "Touthmosis III",
    "Amenhotep II", "Touthmosis IV", "Amenhotep III", "Amenhotep IV / Akhénaton",
    "Toutankhaton / Toutankhamon", "Aÿ", "Horemheb", "Ramsès Ier", "Séthy Ier", "Ramsès II",
    "Mérenptah", "Séthy II", "Amenmès", "Siptah", "Sethnakht", "Ramsès III", "Ramsès IV",
    "Ramsès V", "Ramsès VI", "Ramsès VII", "Ramsès VIII", "Ramsès IX", "Ramsès X", "Ramsès XI",
    "Pinedjem I", "Pinedjem II", "Chechonq I", "Takelot I", "Osorkon II", "Takelot II",
    "Petoubastis", "Chechonq III", "Chechonq V", "Pi(ânkh)y", "Tefnakht", "Chabaka", "Taharqa",
    "Tantamani", "Psammétique I", "Apriès", "Amasis",
]
DYN_ORDER = ["17e dynastie", "17e-18e dynastie", "18e dynastie", "18e-19e dynastie",
             "19e dynastie", "19e-20e", "20e dynastie", "20e-21e dynastie", "21e dynastie",
             "22e dynastie", "23e dynastie", "24e dynastie", "25e dynastie", "26e dynastie"]


def read_metadata(zf):
    genre, date = {}, {}
    for name in zf.namelist():
        if '__MACOSX' in name or not name.endswith('.txt'):
            continue
        fid = re.search(r'_(\d+)\.txt$', name).group(1)
        raw = zf.read(name).decode('utf-8', 'replace')
        g = re.search(r'^\$Genre:(.*)$', raw, re.M)
        d = re.search(r'^\$Date:(.*)$', raw, re.M)
        genre[fid] = g.group(1).strip() if g else '?'
        date[fid] = d.group(1).strip() if d else '(sans date)'
    return genre, date


def main(meta_zip, texts_zip):
    with zipfile.ZipFile(meta_zip) as zm:
        genre_of, date_of = read_metadata(zm)
    genres = sorted(set(genre_of.values()),
                    key=lambda s: (-sum(1 for v in genre_of.values() if v == s), s))
    gidx = {g: i for i, g in enumerate(genres)}
    labels = set(date_of.values())
    dates = [d for d in REIGN_ORDER + DYN_ORDER if d in labels] + \
            sorted(labels - set(REIGN_ORDER + DYN_ORDER))
    didx = {d: i for i, d in enumerate(dates)}

    entries, vocab = {}, []

    def eid(key):
        if key not in entries:
            entries[key] = len(vocab)
            vocab.append([key[1], key[0]])
        return entries[key]

    texts = []
    with zipfile.ZipFile(texts_zip) as zt:
        names = sorted(n for n in zt.namelist() if '__MACOSX' not in n and n.endswith('.xlsx'))
        for name in names:
            fid = re.search(r'(\d+)\.xlsx$', name).group(1)
            ws = openpyxl.load_workbook(io.BytesIO(zt.read(name)), read_only=True).worksheets[0]
            rows = list(ws.iter_rows(values_only=True))
            hdr = rows[0]
            ti, wi = hdr.index('translit'), hdr.index('word_transl')
            si, sti = hdr.index('ID_sentence'), hdr.index('sentence_transl')
            ni = hdr.index('text_name')
            tokens, starts, trs = [], [], []
            cur, title = object(), None
            for r in rows[1:]:
                if r is None:
                    continue
                if title is None and r[ni]:
                    title = str(r[ni]).strip()
                if r[ti] is None or not str(r[ti]).strip():
                    continue
                sid = r[si]
                if sid != cur:
                    cur = sid
                    starts.append(len(tokens))
                    trs.append(str(r[sti]).strip() if r[sti] else '')
                tr = str(r[ti]).strip()
                g = r[wi]
                g = str(g).strip() if g is not None and str(g).strip() else None
                tokens.append(eid((tr, g)))
            texts.append({'n': title or fid, 'f': int(fid), 'd': didx[date_of[fid]],
                          'g': gidx[genre_of[fid]], 't': tokens, 's': starts, 'tr': trs})

    data = {'vocab': vocab, 'genres': genres, 'dates': dates, 'texts': texts}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print(f'texts: {len(texts)}  vocabulary: {len(vocab)}  genres: {len(genres)}  dates: {len(dates)}')
    print(f'tokens: {sum(len(t["t"]) for t in texts)}  sentences: {sum(len(t["s"]) for t in texts)}')
    print(f'wrote {os.path.normpath(OUT)}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
