"""Count airport-name surface forms in the 14 overlays and their map labels (read-only).

  python3 tools/airport_names.py --json .work/airports.json
  python3 tools/airport_names.py --lang fi cs
  python3 tools/airport_names.py --ref origin/main --json .work/airports-before.json
  python3 tools/airport_names.py --strict   # exit 1 on half-translated station names

Read-only: it never edits content or site files, so it is safe to rerun at any time.

Inventory starts with English airport.name/IATA fields, supplements explicit English Airport (IATA)
mentions, and reads site/entry-table.json without editing it. Map names are included. Body forms without a recognizable name core/IATA are printed as unassigned candidates rather
than guessed. Full airport.name-field counts are exhaustive. Counts are
occurrences in string fields, not an error score: inflections, short forms, station/product names
and quoted official source titles need contextual review. Mongolia and site strings are reported
as read-only. --ref reads a Git snapshot so before/after use the same scanner.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LANGS = 'cs da de es fi fr hu it nl no pl pt ro sv'.split()
NOUN = {
 'cs': r'letišt[ěií](?:m|ch)?', 'da': r'lufthavn(?:en|e|ens)?',
 'de': r'Flugh(?:afen|afens|äfen)', 'es': r'aeropuerto(?:s)?',
 'fi': r'(?:lentoasem|lentokent)[\wäöå]*', 'fr': r'aéroport(?:s)?',
 'hu': r'repülőter[\wőű]*|repülőtér[\wőű]*', 'it': r'aeroporto|aeroporti',
 'nl': r'luchthaven(?:s)?|vliegveld(?:en)?', 'no': r'lufthavn(?:en|er)?|flyplass(?:en|er)?',
 'pl': r'lotnisk[\wąęłóśźżćń]*|port(?:u|em|ach)?\s+lotnicz[\wąęłóśźżćń]*',
 'pt': r'aeroporto(?:s)?', 'ro': r'aeroport(?:ul|ului|uri|urile)?',
 'sv': r'flygplats(?:en|er|ens)?',
}
WORD = re.compile(r"[\w]+(?:[’'–-][\w]+)*", re.UNICODE)
GENERIC = re.compile(r'^(?:international\w*|internacional\w*|internationa\w*|kansainväl\w*|mezinárod\w*|nemzetközi|międzynarod\w*|intl)$', re.I)
JOIN = {'de','del','di','do','da','du','des','della','degli','dos','das','of','the','van','von','am','im','din'}
CURRENCY = {'USD','EUR','GBP','JPY','KRW','IDR','VND','THB','TWD','SGD','HKD','MYR','PHP','NPR','INR','LKR','LAK','BND','MOP','BTN','SIM','API','MRT','LRT','KTX','USD','ETA','SDF'}
PROPER = r"[A-Z][A-Za-z’'–-]+"
CODE_NAME = re.compile(rf'({PROPER}(?:\s+(?:{PROPER}|de|of|and|the)){{0,8}}\s+(?i:Airport))\s*\(([A-Z]{{3}})\)')


def station_damage(text, lang):
    """Half-translated signed station names: a local airport noun glued to an English station word
    ("Fukuokan lentoasema Stationilta", "Changin lentoasema -asemalta") or to a signed terminal-station
    number ("Lufthavn Terminal 2·3"). Signed stations keep their English name in every language."""
    rx = re.compile(r'(?<!\w)(?:' + NOUN[lang] + r')(?:\s+(?:Station\w*|station\w*|Terminal\s+\d\s*[·&]\s*\d)|\s+-(?:asem\w*|MRT\b))', re.I)
    return [m.group() for m in rx.finditer(text)]


def strings(obj, path=''):
    if isinstance(obj, dict):
        for k,v in obj.items():
            if k != 'review': yield from strings(v, f'{path}.{k}' if path else k)
    elif isinstance(obj, list):
        for i,v in enumerate(obj): yield from strings(v, f'{path}[{i}]')
    elif isinstance(obj, str): yield path,obj


class Snapshot:
    def __init__(self, ref=None):
        self.ref = ref
        if ref:
            self.files = subprocess.check_output(['git','ls-tree','-r','--name-only',ref,'content','site/entry-table.json'], cwd=ROOT, text=True).splitlines()
            self.files = [x.removeprefix('menavela/') for x in self.files]
        else:
            self.files = [str(x.relative_to(ROOT)) for x in (ROOT/'content').rglob('*.json')] + ['site/entry-table.json']
    def read(self, f):
        if self.ref:
            raw = subprocess.check_output(['git','show',f'{self.ref}:{f}'], cwd=ROOT)
        else: raw = (ROOT/f).read_bytes()
        return json.loads(raw)


def inventory(snapshot):
    airports = defaultdict(lambda: {'names':set(), 'files':set()})
    english = {}
    for f in snapshot.files:
        if '/en/' not in f or not f.endswith('.json'): continue
        d=snapshot.read(f); english[f]=d
        a=d.get('airport',{})
        if a.get('iata') and a.get('name'):
            airports[a['iata']]['names'].add(a['name']);airports[a['iata']]['files'].add(f)
    def core(name):
        return re.sub(r'[^a-z]','',re.sub(r'\b(?:International|Airport)\b','',name,flags=re.I).lower())
    ignored=CURRENCY|{'PDF','AOT','ACV','ACI','CAA'}
    short=re.compile(r"([A-Z][A-Za-z’'–-]+(?:\s+[A-Z][A-Za-z’'–-]+){0,4})\s*\(([A-Z]{3})\)")
    for f,d in english.items():
        for _,text in strings(d):
            matches=list(CODE_NAME.finditer(text))
            matches += [m for m in short.finditer(text) if re.search(r'airport|gateway',text[max(0,m.start()-80):m.end()+80],re.I) or _.startswith('airport.')]
            for m in matches:
                name,code=m.groups()
                if code in ignored or code in airports or re.search(r'Junction|Bureau|Transport Link',name): continue
                name=re.sub(r'^(?:The|From|At|Use|Both|For|Take|In|Via)\s+', '', name)
                name=re.split(r'Airport (?:and|or) ',name)[-1]
                # A typo/agency abbreviation beside an already-known name is not a new airport.
                if not core(name) or any(core(name)==core(n) for a in airports.values() for n in a['names']):continue
                airports[code]['names'].add(name);airports[code]['files'].add(f)
    return {k:{'names':sorted(v['names']),'files':sorted(v['files'])} for k,v in sorted(airports.items())},english


def aliases(airport):
    out=set()
    for name in airport['names']:
        out.add(name)
        clean=re.sub(r'\([^)]*\)','',name).split(',')[0].strip()
        clean=re.sub(r'\s+(?:International\s+)?Airport.*$', '',clean).strip()
        if len(clean)>2:
            out.add(clean)
            if len(clean.split())>2:out.add(' '.join(clean.split()[-2:]))
    return sorted(out,key=len,reverse=True)


def mentions(text, code, names):
    if re.search(rf'\b{re.escape(code)}\b',text):return True
    for name in names:
        for m in re.finditer(re.escape(name),text,re.I):
            if re.search(r'airport',text[max(0,m.start()-30):m.end()+40],re.I):return True
    return False


def phrases(text,lang):
    # Recover the named phrase around its airport noun, keeping the actual grammatical form.
    words=list(WORD.finditer(text));out=set()
    for m in re.finditer(r'(?<!\w)(?:'+NOUN[lang]+r'|Airport)(?!\w)',text,re.I):
        indices=[i for i,w in enumerate(words) if w.start()<m.end() and w.end()>m.start()]
        if not indices:continue
        left,right=indices[0],indices[-1]
        def nameword(i):
            t=words[i].group();return bool(t[0].isupper() or GENERIC.match(t))
        while left>0 and left-indices[0]>-8:
            prev=words[left-1]
            if text[prev.end():words[left].start()].strip():break
            if nameword(left-1):left-=1
            elif prev.group().lower() in JOIN and left>1 and nameword(left-2):left-=2
            else:break
        while right+1<len(words) and right-indices[-1]<8:
            nxt=words[right+1]
            if text[words[right].end():nxt.start()].strip():break
            if nameword(right+1):right+=1
            elif nxt.group().lower() in JOIN and right+2<len(words) and nameword(right+2):right+=2
            else:break
        phrase=text[words[left].start():words[right].end()]
        if re.search(r'\bAirport (?:Express|Rail(?: Link|road)?|Rapid|Limousine|Terminal|Transfer|Shuttle|Taxi|Bus|Link|Hotel|Station|Access|Monorail)\b',phrase,re.I):continue
        if left==indices[0] and right==indices[-1]:continue  # generic unnamed airport
        out.add(phrase)
    return sorted(out)


def scan(snapshot, langs):
    airports,english=inventory(snapshot);variants=defaultdict(Counter);records=[];unresolved=[];station_warnings=[]
    alias_map=defaultdict(set)
    for code,a in airports.items():
        for alias in aliases(a):alias_map[alias.casefold()].add(code)
    name_rx=re.compile('|'.join(re.escape(x) for x in sorted(alias_map,key=len,reverse=True)),re.I)
    code_rx=re.compile(r'\b(?:'+'|'.join(airports)+r')\b')
    def source_codes(text):
        found=set(code_rx.findall(text))
        for m in name_rx.finditer(text):
            if re.search(r'airport',text[max(0,m.start()-30):m.end()+40],re.I):found.update(alias_map[m.group().casefold()])
        return sorted(found)
    fileset=set(snapshot.files)
    for ef,en in english.items():
        primary=en.get('airport',{}).get('iata')
        english_strings=dict(strings(en))
        codes_by_path={path:([primary] if path=='airport.name' and primary in airports else source_codes(text)) for path,text in english_strings.items()}
        for lang in langs:
            tf=ef.replace('/en/',f'/{lang}/')
            if tf not in fileset:continue
            tr=snapshot.read(tf)
            for path,text in strings(tr):
                if path.endswith(('.url','.address')):continue
                for bad in station_damage(text,lang):
                    station_warnings.append({'language':lang,'file':tf,'path':path,'form':bad})
                source=english_strings.get(path,'')
                codes=codes_by_path.get(path,[])
                if not codes:continue
                forms=[text] if path=='airport.name' else phrases(text,lang)
                for form in forms:
                    matched=[c for c in codes if any(re.sub(r'\W','',a).lower() in re.sub(r'\W','',form).lower() for a in aliases(airports[c])) or re.search(rf'\b{c}\b',form)]
                    if path=='airport.name':matched=codes
                    elif not matched:unresolved.append({'language':lang,'file':tf,'path':path,'form':form,'possibleAirports':codes})
                    for c in matched:
                        kind='official-title' if path.startswith('sources[') and path.endswith('.label') and text==source else 'name'
                        variants[(lang,c,kind)][form]+=1
                        records.append({'language':lang,'airport':c,'file':tf,'path':path,'form':form,'text':text,'english':source,'kind':kind,'readOnly':tf.startswith('content/mongolia/')})
    # Map labels have no overlay; only the requested language's names entry is read.
    for f in snapshot.files:
        if not any(x in f for x in ['/routemaps/','/areamaps/']) or not f.endswith('.json'):continue
        d=snapshot.read(f)
        for path,text in strings(d):
            match=re.search(r'\.names\.([a-z]{2})$',path)
            if not match or match[1] not in langs:continue
            lang=match[1]
            for c,a in airports.items():
                if not (re.search(rf'\b{c}\b',text) or any(re.sub(r'\W','',x).lower() in re.sub(r'\W','',text).lower() for x in aliases(a))):continue
                for form in phrases(text,lang):
                    variants[(lang,c,'map')][form]+=1
                    records.append({'language':lang,'airport':c,'file':f,'path':path,'form':form,'text':text,'kind':'map','readOnly':f.startswith('content/mongolia/')})
    # Shared table is deliberately an inventory/deferred list, never a rewrite target.
    table=snapshot.read('site/entry-table.json');shared=[]
    for path,text in strings(table):
        for c,a in airports.items():
            if mentions(text,c,aliases(a)):shared.append({'airport':c,'path':path,'text':text,'readOnly':True})
    grouped=[{'language':l,'airport':c,'kind':kind,'variants':dict(v.most_common())} for (l,c,kind),v in sorted(variants.items())]
    return {'airports':airports,'groups':grouped,'records':records,'unresolved':unresolved,'shared':shared,'stationWarnings':station_warnings,'note':'Surface forms include legitimate inflection/short forms and official titles; counts are not an error score.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ref');p.add_argument('--lang',nargs='+',choices=LANGS,default=LANGS);p.add_argument('--json',type=Path)
    p.add_argument('--strict',action='store_true',help='exit 1 when a signed station name looks half-translated')
    a=p.parse_args();result=scan(Snapshot(a.ref),a.lang)
    if a.json:a.json.parent.mkdir(parents=True,exist_ok=True);a.json.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    print(f"{len(result['airports'])} English-named airports; {len(result['records'])} named-form string occurrences")
    print(f"{len(result['unresolved'])} unassigned body candidates (see JSON; local exonyms need human review)")
    for g in result['groups']:
        print(f"{g['language']} {g['airport']} [{g['kind']}]: "+' / '.join(f'{name} {n}' for name,n in g['variants'].items()))
    for w in result['stationWarnings']:
        print(f"STATION? {w['language']} {w['file']} {w['path']}: {w['form']}")
    print(f"{len(result['stationWarnings'])} half-translated station-name warnings")
    if a.strict and result['stationWarnings']:raise SystemExit(1)


if __name__=='__main__':main()
