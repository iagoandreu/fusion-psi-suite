"""One-off: hook every suite add-in into the PSD toolbar tab (psd_tab.py).

Generic cores: install/uninstall are renamed _install_native/_uninstall_native and a
wrapper appended that moves the buttons into the PSD tab. Cores that place buttons
through place_button() get that wrapped instead. Idempotent (skips patched files).
Also copies psd_tab.py next to each core and adds it to install.ps1.
"""
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MASTER = os.path.join(ROOT, 'fusion-psd-suite', 'psd_tab.py')

GENERIC = {
    'AlphaShape/as_core.py': "[(CMD_ID, 'surface')]",
    'AxisCylinder/ac_core.py': "[(CMD_ID, 'fit')]",
    'BoneGuide/bg_core.py': "[(CMD_CURVE, 'implant'), (CMD_BASE, 'implant')]",
    'BoneScrew/bs_core.py': "[(CMD_ID, 'implant')]",
    'FibulaPlanner/fib_core.py': "[(CMD_PLAN, 'implant')]",
    'FitPrimitives/fp_core.py': "[(CMD_CYL, 'fit'), (CMD_PLANE, 'fit')]",
    'GlobalRegistration/gr_core.py': "[(CMD_ID, 'mesh')]",
    'IntersectionSketch/ix_core.py': "[(CMD_ID, 'surface')]",
    'OutlinePatch/op_core.py': "[(CMD_ID, 'surface')]",
    'PolygonTrim/pt_core.py': "[(CMD_ID, 'mesh')]",
    'SpiralBevel/sb_core.py': "[(CMD_ID, 'mechanism')]",
    'VoronoiLattice/vl_core.py': "[(CMD_ID, 'surface')]",
}
PLACE = {
    'MeshToPart/mtp_core.py': 'mesh',
    'BatchSTLExport/bse_core.py': 'output',
}
MARK = '# --- PSD toolbar tab'

GEN_TAIL = '''

%s (psd_tab.py, shared by the suite) ----------------------------------- #

PSD_ENTRIES = %s


def install(*args):
    res = _install_native(*args)
    import psd_tab
    psd_tab.adopt(args[1], PSD_ENTRIES)
    return res


def uninstall(ui):
    import psd_tab
    for cid, _g in PSD_ENTRIES:
        psd_tab.unplace(ui, cid)
    _uninstall_native(ui)
'''

PLACE_TAIL = '''

%s (psd_tab.py, shared by the suite) ----------------------------------- #

def place_button(ui, cmd_def, *args, **kw):
    _place_native(ui, cmd_def, *args, **kw)
    import psd_tab
    psd_tab.adopt(ui, [(cmd_def.id, %r)])
    return ['PSD']
'''


def add_to_installer(folder):
    p = os.path.join(ROOT, folder, 'install.ps1')
    s = open(p, encoding='utf-8').read()
    if 'psd_tab.py' in s:
        return
    s2 = re.sub(r"(foreach \(\$f in @\()", r"\1'psd_tab.py', ", s, count=1)
    assert s2 != s, p
    open(p, 'w', encoding='utf-8', newline='').write(s2)


for rel, entries in list(GENERIC.items()) + list(PLACE.items()):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding='utf-8').read()
    folder = rel.split('/')[0]
    shutil.copyfile(MASTER, os.path.join(ROOT, folder, 'psd_tab.py'))
    add_to_installer(folder)
    if MARK in s:
        print('skip', rel)
        continue
    if rel in GENERIC:
        assert s.count('\ndef install(') == 1 and s.count('\ndef uninstall(') == 1, rel
        s = s.replace('\ndef install(', '\ndef _install_native(')
        s = s.replace('\ndef uninstall(', '\ndef _uninstall_native(')
        s = s.rstrip('\n') + GEN_TAIL % (MARK, entries)
    else:
        assert s.count('\ndef place_button(') == 1, rel
        s = s.replace('\ndef place_button(', '\ndef _place_native(')
        s = s.replace('return place_button(ui, cmd_def)', 'return place_button(ui, cmd_def)')
        s = s.rstrip('\n') + PLACE_TAIL % (MARK, entries)
    open(p, 'w', encoding='utf-8', newline='').write(s)
    print('patched', rel)
