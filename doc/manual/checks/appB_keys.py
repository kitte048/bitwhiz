"""Appendix B's deck keys against the deck reader. Run:
python3 doc/manual/checks/appB_keys.py  ('ok' per check).

Every key the appendix lists (each \\key{...} in a table row's first
column) must be one that src/modules/deck_mod.f95 accepts: a case label of
its key parser, compared in lower case, as the deck is."""
import os, re

def ok(name, cond=True):
    assert cond, name
    print('ok ', name)

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.normpath(os.path.join(here, '..', '..', '..'))
app = open(os.path.join(here, '..', 'chapters', 'appB_deck_keys.tex'),
           encoding='utf-8').read()
src = open(os.path.join(root, 'src', 'modules', 'deck_mod.f95'),
           encoding='utf-8').read()
src += open(os.path.join(root, 'src', 'modules', 'btab_mod.f95'),
            encoding='utf-8').read()

# the keys the appendix lists: the \key{...} at the start of each table row
keys = set()
for line in app.split('\n'):
    m = re.match(r'\s*((?:\\key\{[^}]+\},?\s*)+)&', line)
    if m:
        keys |= {k.lower() for k in re.findall(r'\\key\{([^}]+)\}', m.group(1))}
# the reader's case labels and the burn table's key names (module
# burn_table pads its names with blanks: 'PR      '), in lower case
labels = {x.lower() for x in re.findall(r"'([A-Za-z_0-9]+) *'", src)}
missing = sorted(k for k in keys if k not in labels)
ok('%d keys in Appendix B, each one the deck reader accepts%s'
   % (len(keys), (' (missing: %s)' % missing) if missing else ''),
   not missing and len(keys) > 60)
# and the other way: each key of a block in input/README.md's tables is in
# the appendix
readme = open(os.path.join(root, 'input', 'README.md'), encoding='utf-8').read()
sec = readme[readme.index('## 6. Blocks and keys'):readme.index('## 7.')]
rkeys = set()
keytable = False                  # only the tables headed '| Key |'
for line in sec.split('\n'):
    if line.startswith('| Key'):
        keytable = True
    elif not line.startswith('|'):
        keytable = False
    m = re.match(r'\|\s*((?:`[^`]+`,?\s*)+)\|', line)
    if m and keytable:
        rkeys |= {k.lower() for k in re.findall(r'`([^`]+)`', m.group(1))}
rkeys = {k for k in rkeys if re.fullmatch(r'[a-z_0-9]+', k)}
absent = sorted(k for k in rkeys if k not in keys)
ok('every key of input/README.md, section 6, in Appendix B%s'
   % ((' (absent: %s)' % absent) if absent else ''), not absent)
