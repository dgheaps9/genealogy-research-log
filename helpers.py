# helpers.py - shortcuts for writing the Tree Actions in data.json (citation, then URL).
FS='https://www.familysearch.org/ark:/61903/1:1:'; P='https://www.familysearch.org/tree/person/details/'
def T(s): return [s,False]
def B(s): return [s,True]
def L(cit,url,after=' '): return [T(cit+', '),{'link':url},T(after)]   # citation, then URL
def prof(name,pid,after=' '): return L('FamilySearch Family Tree, '+name+' ('+pid+')',P+pid,after)
# e.g. [B('1. Attach the census. '),T('Open ')]+prof('John Example (1850–1910)','ABCD-123','. ')+[T('Attach ')]+L('United States, Census, 1880',FS+'XXXX-XXX','. ')

# Full FamilySearch-style source citation with access date (use for the Sources table "Source Citation" column).
# e.g. cite('Ohio, County Births, 1841-2003','FamilySearch','Mary Example','1874; birth, Jefferson Township, Tuscarawas, Ohio')
#  -> '"Ohio, County Births, 1841-2003," database, FamilySearch: accessed 1 Nov 2026, Mary Example, 1874; birth, Jefferson Township, Tuscarawas, Ohio.'
import datetime as _dt
from zoneinfo import ZoneInfo as _ZI
import os as _os
def _tz():  # your time zone from _tools/timezone.txt; UTC if missing
    f=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'timezone.txt')
    try: return _ZI(open(f).read().strip() or 'UTC')
    except Exception: return _ZI('UTC')
def today():  # local date on this computer, e.g. '5 Nov 2026'
    d = _dt.datetime.now(_tz()); return f"{d.day} {d:%b %Y}"
def cite(coll, site, name, detail='', accessed=None, kind='database'):
    s = f'"{coll}," {kind}, {site}: accessed {accessed or today()}, {name}'
    return s + (f', {detail}' if detail else '') + '.'
# Research Notes "Searches performed" row: search(site, collection, terms, result)
def search(site, coll, terms, result): return [B('Search: '), T(f'{site} – {coll} – {terms} – Result: {result}')]

# ---- Alert note (added 7 Dec 2026) ----
# Every log ends with a Tree Action giving a ready-to-paste FamilySearch Alert Note that points other users to the
# Research Log and Ancestor Story. Added automatically by refill.py, makemd.py and tracker.py (not stored in data.json).
# Skipped for living people, and if the data's own actions already contain "Add alert note".
# The note asks other users to message the name in _tools/researcher.txt (your name as FamilySearch shows it).
import json as _json, re as _re
ALERT_MARK = 'Add alert note'
def _flat(v):
    if isinstance(v, dict): return v['link']
    if isinstance(v, str): return v
    return ''.join(s['link'] if isinstance(s, dict) else s[0] for s in v)
def _living(d):
    return bool((d.get('story') or {}).get('living')) or 'LIVING' in _json.dumps(d.get('ident', []), ensure_ascii=False)
def _pid(d):
    for r in d.get('ident', []):
        if 'ID' in _flat(r[0]):
            m = _re.search(r'[A-Z0-9]{4}-[A-Z0-9]{3,4}', _flat(r[1]))
            if m: return m.group()
    return ''
def researcher():  # your name as it appears in FamilySearch, from _tools/researcher.txt ('' if missing)
    f = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'researcher.txt')
    try: return open(f).read().strip()
    except Exception: return ''
def alert_action(d, base, n):
    """Tree Action row number n for the person whose log name is base, e.g. 'Annie Beale (Street) 1874'."""
    m = _re.match(r'(.*?) ((?:abt )?\d{4})$', base); name = m.group(1) if m else base
    pid = _pid(d) or 'no PID'
    st = (d.get('story') or {}).get('title')
    story_line = (f'2) {st} (Ancestor Story) – in this person\'s Memories.' if st else
                  f'2) The Life of {name} (Ancestor Story) – in this person\'s Memories.')
    when = _dt.datetime.now(_tz()).strftime('%B %Y')
    who = researcher()
    contact = f'please message {who} through FamilySearch' if who else 'please message the contributor of this note through FamilySearch'
    title = '❗ Review research before changing this person'
    note = ('❗ Before making changes to this record, please review:\n'
            f'1) Ancestor Research Log – {name} ({pid}) – in this person\'s Memories (Documents).\n'
            f'{story_line}\n'
            f'Proceed with caution. The facts, relationships and sources on this page were researched and documented in {when}. '
            f'If you have different evidence, {contact} before editing or merging.')
    row = [B(f'{n}. {ALERT_MARK} (warns other users to read your research before changing this person). '),
           T('First upload the Research Log PDF' + (' and the Ancestor Story PDF' if st else ' (and the Ancestor Story PDF, if written)') +
             ' to this person\'s Memories. Then open the profile: ')]
    row += prof(name, pid, '. ') if pid != 'no PID' else [T('(no FamilySearch profile). ')]
    row += [T('Click the Collaborate tab. In the Notes box, click + Add Note. Copy this into the Title box:\n'),
            B(title), T('\nCopy this into the Note box:\n'), B(note),
            T('\n' + ('' if st else 'If no Ancestor Story has been written or uploaded, delete line 2. ') +
              'Tick the Alert note checkbox and click Save. Open the Details tab and check that the "Important research has been done on this person" banner shows. '
              'If FamilySearch says an alert note already exists, untick the box and cancel; open the existing alert note, click Edit, paste the note text below what is there, and Save.')]
    return [row]
def actions_with_alert(d, base):
    acts = list(d.get('actions', []))
    if _living(d) or any(ALERT_MARK.lower() in _flat(a).lower() for a in acts):
        return acts
    return acts + alert_action(d, base, len(acts) + 1)
