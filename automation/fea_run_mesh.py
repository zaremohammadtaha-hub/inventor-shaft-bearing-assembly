# -*- coding: utf-8 -*-
"""Change FEA mesh average size fraction, run Simulate, export report copy.
Usage: python fea_run_mesh.py <fraction> <tag> [--report-only]
"""
import sys, time, os, glob, shutil, ctypes, win32gui, win32con
ctypes.windll.shcore.SetProcessDpiAwareness(2)
sys.path.insert(0, r"<WORKSPACE>\scripts\shaft_bearing")
import fea_ui as U
from pywinauto import keyboard
from PIL import ImageGrab

SIMDIR = r"<REPO_ROOT>\Simulation"
REPDIR = os.path.join(SIMDIR, "Reports")
os.makedirs(REPDIR, exist_ok=True)
frac = sys.argv[1] if len(sys.argv) > 1 else None
tag = sys.argv[2] if len(sys.argv) > 2 else "run"
minfrac = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else None
REPORT_ONLY = "--report-only" in sys.argv
NO_REPORT = "--no-report" in sys.argv

sys.path.insert(0, r"<WORKSPACE>")
from inventor_bridge import connect
from inv_helpers import cast

app = connect()
U.refresh_inv()


def close_msg():
    for hh, t, c, r in U.dialogs():
        if t in ('Stress Analysis Report', 'Report'):
            kids = U.children(hh)
            btns = [(cc, tt, rr) for h2, cc, tt, rr, ee in kids if cc == 'Button' and tt.replace('&', '').strip() in ('OK', 'Close', 'Yes')]
            if btns:
                try: win32gui.SetForegroundWindow(hh)
                except Exception: pass
                time.sleep(0.25)
                rr = btns[0][2]
                U.mouse_click((rr[0] + rr[2]) // 2, (rr[1] + rr[3]) // 2); time.sleep(0.6)


def set_mesh(fraction):
    U.focus_inv(); time.sleep(0.2)
    U.run_command(app, 'FeaMeshSettingCmd'); time.sleep(0.9)
    d = U.wait_dialog('Mesh Settings', 5.0)
    if not d:
        raise RuntimeError('Mesh Settings dialog not found')
    h = d[0]
    from pywinauto import Application
    a = Application(backend='uia').connect(handle=h); w = a.window(handle=h)
    edits = [c for c in w.descendants() if c.element_info.control_type == 'Edit']
    print('mesh edits:', [(c.element_info.rectangle, c.get_value()) for c in edits], flush=True)
    edits[0].set_edit_text(str(fraction)); time.sleep(0.5)
    print('avg element size now:', edits[0].get_value(), flush=True)
    if minfrac is not None:
        try: win32gui.SetForegroundWindow(h)
        except Exception: pass
        time.sleep(0.25)
        r1 = edits[1].element_info.rectangle
        U.mouse_click((r1.left + r1.right) // 2, (r1.top + r1.bottom) // 2); time.sleep(0.2)
        keyboard.send_keys('^a'); time.sleep(0.1)
        keyboard.send_keys(str(minfrac)); time.sleep(0.25)
        keyboard.send_keys('{TAB}'); time.sleep(0.3)
        print('min element size now:', edits[1].get_value(), flush=True)
    U.capture_window(h, os.path.join(U.PREVIEW_DIR, 'mesh_setting_%s.png' % tag))
    okbtn = [c for c in w.descendants() if c.element_info.control_type == 'Button' and c.window_text().strip() == 'OK']
    en = bool(okbtn and okbtn[0].is_enabled())
    print('OK enabled after edit:', en, flush=True)
    if en:
        rr = okbtn[0].element_info.rectangle
        try: win32gui.SetForegroundWindow(h)
        except Exception: pass
        time.sleep(0.25)
        U.mouse_click((rr.left + rr.right) // 2, (rr.top + rr.bottom) // 2); time.sleep(1.0)
    print('mesh dlg exists:', win32gui.IsWindow(h), flush=True)


def run_sim():
    U.focus_inv(); time.sleep(0.2)
    # make sure no leftover dialogs
    for hh, t, c, r in U.dialogs():
        if t == 'Simulate':
            U.click_button(hh, 'Cancel'); time.sleep(0.5)
    U.run_command(app, 'FeaSimulateCmd'); time.sleep(0.8)
    d = U.wait_dialog('Simulate', 5.0)
    if not d:
        print('Simulate dialog not found (maybe ran directly)', flush=True)
        time.sleep(8)
        return
    h = d[0]
    kids = U.children(h)
    run = [rr for hh, cc, tt, rr, ee in kids if cc == 'Button' and tt.strip() == 'Run']
    if not run:
        print('Run button not found', flush=True); return
    try: win32gui.SetForegroundWindow(h)
    except Exception: pass
    time.sleep(0.3)
    U.mouse_click((run[0][0] + run[0][2]) // 2, (run[0][1] + run[0][3]) // 2)
    print('Run clicked', flush=True)
    t0 = time.time()
    last = 0
    finished = False
    while time.time() - t0 < 300:
        time.sleep(1.5)
        dl = U.dialogs('Simulate')
        if dl:
            txt = ' | '.join(tt for cc, tt, e, rr in U.get_texts(dl[0][0]))
            if 'finished' in txt.lower():
                print('finished in %.1f s' % (time.time() - t0), flush=True)
                U.capture_window(dl[0][0], os.path.join(U.PREVIEW_DIR, 'sim_result_%s.png' % tag))
                # close it
                cbtn = [rr for hh, cc, tt, rr, ee in U.children(dl[0][0]) if cc == 'Button' and tt.strip() in ('Close', 'Cancel')]
                if cbtn:
                    try: win32gui.SetForegroundWindow(dl[0][0])
                    except Exception: pass
                    time.sleep(0.2)
                    U.mouse_click((cbtn[0][0] + cbtn[0][2]) // 2, (cbtn[0][1] + cbtn[0][3]) // 2); time.sleep(0.8)
                finished = True
                break
            elif time.time() - last > 10:
                last = time.time(); print('  progress:', txt[:120], flush=True)
        else:
            if time.time() - t0 > 3:
                print('dialog closed after %.1f s (assume success)' % (time.time() - t0), flush=True)
                finished = True
                break
    if not finished:
        print('WARN simulation did not report finished', flush=True)
    time.sleep(2.0)


def export_report():
    # update mtime baseline
    files = glob.glob(os.path.join(SIMDIR, '*.html'))
    base_file = files[0] if files else os.path.join(SIMDIR, 'SBA-002_Shaft_Study.ipt Stress Analysis Report 12_21_2026.html')
    old = os.path.getmtime(base_file) if os.path.exists(base_file) else 0
    U.focus_inv(); time.sleep(0.2)
    U.run_command(app, 'FeaGenerateReportCmd'); time.sleep(1.2)
    d = U.wait_dialog('Report', 5.0)
    if not d:
        print('Report dialog not found', flush=True); return
    h = d[0]
    ok = [rr for hh, cc, tt, rr, ee in U.children(h) if cc == 'Button' and tt.replace('&', '').strip() == 'OK']
    r = ok[0]
    try: win32gui.SetForegroundWindow(h)
    except Exception: pass
    time.sleep(0.3)
    U.mouse_click((r[0] + r[2]) // 2, (r[1] + r[3]) // 2); time.sleep(1.2)
    # overwrite prompt?
    p = U.wait_dialog('Stress Analysis', 3.0)
    if p:
        kids = U.children(p[0])
        yes = [rr for hh, cc, tt, rr, ee in kids if cc == 'Button' and 'Yes' in tt]
        if yes:
            try: win32gui.SetForegroundWindow(p[0])
            except Exception: pass
            time.sleep(0.2)
            U.mouse_click((yes[0][0] + yes[0][2]) // 2, (yes[0][1] + yes[0][3]) // 2)
            print('overwrite prompt -> Yes', flush=True)
    # wait for file update
    t0 = time.time(); updated = False
    while time.time() - t0 < 60:
        time.sleep(1.0)
        if os.path.exists(base_file) and os.path.getmtime(base_file) > old + 0.5:
            updated = True; break
    print('report updated:', updated, flush=True)
    close_msg(); time.sleep(0.5)
    for hh, t, c, r in U.dialogs():
        if t == 'Report':
            U.click_button(hh, 'Cancel'); time.sleep(0.3)
    if updated:
        dst = os.path.join(REPDIR, 'mesh_%s.html' % tag)
        shutil.copyfile(base_file, dst)
        print('saved report copy:', dst, os.path.getsize(dst), flush=True)


if frac and not REPORT_ONLY:
    set_mesh(frac)
    run_sim()
    # save the study document so FEA result files and log are written to the project folder
    try:
        doc = cast(app.ActiveDocument, 'PartDocument'); doc.Save(); print('study saved, dirty=', doc.Dirty, flush=True)
    except Exception as e:
        print('save warn', str(e)[:100], flush=True)
    if not NO_REPORT:
        export_report()
elif REPORT_ONLY:
    export_report()
print('DONE', tag, flush=True)
