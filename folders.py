# folders.py - where each person's files live (0.5.0 folder layout).
#
#   <Genealogy>/Family Research Logs/<Surname> Family/<Full Name> <year> <PID>/
#       Ancestor_Research_Log_<Full Name> <year>.docx / .pdf
#       Ancestor_Story_<Full Name> <year>.docx / .pdf
#       Superseded/   older copies of this person's log and story
#   <Genealogy>/Family Research Logs/XXNot in my line/<Full Name> <year> <PID>/   (people not in your line)
#   <Genealogy>/_data/data_<Full Name> <year>.json   (unchanged - one data file per log)
#
# Surname folder: the surname in the log name, i.e. a woman's maiden name ("Pearl Janet Street (Heaps) 1930" -> Street Family).
# If the maiden name is unknown the log is named after the husband ("Mrs William Gryffin abt 1715" -> Gryffin Family).
# Spelling variants (Stephens / Stevens) get separate folders. No FamilySearch profile: "no PID".
#
# Command line:
#   python3 folders.py "<Full Name> <year>" ["Not in my line"]   prints the person's folder (relative to the Genealogy folder),
#                                                                 creating it, and moves the person's files there from the old
#                                                                 flat layout if they are still in it
#   python3 folders.py --organize            dry run: lists every file that would move from the old flat layout
#   python3 folders.py --organize --apply    moves them (nothing is deleted; Organize_Log_<date>.csv is written)
import os, re, sys, json, glob, shutil, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LOGS = 'Family Research Logs'
NIL = 'XXNot in my line'
OLD_NIL = 'Not in my line'          # folder used before 0.5.0
PID_RE = re.compile(r'[A-Z0-9]{4}-[A-Z0-9]{3,4}')
T = os.path.dirname(os.path.abspath(__file__)); G = os.path.dirname(T)

def _fl(c):
    return c['link'] if isinstance(c, dict) else (c if isinstance(c, str) else ''.join(s['link'] if isinstance(s, dict) else s[0] for s in c))

def pid_of(data):
    for r in data.get('ident', []):
        if 'ID' in _fl(r[0]):
            m = PID_RE.search(_fl(r[1]))
            return m.group() if m else ''
    return ''

def surname(base):
    n = re.sub(r'\s+(abt )?\d{4}$', '', base)       # drop the year
    n = re.sub(r'\s*\(.*?\)', '', n).split()          # drop "(married name)"
    while len(n) > 1 and n[-1].rstrip('.') in ('Jr', 'Sr', 'II', 'III', 'IV'): n = n[:-1]
    return n[-1]

def load(base, g=G):
    f = f'{g}/_data/data_{base}.json'
    return json.load(open(f)) if os.path.exists(f) else {}

def _is_person_dir(name, base):
    if not name.startswith(base + ' '): return False
    rest = name[len(base) + 1:]
    return rest == 'no PID' or bool(PID_RE.fullmatch(rest))

def find(base, g=G):
    """Existing person folder (relative path) or None."""
    root = f'{g}/{LOGS}'
    if not os.path.isdir(root): return None
    for fam in sorted(os.listdir(root)):
        fp = f'{root}/{fam}'
        if not os.path.isdir(fp): continue
        for p in os.listdir(fp):
            if os.path.isdir(f'{fp}/{p}') and _is_person_dir(p, base):
                return f'{LOGS}/{fam}/{p}'
    return None

def in_my_line(rel):
    return not rel.startswith(f'{LOGS}/{NIL}/')

def new_path(base, data, not_in_line=False):
    leaf = f'{base} {pid_of(data) or "no PID"}'
    return f'{LOGS}/{NIL}/{leaf}' if not_in_line else f'{LOGS}/{surname(base)} Family/{leaf}'

