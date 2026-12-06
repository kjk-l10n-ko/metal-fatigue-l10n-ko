#!/usr/bin/env python3
"""Run a 32-bit game under a 64-bit debugger and log first-chance exceptions.

Usage: python dbgrun.py <game_dir> <log_path>
Starts <game_dir>/MFatigue.exe with DEBUG_ONLY_THIS_PROCESS, cwd=game_dir.
Every debug event is appended to the log; exceptions include module+RVA,
WOW64 registers and stack words.  Exceptions are continued with
DBG_EXCEPTION_NOT_HANDLED so the game's own handling is unchanged.
"""
import ctypes as C
import os
import struct
import sys
import time

k32 = C.WinDLL("kernel32", use_last_error=True)

DWORD = C.c_uint32
WORD = C.c_uint16
BYTE = C.c_ubyte
PVOID = C.c_void_p
HANDLE = C.c_void_p

DEBUG_ONLY_THIS_PROCESS = 0x00000002
DBG_CONTINUE = 0x00010002
DBG_EXCEPTION_NOT_HANDLED = 0x80010001
INFINITE = 0xFFFFFFFF
CREATE_NEW_CONSOLE = 0x00000010


class STARTUPINFOW(C.Structure):
    _fields_ = [("cb", DWORD), ("lpReserved", C.c_wchar_p), ("lpDesktop", C.c_wchar_p),
                ("lpTitle", C.c_wchar_p), ("dwX", DWORD), ("dwY", DWORD), ("dwXSize", DWORD),
                ("dwYSize", DWORD), ("dwXCountChars", DWORD), ("dwYCountChars", DWORD),
                ("dwFillAttribute", DWORD), ("dwFlags", DWORD), ("wShowWindow", WORD),
                ("cbReserved2", WORD), ("lpReserved2", PVOID), ("hStdInput", HANDLE),
                ("hStdOutput", HANDLE), ("hStdError", HANDLE)]


class PROCESS_INFORMATION(C.Structure):
    _fields_ = [("hProcess", HANDLE), ("hThread", HANDLE), ("dwProcessId", DWORD),
                ("dwThreadId", DWORD)]


class EXCEPTION_RECORD(C.Structure):
    _fields_ = [("ExceptionCode", DWORD), ("ExceptionFlags", DWORD),
                ("ExceptionRecord", PVOID), ("ExceptionAddress", PVOID),
                ("NumberParameters", DWORD), ("ExceptionInformation", C.c_void_p * 15)]


class EXCEPTION_DEBUG_INFO(C.Structure):
    _fields_ = [("ExceptionRecord", EXCEPTION_RECORD), ("dwFirstChance", DWORD)]


class CREATE_THREAD_DEBUG_INFO(C.Structure):
    _fields_ = [("hThread", HANDLE), ("lpThreadLocalBase", PVOID), ("lpStartAddress", PVOID)]


class CREATE_PROCESS_DEBUG_INFO(C.Structure):
    _fields_ = [("hFile", HANDLE), ("hProcess", HANDLE), ("hThread", HANDLE),
                ("lpBaseOfImage", PVOID), ("dwDebugInfoFileOffset", DWORD),
                ("nDebugInfoSize", DWORD), ("lpThreadLocalBase", PVOID),
                ("lpStartAddress", PVOID), ("lpImageName", PVOID), ("fUnicode", WORD)]


class EXIT_THREAD_DEBUG_INFO(C.Structure):
    _fields_ = [("dwExitCode", DWORD)]


class EXIT_PROCESS_DEBUG_INFO(C.Structure):
    _fields_ = [("dwExitCode", DWORD)]


class LOAD_DLL_DEBUG_INFO(C.Structure):
    _fields_ = [("hFile", HANDLE), ("lpBaseOfDll", PVOID), ("dwDebugInfoFileOffset", DWORD),
                ("nDebugInfoSize", DWORD), ("lpImageName", PVOID), ("fUnicode", WORD)]


class UNLOAD_DLL_DEBUG_INFO(C.Structure):
    _fields_ = [("lpBaseOfDll", PVOID)]


class OUTPUT_DEBUG_STRING_INFO(C.Structure):
    _fields_ = [("lpDebugStringData", PVOID), ("fUnicode", WORD), ("nDebugStringLength", WORD)]


class DEBUG_EVENT_U(C.Union):
    _fields_ = [("Exception", EXCEPTION_DEBUG_INFO), ("CreateThread", CREATE_THREAD_DEBUG_INFO),
                ("CreateProcessInfo", CREATE_PROCESS_DEBUG_INFO), ("ExitThread", EXIT_THREAD_DEBUG_INFO),
                ("ExitProcess", EXIT_PROCESS_DEBUG_INFO), ("LoadDll", LOAD_DLL_DEBUG_INFO),
                ("UnloadDll", UNLOAD_DLL_DEBUG_INFO), ("DebugString", OUTPUT_DEBUG_STRING_INFO),
                ("RipInfo", C.c_byte * 160)]


