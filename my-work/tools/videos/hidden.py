"""Runs a bash command on a Windows desktop of its own, so game windows never cover the screen or take the focus.
Usage: python hidden.py "bash command"   (the output goes to the caller; ends with the command's exit code)"""
import ctypes as C, sys, msvcrt, os, shutil
from ctypes import wintypes as W
u=C.WinDLL('user32',use_last_error=True); k=C.WinDLL('kernel32',use_last_error=True)
class SI(C.Structure): _fields_=[('cb',W.DWORD),('r',W.LPWSTR),('desk',W.LPWSTR),('title',W.LPWSTR),*[(n,W.DWORD) for n in('x','y','xs','ys','xc','yc','fill','flags')],('show',W.WORD),('cb2',W.WORD),('r2',C.c_void_p),('i',W.HANDLE),('o',W.HANDLE),('e',W.HANDLE)]
class PI(C.Structure): _fields_=[('p',W.HANDLE),('t',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
u.CreateDesktopW.restype=W.HANDLE; u.CreateDesktopW.argtypes=[W.LPCWSTR,C.c_void_p,C.c_void_p,W.DWORD,W.DWORD,C.c_void_p]
d=u.CreateDesktopW('dbcfilm',None,None,0,0x1FF,None); assert d,C.get_last_error()
s=SI(); s.cb=C.sizeof(SI); s.desk='winsta0\\dbcfilm'; s.flags=0x100; h=[]
for f in(0,1,2): x=msvcrt.get_osfhandle(f); os.set_handle_inheritable(x,True); h.append(x)
s.i,s.o,s.e=h; p=PI(); bash=os.environ.get('BASH_EXE') or shutil.which('bash')
line=C.create_unicode_buffer('"%s" -c "%s"'%(bash,sys.argv[1].replace('"','\\"')))
k.CreateProcessW.argtypes=[W.LPCWSTR,W.LPWSTR,C.c_void_p,C.c_void_p,W.BOOL,W.DWORD,C.c_void_p,W.LPCWSTR,C.POINTER(SI),C.POINTER(PI)]
assert k.CreateProcessW(None,line,None,None,True,0,None,None,C.byref(s),C.byref(p)),C.get_last_error()
k.WaitForSingleObject.argtypes=[W.HANDLE,W.DWORD]; k.WaitForSingleObject(p.p,0xFFFFFFFF); r=W.DWORD(); k.GetExitCodeProcess.argtypes=[W.HANDLE,C.POINTER(W.DWORD)]; k.GetExitCodeProcess(p.p,C.byref(r)); sys.exit(r.value)
