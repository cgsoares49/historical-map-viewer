"""Read rows of a workbook even while Excel has it open (shared-mode handle, nothing copied or written)."""
import zipfile, re, io, ctypes, msvcrt, os
from ctypes import wintypes as W
import xml.etree.ElementTree as E
S = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'; R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
DOCS = r'C:\Users\csoar\OneDrive\Documents'
def _shared(path):
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.CreateFileW.restype = W.HANDLE; k.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, ctypes.c_void_p, W.DWORD, W.DWORD, W.HANDLE]
    h = k.CreateFileW(path, 0x80000000, 7, None, 3, 0, None)
    if h == W.HANDLE(-1).value: raise ctypes.WinError(ctypes.get_last_error())
    with os.fdopen(msvcrt.open_osfhandle(h, os.O_RDONLY), 'rb') as f: return zipfile.ZipFile(io.BytesIO(f.read()))
def sheets(book):
    z = _shared(os.path.join(DOCS, book))
    ss = [''.join(t.text or '' for t in si.iter('{%s}t' % S)) for si in E.fromstring(z.read('xl/sharedStrings.xml'))]
    rels = {x.get('Id'): x.get('Target') for x in E.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    out = {}
    for s in E.fromstring(z.read('xl/workbook.xml')).find('{%s}sheets' % S):
        t = rels[s.get('{%s}id' % R)].lstrip('/'); out[s.get('name')] = t if t.startswith('xl/') else 'xl/' + t
    return z, ss, out
def rows(book, sheet):
    """yield (row number, {column: text})"""
    z, ss, out = sheets(book)
    for ev, row in E.iterparse(z.open(out[sheet])):
        if row.tag != '{%s}row' % S: continue
        d = {}
        for c in row.findall('{%s}c' % S):
            v = c.find('{%s}v' % S)
            if v is not None: d[re.match('[A-Z]+', c.get('r')).group()] = ss[int(v.text)] if c.get('t') == 's' else v.text
            elif c.get('t') == 'inlineStr': d[re.match('[A-Z]+', c.get('r')).group()] = ''.join(x.text or '' for x in c.iter('{%s}t' % S))
        if d: yield int(row.get('r')), d
        row.clear()