def legacy_files(base, g=G):
    """(path, kind) of this person's files still in the old flat layout. kind: 'in', 'nil' or 'sup'."""
    out = []
    for pre in ('Ancestor_Research_Log_', 'Ancestor_Story_'):
        for e in ('docx', 'pdf'):
            if os.path.exists(f'{g}/{pre}{base}.{e}'): out.append((f'{pre}{base}.{e}', 'in'))
            if os.path.exists(f'{g}/{OLD_NIL}/{pre}{base}.{e}'): out.append((f'{OLD_NIL}/{pre}{base}.{e}', 'nil'))
    sup = re.compile(r'^Ancestor_(?:Research_Log|Story)_(.+) \(([^()]+)\)\.(?:docx|pdf)$')
    if os.path.isdir(f'{g}/Superseded'):
        for f in sorted(os.listdir(f'{g}/Superseded')):
            m = sup.match(f)
            if m and m.group(1) == base: out.append((f'Superseded/{f}', 'sup'))
    return out

def _move(src, dst, g, log):
    os.makedirs(os.path.dirname(f'{g}/{dst}'), exist_ok=True)
    if os.path.exists(f'{g}/{dst}'):
        print(f'NOTE: {dst} already exists - {src} left where it is'); return
    shutil.move(f'{g}/{src}', f'{g}/{dst}')
    if log is not None: log.append((src, dst))

def person_folder(base, not_in_line=None, g=G, log=None):
    """Return the person's folder (relative), creating it and moving any old-layout files into it.
    not_in_line: True puts the folder under XXNot in my line, False under the surname folder, None keeps where it is."""
    data = load(base, g)
    rel = find(base, g)
    old = legacy_files(base, g)
    if rel is None:
        if not_in_line is None: not_in_line = any(k == 'nil' for _, k in old)
        rel = new_path(base, data, not_in_line)
    elif not_in_line is not None and in_my_line(rel) == not_in_line:
        dst = new_path(base, data, not_in_line)
        os.makedirs(os.path.dirname(f'{g}/{dst}'), exist_ok=True)
        shutil.move(f'{g}/{rel}', f'{g}/{dst}'); print(f'MOVED folder: {rel} -> {dst}')
        try: os.rmdir(os.path.dirname(f'{g}/{rel}'))   # remove the surname folder if it is now empty
        except OSError: pass
        rel = dst
    os.makedirs(f'{g}/{rel}', exist_ok=True)
    for src, k in old:
        _move(src, f'{rel}/Superseded/{os.path.basename(src)}' if k == 'sup' else f'{rel}/{os.path.basename(src)}', g, log)
    return rel

def organize(apply=False, g=G):
    bases = sorted(os.path.basename(f)[5:-5] for f in glob.glob(f'{g}/_data/data_*.json'))
    plan = []; todo = []
    for b in bases:
        old = legacy_files(b, g)
        if not any(k in ('in', 'nil') for _, k in old) and not find(b, g): continue   # no log for this data file
        rel = find(b, g) or new_path(b, load(b, g), any(k == 'nil' for _, k in old))
        if old: todo.append(b)
        for src, k in old:
            plan.append((src, f'{rel}/Superseded/{os.path.basename(src)}' if k == 'sup' else f'{rel}/{os.path.basename(src)}'))
    for s, d in plan: print(f'{s}  ->  {d}')
    print(f'{len(plan)} files {"moved" if apply else "would move (dry run - add --apply to move them)"}')
    if apply:
        log = []
        for b in todo: person_folder(b, g=g, log=log)
        try: from helpers import _tz; d = datetime.datetime.now(_tz()).strftime('%F')   # your time zone (timezone.txt)
        except Exception: d = datetime.date.today().isoformat()
        with open(f'{g}/Organize_Log_{d}.csv', 'a') as fh:
            for s, t in log: fh.write(f'"{s}","{t}"\n')
        print(f'log: Organize_Log_{d}.csv ({len(log)} moves)')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'): sys.exit(open(__file__).read().split('import os')[0])
    if a[0] == '--organize': organize('--apply' in a)
    else:
        nil = True if len(a) > 1 and a[1].strip().lower() in ('not in my line', NIL.lower()) else None
        print(person_folder(a[0], nil))