class DEBUG_EVENT(C.Structure):
    _fields_ = [("dwDebugEventCode", DWORD), ("dwProcessId", DWORD), ("dwThreadId", DWORD),
                ("u", DEBUG_EVENT_U)]


class WOW64_CONTEXT(C.Structure):
    # Only the fields we read; layout matches the WOW64 i386 CONTEXT.
    _fields_ = [("ContextFlags", DWORD), ("Dr0", DWORD), ("Dr1", DWORD), ("Dr2", DWORD),
                ("Dr3", DWORD), ("Dr6", DWORD), ("Dr7", DWORD),
                ("FloatSave", C.c_byte * 112),
                ("SegGs", DWORD), ("SegFs", DWORD), ("SegEs", DWORD), ("SegDs", DWORD),
                ("Edi", DWORD), ("Esi", DWORD), ("Ebx", DWORD), ("Edx", DWORD), ("Ecx", DWORD),
                ("Eax", DWORD), ("Ebp", DWORD), ("Eip", DWORD), ("SegCs", DWORD),
                ("EFlags", DWORD), ("Esp", DWORD), ("SegSs", DWORD),
                ("ExtendedRegisters", C.c_byte * 512)]


k32.CreateProcessW.argtypes = [C.c_wchar_p, C.c_wchar_p, PVOID, PVOID, C.c_int, DWORD,
                               PVOID, C.c_wchar_p, C.POINTER(STARTUPINFOW),
                               C.POINTER(PROCESS_INFORMATION)]
k32.CreateProcessW.restype = C.c_int
k32.WaitForDebugEvent.argtypes = [C.POINTER(DEBUG_EVENT), DWORD]
k32.WaitForDebugEvent.restype = C.c_int
k32.ContinueDebugEvent.argtypes = [DWORD, DWORD, DWORD]
k32.OpenThread.argtypes = [DWORD, C.c_int, DWORD]
k32.OpenThread.restype = HANDLE
k32.Wow64GetThreadContext.argtypes = [HANDLE, C.POINTER(WOW64_CONTEXT)]
k32.Wow64GetThreadContext.restype = C.c_int
k32.ReadProcessMemory.argtypes = [HANDLE, PVOID, PVOID, C.c_size_t, C.POINTER(C.c_size_t)]
k32.ReadProcessMemory.restype = C.c_int
k32.GetFileSizeEx.argtypes = [HANDLE, C.POINTER(C.c_longlong)]
k32.GetFinalPathNameByHandleW.argtypes = [HANDLE, C.c_wchar_p, DWORD, DWORD]
k32.GetFinalPathNameByHandleW.restype = DWORD
k32.GetFileSizeEx.restype = C.c_int
k32.CloseHandle.argtypes = [HANDLE]

THREAD_GET_CONTEXT = 0x0008
THREAD_QUERY_INFORMATION = 0x0040

EXC_NAMES = {0xC0000005: "ACCESS_VIOLATION", 0xC0000409: "STACK_BUFFER_OVERRUN",
             0xC000001D: "ILLEGAL_INSTRUCTION", 0xC0000094: "INT_DIVIDE_BY_ZERO",
             0xC00000FD: "STACK_OVERFLOW", 0x80000003: "BREAKPOINT",
             0xC0000135: "DLL_NOT_FOUND", 0xC0000139: "ENTRYPOINT_NOT_FOUND"}


def _file_name(h):
    if not h:
        return "?"
    buf = C.create_unicode_buffer(1024)
    n = k32.GetFinalPathNameByHandleW(h, buf, 1024, 0)
    if not n:
        return "?"
    try:
        return os.path.basename(buf.value.replace("\\?\\", ""))
    except Exception:
        return buf.value


