"""Toggle Windows Energy Saver through the system's native interface."""

import ctypes
import time
import winreg

POWER_KEY = r"SYSTEM\CurrentControlSet\Control\Power"
STATE_NAME = 0x41C6013DA3BC3075
ON = 1
OFF = 2


def read_energy_state():
    """Read the system's Energy Saver state, rejecting unknown values."""
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, POWER_KEY) as key:
        value, value_type = winreg.QueryValueEx(key, "EnergySaverState")
    if value_type != winreg.REG_DWORD or value not in (ON, OFF):
        raise ValueError(f"Unrecognized Energy Saver state: {value!r}")
    return value


def publish_energy_state(state):
    """Request a state change using the undocumented Windows notification."""
    publish = ctypes.WinDLL("ntdll").RtlPublishWnfStateData
    publish.argtypes = [ctypes.c_uint64, ctypes.c_void_p, ctypes.c_void_p,
                        ctypes.c_uint32, ctypes.c_void_p]
    publish.restype = ctypes.c_long
    value = ctypes.c_uint32(state)
    status = publish(STATE_NAME, None, ctypes.byref(value), ctypes.sizeof(value), None)
    if status < 0:
        raise OSError(f"Windows rejected the request (NTSTATUS 0x{status & 0xffffffff:08X}).")


def run_energy_toggle():
    """Request the opposite state and confirm that Windows applied it."""
    try:
        target = OFF if read_energy_state() == ON else ON
        publish_energy_state(target)
        deadline = time.monotonic() + 3.0
        while True:
            if read_energy_state() == target:
                return True, ""
            if time.monotonic() >= deadline:
                return False, "Windows did not confirm the Energy Saver change."
            time.sleep(0.1)
    except (OSError, ValueError, AttributeError) as error:
        return False, f"Energy Saver could not be changed.\n\n{error}"
