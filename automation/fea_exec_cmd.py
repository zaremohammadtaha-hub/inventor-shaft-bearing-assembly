# -*- coding: utf-8 -*-
import sys, time
sys.path.insert(0, r"<WORKSPACE>\scripts\shaft_bearing")
from sb_common import *
cmd = sys.argv[3] if len(sys.argv) > 3 else "FeaCreateSimCmd"
cm = app.CommandManager.ControlDefinitions
target = None
for i in range(1, cm.Count + 1):
    try:
        cd = cm.Item(i)
        if str(cd.InternalName) == cmd:
            target = cd
            break
    except Exception:
        pass
if target is None:
    print("command not found:", cmd, flush=True)
    sys.exit(1)
print("Executing", target.DisplayName, "|", target.InternalName, flush=True)
try:
    target.Execute()
    print("Execute returned", flush=True)
except Exception as e:
    print("Execute err", repr(e)[:200], flush=True)