def main():
    game_dir = sys.argv[1]
    log_path = sys.argv[2]
    exe = os.path.join(game_dir, sys.argv[3]) if len(sys.argv) > 3 else os.path.join(game_dir, "MFatigue.exe")
    extra = sys.argv[4:]
    log = open(log_path, "w", encoding="utf-8", buffering=1)

    def w(msg):
        log.write(msg + "\n")

    modules = []  # (base, size, name)

    def mod_for(addr):
        for base, size, name in modules:
            if size and base <= addr < base + size:
                return name, addr - base
        return None, addr

    si = STARTUPINFOW()
    si.cb = C.sizeof(si)
    pi = PROCESS_INFORMATION()
    qextra = [('"%s"' % a) if (" " in a or "\t" in a) else a for a in extra]
    cmd = '"%s"' % exe + ((" " + " ".join(qextra)) if qextra else "")
    ok = k32.CreateProcessW(exe, cmd, None, None, 0, DEBUG_ONLY_THIS_PROCESS, None, game_dir,
                            C.byref(si), C.byref(pi))
    if not ok:
        w("CreateProcess failed err=%d" % C.get_last_error())
        return 2
    w("PID %d" % pi.dwProcessId)
    w("CMD %s" % cmd)
    hproc = pi.hProcess
    ev = DEBUG_EVENT()
    t0 = time.time()

    while True:
        if not k32.WaitForDebugEvent(C.byref(ev), INFINITE):
            w("WaitForDebugEvent failed %d" % C.get_last_error())
            break
        code = ev.dwDebugEventCode
        tid = ev.dwThreadId
        cont = DBG_CONTINUE
        if code == 1:  # EXCEPTION
            er = ev.u.Exception.ExceptionRecord
            addr = er.ExceptionAddress
            name, rva = mod_for(addr)
            first = ev.u.Exception.dwFirstChance
            ename = EXC_NAMES.get(er.ExceptionCode, "")
            w("[%.2f] EXCEPTION %s (%08X) addr=%08X %s+%X first=%d tid=%d" %
              (time.time() - t0, ename, er.ExceptionCode, addr, name or "?", rva, first, tid))
            if er.NumberParameters:
                vals = []
                for i in range(min(er.NumberParameters, 15)):
                    v = er.ExceptionInformation[i]
                    vals.append("%08X" % ((v or 0) & 0xFFFFFFFF))
                w("  params: " + " ".join(vals))
            th = k32.OpenThread(THREAD_GET_CONTEXT | THREAD_QUERY_INFORMATION, 0, tid)
            if th:
                ctx = WOW64_CONTEXT()
                ctx.ContextFlags = 0x10007
                if k32.Wow64GetThreadContext(th, C.byref(ctx)):
                    w("  eip=%08X esp=%08X ebp=%08X eax=%08X ebx=%08X ecx=%08X edx=%08X esi=%08X edi=%08X" %
                      (ctx.Eip, ctx.Esp, ctx.Ebp, ctx.Eax, ctx.Ebx, ctx.Ecx, ctx.Edx, ctx.Esi, ctx.Edi))
                    buf = (C.c_ubyte * 40)()
                    got = C.c_size_t(0)
                    if k32.ReadProcessMemory(hproc, PVOID(ctx.Esp), buf, 40, C.byref(got)):
                        words = struct.unpack("<10I", bytes(buf[:got.value]))
                        w("  stack: " + " ".join("%08X" % x for x in words))
                k32.CloseHandle(th)
            cont = DBG_CONTINUE if er.ExceptionCode == 0x80000003 else DBG_EXCEPTION_NOT_HANDLED
        elif code == 3:  # CREATE_PROCESS
            info = ev.u.CreateProcessInfo
            base = info.lpBaseOfImage
            size = C.c_longlong(0)
            if info.hFile:
                k32.GetFileSizeEx(info.hFile, C.byref(size))
            modules.append((base, size.value, _file_name(info.hFile) or "main.exe"))
            w("[%.2f] CREATE_PROCESS base=%08X size=%X" % (time.time() - t0, base, size.value))
        elif code == 6:  # LOAD_DLL
            info = ev.u.LoadDll
            base = info.lpBaseOfDll
            size = C.c_longlong(0)
            if info.hFile:
                k32.GetFileSizeEx(info.hFile, C.byref(size))
            name = _file_name(info.hFile) or ("dll@%08X" % base)
            modules.append((base, size.value, name))
            w("[%.2f] LOAD_DLL base=%08X size=%X" % (time.time() - t0, base, size.value))
        elif code == 8:  # OUTPUT_DEBUG_STRING
            info = ev.u.DebugString
            n = info.nDebugStringLength
            buf = (C.c_ubyte * max(n, 1))()
            got = C.c_size_t(0)
            if k32.ReadProcessMemory(hproc, info.lpDebugStringData, buf, n, C.byref(got)):
                raw = bytes(buf[:got.value])
                try:
                    s = raw.decode("utf-16-le" if info.fUnicode else "latin-1", "replace")
                except Exception:
                    s = repr(raw)
                if s.strip():
                    w("[%.2f] DBG %s" % (time.time() - t0, s.rstrip("\0\r\n")))
        elif code == 5:  # EXIT_PROCESS
            w("[%.2f] EXIT_PROCESS code=%08X" % (time.time() - t0,
                                               ev.u.ExitProcess.dwExitCode & 0xFFFFFFFF))
            k32.ContinueDebugEvent(ev.dwProcessId, tid, cont)
            break
        elif code == 2:  # CREATE_THREAD
            pass
        elif code == 4:  # EXIT_THREAD
            pass
        k32.ContinueDebugEvent(ev.dwProcessId, tid, cont)

    log.write("DONE\n")
    log.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
