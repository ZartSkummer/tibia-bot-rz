"""
Teste do SendInput nativo - verifica se teclado/mouse funciona.
Abre o Notepad, espera 3 segundos, digita "TESTE OK" e fecha.
"""
import time
import ctypes
from ctypes import wintypes, Structure, Union, POINTER, sizeof, byref, c_ulong, c_long
import subprocess

user32 = ctypes.windll.user32

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002

VK_MAP = {
    't': 0x54, 'e': 0x45, 's': 0x53, 'o': 0x4F, 'k': 0x4B,
    'space': 0x20, 'f7': 0x76,
}

class MOUSEINPUT(Structure):
    _fields_ = [("dx", c_long), ("dy", c_long), ("mouseData", ctypes.c_uint),
                ("dwFlags", ctypes.c_uint), ("time", ctypes.c_uint),
                ("dwExtraInfo", POINTER(c_ulong))]

class KEYBDINPUT(Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", POINTER(c_ulong))]

class HARDWAREINPUT(Structure):
    _fields_ = [("uMsg", wintypes.DWORD), ("wParamL", wintypes.WORD),
                ("wParamH", wintypes.WORD)]

class _INPUT_UNION(Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]

class INPUT(Structure):
    _fields_ = [("type", wintypes.DWORD), ("union", _INPUT_UNION)]

def press_key(vk):
    scan = user32.MapVirtualKeyW(vk, 0)
    down = INPUT()
    down.type = INPUT_KEYBOARD
    down.union.ki.wVk = vk
    down.union.ki.wScan = scan
    down.union.ki.dwFlags = 0
    down.union.ki.dwExtraInfo = None

    up = INPUT()
    up.type = INPUT_KEYBOARD
    up.union.ki.wVk = vk
    up.union.ki.wScan = scan
    up.union.ki.dwFlags = KEYEVENTF_KEYUP
    up.union.ki.dwExtraInfo = None

    arr = (INPUT * 2)(down, up)
    result = user32.SendInput(2, arr, sizeof(INPUT))
    return result

# Abrir Notepad
print("Abrindo Notepad...")
proc = subprocess.Popen(["notepad.exe"])
time.sleep(2)

# Digitar "TESTE OK"
print("Digitando 'TESTE OK'...")
for char in ['t', 'e', 's', 't', 'e', 'space', 'o', 'k']:
    vk = VK_MAP[char]
    result = press_key(vk)
    print(f"  '{char}' (VK=0x{vk:02X}) -> SendInput retornou {result}")
    time.sleep(0.1)

print("\nSe 'TESTE OK' apareceu no Notepad, o SendInput está funcionando!")
print("Pressione Enter para fechar o Notepad...")
input()
proc.terminate()
