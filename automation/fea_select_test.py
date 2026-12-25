# -*- coding: utf-8 -*-
import sys, time
sys.path.insert(0, r'<WORKSPACE>')
from inventor_bridge import connect
from win32com.client import constants as C
from inv_helpers import cast
app = connect()
doc = cast(app.ActiveDocument, 'PartDocument'); comp = doc.ComponentDefinition
args = sys.argv[3:]
face_idx = int(args[0]) if len(args) > 0 else 14
cmdname = args[1] if len(args) > 1 else 'FeaCreateConstrPinCmd'
body = comp.SurfaceBodies.Item(1)
face = body.Faces.Item(face_idx)
ss = doc.SelectSet
try: ss.Clear()
except Exception as e: print('clear warn', str(e)[:60])
ss.Select(face)
print('selected count', ss.Count)
cm = app.CommandManager.ControlDefinitions
target = None
for i in range(1, cm.Count + 1):
    cd = cm.Item(i)
    if str(cd.InternalName) == cmdname:
        target = cd; break
print('cmd', target.DisplayName, 'enabled', target.Enabled)
try:
    target.Execute(); print('exec returned')
except Exception as e:
    print('exec err', repr(e)[:160])
