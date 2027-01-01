"""Run the fixed headed Chromium benchmark on a private, non-interactive Windows desktop.

No window is shown on the user's desktop. Chromium still uses a real window and D3D11.
The desktop is never switched to or shared with other users. It closes with this run.
"""
import ctypes as c
import ctypes.wintypes as w
import os
import shutil
import subprocess
import sys
from pathlib import Path
from uuid import uuid4


class Startup(c.Structure):
    _fields_ = [('size',w.DWORD),('reserved',w.LPWSTR),('desktop',w.LPWSTR),('title',w.LPWSTR),
                ('position_size_count_flags',w.DWORD*8),('show',w.WORD),('extra',w.WORD),
                ('data',c.c_void_p),('stdin',w.HANDLE),('stdout',w.HANDLE),('stderr',w.HANDLE)]


class Process(c.Structure):
    _fields_ = [('process',w.HANDLE),('thread',w.HANDLE),('pid',w.DWORD),('tid',w.DWORD)]


def run():
    u = c.WinDLL('user32',use_last_error=True)
    k = c.WinDLL('kernel32',use_last_error=True)
    u.CreateDesktopW.restype = w.HANDLE
    u.CreateDesktopW.argtypes = [w.LPCWSTR,w.LPCWSTR,c.c_void_p,w.DWORD,w.DWORD,c.c_void_p]
    k.GetStdHandle.restype = w.HANDLE
    desk = 'WinterCafeBench'+uuid4().hex
    desktop = u.CreateDesktopW(desk,None,None,0,0x01ff,None)
    if not desktop:
        raise c.WinError(c.get_last_error())
    try:
        info = Startup()
        info.size = c.sizeof(info)
        info.desktop = desk
        info.position_size_count_flags[7] = 0x100  # STARTF_USESTDHANDLES
        info.stdin,info.stdout,info.stderr = [k.GetStdHandle(n) for n in (-10,-11,-12)]
        os.environ['CAFE_BENCH_DESKTOP'] = 'private'
        proc = Process()
        node = shutil.which('node.exe')
        script = Path(__file__).with_name('measure.mjs').resolve()
        cmd = c.create_unicode_buffer(subprocess.list2cmdline([node,str(script),*sys.argv[1:]]))
        if not k.CreateProcessW(node,cmd,None,None,True,0x08000000,None,None,c.byref(info),c.byref(proc)):
            raise c.WinError(c.get_last_error())
        k.CloseHandle(w.HANDLE(proc.thread))
        handle = w.HANDLE(proc.process)
        k.WaitForSingleObject(handle,0xffffffff)
        code = w.DWORD()
        k.GetExitCodeProcess(handle,c.byref(code))
        k.CloseHandle(handle)
        return code.value
    finally:
        u.CloseDesktop(w.HANDLE(desktop))


if __name__ == '__main__':
    if '--hidden' in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory(prefix='WinterCafe-3F-') as profile:
            os.environ['CAFE_TEMP_PROFILE'] = profile
            sys.exit(run())
    sys.exit(run())
