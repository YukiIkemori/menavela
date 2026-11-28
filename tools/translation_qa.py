"""Quality scans for a country's translations, beyond translation_check.py (which checks structure and numbers).

  python3 tools/translation_qa.py COUNTRY [LANG ...]                 all scans, summary per language
  python3 tools/translation_qa.py short COUNTRY [LANG ...] [--build CHARS]
      Strings much shorter than the English (under 72% of the length expected for the language): almost
      always compressed, note-like translations that dropped conditions. --build writes retranslation
      packets .work/qa/COUNTRY/short/LANG-NN.json = [{"file", "path", "en", "text"}].
  python3 tools/translation_qa.py register COUNTRY [LANG ...] [--build CHARS]
      Strings that may use the wrong form of address (or Brazilian words in pt). Many are false positives.
      --build writes .work/qa/COUNTRY/register/LANG-NN.json = [{"file", "path", "text"}].
  python3 tools/translation_qa.py lang COUNTRY [LANG ...]          strings that look like another language
  python3 tools/translation_qa.py dup COUNTRY [LANG ...]           long strings identical in two languages

Inline links [anchor](country/slug): the scans measure and match the anchor text only; the packets keep the
markup so the translator sees it. A retranslation keeps every target, in the same order (patch_strings checks).

Fix a packet by writing {"FILE#PATH": new text} for the strings you change to LANG-NN.out.json beside it,
then: python3 tools/patch_strings.py packet .work/qa/COUNTRY/short/LANG-NN.json .work/qa/COUNTRY/short/LANG-NN.out.json
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_paths import LANGS, ROOT, read_json, scalar_entries  # noqa: E402
from inline_links import strip_valid_links as plain  # noqa: E402

# Usual length of a full translation relative to the English (medians of the reviewed Thailand edition).
FACTOR = {'de': 1.05, 'fr': 1.15, 'it': 1.12, 'es': 1.12, 'pt': 1.1, 'ro': 1.1, 'nl': 1.08, 'sv': 1.0, 'da': 1.0,
          'no': 1.0, 'fi': 1.05, 'pl': 1.05, 'cs': 1.0, 'hu': 1.05}
SHORT = 0.72

W = r'(?<![\w-])(?:%s)(?![\w-])'
SENT = r'(?:^|[.!?;:]\s+|\(|\*\*)(?:%s)(?![\w-])'
IT_V = ('Prenota|Controlla|Scegli|Porta|Evita|Considera|Chiedi|Tieni|Verifica|Calcola|Prendi|Lascia|Ricorda|Aspettati|'
        'Pianifica|Usa|Compra|Parti|Arriva|Dedica|Prevedi|Conta|Metti|Cerca|Segui|Fermati|Goditi|Assaggia|Fai|Vai|Vieni|'
        'Dormi|Mangia|Bevi|Paga|Cambia|Scarica|Attiva|Rispetta|Indossa|Copri|Togli|Sali|Scendi|Prova|Punta|Scopri|'
        'Informati|Concediti|Prenditi|Organizzati|Abbina|Inizia|Inserisci|Riserva|Unisciti|Approfitta|Tieniti|Rientra|'
        'Raggiungi|Esplora|Visita|Parcheggia|Noleggia|Sfrutta|Portati|Non perdere|Non dimenticare|Acquista|Ricordati|'
        'Consulta|Programma|Valuta|Opta|Affidati|Spostati|Concentrati|Rivolgiti|Fai attenzione|Tieni presente|Regola|'
        'Pernotta|Alloggia|Combina|Aggiungi|Imbarcati|Muoviti|Mettiti|Preparati|Rilassati|Sappi|Ammira|Cammina|'
        'Passeggia|Dirigiti|Torna|Procurati|Porta con te|Segna|Annota')
RO_V = ('Verifică|Alege|Rezervă|Ia|Planifică|Evită|Cere|Păstrează|Adu|Mergi|Vino|Cumpără|Plătește|Descarcă|Folosește|'
        'Ține|Lasă|Încearcă|Caută|Vizitează|Pornește|Bea|Mănâncă|Pleacă|Urcă|Coboară|Alocă|Fă|Nu uita|Ai grijă|'
        'Pregătește|Combină|Începe|Programează|Rămâi|Intră|Sună|Întreabă|Treci|Stai|Consultă|Confirmă|Calculează|'
        'Gândește|Adaugă|Ține cont|Acordă|Dedică|Profită|Explorează|Plimbă-te|Îndreaptă-te|Oprește-te|Bucură-te|'
        'Asigură-te|Informează-te|Pregătește-te|Ia-ți|Fii|Respectă|Poartă|Acoperă|Gustă|Continuă|Urmează|'
        'Întoarce-te|Petrece|Cazează-te|Înnoptează|Notează|Compară|Schimbă|Retrage|Activează|Instalează')
REGISTER = {  # what to look for = the WRONG register (see docs/english-edition-rules.md section 13)
    'de': re.compile(W % 'du|dich|dir|dein|deine|deinen|deinem|deiner|deines|euch|euer|eure|euren|eurem|eurer', re.I),
    'fr': re.compile(W % 'tu|toi|ton|tes|ta|tien|tienne' + r"|(?<![\w-])t['’](?=[aeiouyéèhâ])", re.I),
    'it': re.compile(W % 'tu|ti|tuo|tua|tuoi|tue|te' + '|' + W % 'Lei|Suo|Sua|Suoi|Sue' + '|' + SENT % IT_V),
    'ro': re.compile('(?i:' + W % 'tu|te|ți|ţi|tău|tale|tine|ta|tăi|poți|vei|ești|vrei|ai nevoie|dacă ai|îți|ți-|te-|-ți|-te'
                     + ')|' + SENT % RO_V),
    'cs': re.compile(W % ('ty|tě|tebe|tobě|tebou|ti|tvůj|tvoje|tvá|tvé|tvého|tvému|tvém|tvým|tvými|tvou|tví|vezmi|vyber|'
                          'zkontroluj|naplánuj|rezervuj|počítej|nech|jdi|jeď|kup|zaplať|zeptej|vyraz|navštiv|ochutnej|dej|'
                          'přijď|nezapomeň|připrav|užij|zastav|projdi|sleduj|použij|můžeš|budeš|chceš|máš|potřebuješ|jsi|'
                          'dostaneš|zjistíš|najdeš|platíš|pojedeš|vyrazíš'), re.I),
    'hu': re.compile(W % r'te|téged|neked|veled|tőled|hozzád|nálad|rólad|magad|magadnak|magadat|magaddal|tiéd'
                     + r'|(?<![\w-])\w+(?:jd|ld|zd|sd|yd|dd|lj|nj|rj|gj|kj|tj|dj|vj|hatsz|hetsz|hatod|heted|asz|esz|osz|'
                       r'tsz|dsz|lsz|nsz|ksz|psz|gsz|rsz|ed|od|öd|ad)(?![\w-])', re.I),
    'es': re.compile(W % ('usted|ustedes|consulte|reserve|elija|compruebe|tenga|lleve|evite|pregunte|visite|planifique|'
                          'confirme|cuente|espere|considere|utilice|deje|tome|pida|pague|lea|compare|escoja|vaya|haga|vea|'
                          'siga|dedique|calcule|prevea|aproveche|recuerde|asegúrese|empiece|termine|combine|alójese|duerma|'
                          'coma|beba|pruebe|camine|suba|baje|cruce|llegue|salga|vuelva|traiga|póngase|quítese|cúbrase|'
                          'infórmese|diríjase|acérquese|quédese|disfrute|descubra|explore|añada|incluya|organice|prepare|'
                          'revise|verifique|guarde|cambie|retire|descargue|active|instale|compre|alquile|contrate|negocie|'
                          'respete|no olvide|tenga en cuenta|sepa'), re.I),
    'nl': re.compile(W % 'u|uw|uzelf', re.I),
    'sv': re.compile(W % 'ni|er|ert|era', re.I),
    'no': re.compile(W % 'dere|deres', re.I),
    'da': re.compile(W % 'I|jer|jeres'),
    'pl': re.compile(W % 'Pan|Pani|Pana|Panu|Panią|Państwo|Państwa|Państwu'),
    'pt': re.compile(W % 'ônibus|trem|trens|celular|celulares|café da manhã|banheiro|aeromoça', re.I),
}
STOP = {
    'de': 'und der die das nicht mit für ist sie ein eine auf bei oder auch', 'fr': 'et le la les des une est pour dans vous sur avec pas du',
    'it': 'il di che è per una con non della sono dei gli le nel la', 'es': 'y la el los las que del una con para por es en tu se al',
    'sv': 'och att det som för med är på av en ett inte kan', 'nl': 'het een van dat voor met niet je op is zijn ook naar',
    'da': 'og det at er en til på med for som ikke af kan', 'no': 'og det er en til på med for som ikke av kan å',
    'fi': 'ja on että ei se voi tai kun myös ovat jos ole', 'pl': 'i w na z że nie się do jest to od lub przez',
    'pt': 'e o os as do da que um uma para com não é', 'cs': 'a v na se je že s z do pro nebo to jsou',
    'hu': 'és a az hogy nem egy is van meg csak vagy ha be', 'ro': 'și în cu este pentru nu un o din sau pe',
    'en': 'the and of to is for with you are on in or it'}
STOP = {k: {w for w in v.split() if len(w) > 1 or w in 'èéå'} for k, v in STOP.items()}  # 'a', 'e', 'i' are in many languages


def overlays(country, lang):
    """(file, path, english, translation) for every article string of one language."""
    folder = ROOT / 'content' / country
    photos = read_json(folder / 'photos.json')
    for en_path in sorted((folder / 'en').glob('*.json')):
        tr_path = folder / lang / en_path.name
        if not tr_path.exists():
            continue
        en = dict(scalar_entries(read_json(en_path), photos))
        for path, text in scalar_entries(read_json(tr_path)):
            yield f'content/{country}/{lang}/{en_path.name}', path, en.get(path, ''), text


def scan_short(country, lang):
    out = []
    for f, path, en, text in overlays(country, lang):
        if len(plain(en)) < 60 or path.startswith(('keywords', 'sources')) or path.endswith(('.name', '.label')):
            continue
        if len(plain(text)) < SHORT * FACTOR.get(lang, 1.0) * len(plain(en)):
            out.append({'file': f, 'path': path, 'en': en, 'text': text})
    return out


def scan_register(country, lang):
    pat = REGISTER.get(lang)
    if not pat:
        return []
    out = []
    for f, path, _, text in overlays(country, lang):
        if path.startswith(('keywords', 'photos', 'sources')) or path.endswith(('.name', '.label', '.location', '.title')) \
                or path in ('name', 'province', 'title'):
            continue
        if pat.search(plain(text)):
            out.append({'file': f, 'path': path, 'text': text})
    return out


def scan_lang(country, lang):
    out = []
    for f, path, _, text in overlays(country, lang):
        words = re.findall(r'\w+', plain(text).lower())
        if len(words) < 12:
            continue
        score = {k: sum(w in v for w in words) for k, v in STOP.items()}
        best = max(score, key=score.get)
        if best != lang and score[best] >= 4 and score[lang] * 3 <= score[best] and not {best, lang} <= {'da', 'no'}:
            out.append((f, path, best, text[:80]))
    return out


def scan_dup(country, langs):
    seen, out = {}, []
    for lang in langs:
        for f, path, _, text in overlays(country, lang):
            if len(plain(text)) < 40 or path.startswith(('sources', 'offers')):
                continue
            key = (Path(f).name, path, plain(text))
            if key in seen and {seen[key], lang} != {'da', 'no'}:
                out.append((f, path, seen[key], text[:70]))
            seen[key] = lang
    return out


def build(kind, country, lang, rows, size):
    folder = ROOT / '.work' / 'qa' / country / kind
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob(f'{lang}-[0-9][0-9].json'):
        old.unlink()
    n, cur, length = 0, [], 0
    for row in rows + [None]:
        if row:
            cur.append(row)
            length += len(row['text']) + len(row.get('en', ''))
        if cur and (row is None or length >= size):
            n += 1
            (folder / f'{lang}-{n:02d}.json').write_text(json.dumps(cur, ensure_ascii=False, indent=1) + '\n')
            cur, length = [], 0
    print(f'  {n} packets in {folder.relative_to(ROOT)}/{lang}-NN.json')


def main():
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    args = [a for a in sys.argv[1:]]
    size = 0
    if '--build' in args:
        i = args.index('--build')
        size = int(args[i + 1])
        del args[i:i + 2]
    cmd = args.pop(0) if args and args[0] in ('short', 'register', 'lang', 'dup') else 'all'
    if not args:
        sys.exit(__doc__)
    country, langs = args[0], args[1:] or LANGS
    if not (ROOT / 'content' / country / 'en').is_dir():
        sys.exit(f'no content/{country}/en')
    if cmd in ('short', 'register'):
        for lang in langs:
            rows = scan_short(country, lang) if cmd == 'short' else scan_register(country, lang)
            print(f'{lang}: {len(rows)} {cmd} strings in {len({r["file"] for r in rows})} files')
            if cmd == 'short' and not size:
                for r in rows[:5]:
                    print(f'   {r["file"]}#{r["path"]}: {len(r["text"])}/{len(r["en"])} chars: {r["text"][:70]}')
            if size:
                build(cmd, country, lang, rows, size)
    elif cmd == 'lang':
        rows = [r for lang in langs for r in scan_lang(country, lang)]
        for f, path, best, text in rows:
            print(f'{f}#{path} looks like {best}: {text}')
        print(f'{len(rows)} strings look like another language')
    elif cmd == 'dup':
        rows = scan_dup(country, langs)
        for f, path, other, text in rows:
            print(f'{f}#{path} = {other}: {text}')
        print(f'{len(rows)} strings identical across languages')
    else:
        dup = len(scan_dup(country, langs))
        print('lang  short  register  other-language')
        for lang in langs:
            print(f'{lang:4} {len(scan_short(country, lang)):6} {len(scan_register(country, lang)):9} {len(scan_lang(country, lang)):15}')
        print(f'identical across languages: {dup}')
        print('short = compressed (retranslate); register = candidates only (many false positives); see --help')


if __name__ == '__main__':
    main()
