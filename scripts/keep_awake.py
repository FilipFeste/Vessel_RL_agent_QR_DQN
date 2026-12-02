"""Run a command while preventing Windows from sleeping (only for the lifetime
of this process; no system settings are changed).

python scripts/keep_awake.py <command> [args...]
"""
import ctypes, subprocess, sys

ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
try:
    sys.exit(subprocess.call(sys.argv[1:]))
finally:
    ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
