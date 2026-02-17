"""
Script de diagnóstico para verificar por que pyautogui/simulação de teclado não funciona.
Grava todos os resultados em diagnostico.log
"""
import sys
import os
import traceback

log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagnostico.log")

def log(msg):
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(msg + "\n")
    print(msg)

log("=" * 60)
log("DIAGNÓSTICO DE SIMULAÇÃO DE TECLADO/MOUSE")
log("=" * 60)

# Teste 1: Importações
log("\n[TESTE 1] Verificando importações...")
try:
    import pyautogui
    log(f"  ✅ pyautogui v{pyautogui.__version__} importado")
    log(f"     FAILSAFE={pyautogui.FAILSAFE}")
    log(f"     PAUSE={pyautogui.PAUSE}")
except Exception as e:
    log(f"  ❌ pyautogui FALHOU: {e}")

try:
    import cv2
    log(f"  ✅ cv2 v{cv2.__version__} importado")
except Exception as e:
    log(f"  ❌ cv2 FALHOU: {e}")

try:
    from PIL import Image
    log(f"  ✅ Pillow importado")
except Exception as e:
    log(f"  ❌ Pillow FALHOU: {e}")

try:
    import ctypes
    log(f"  ✅ ctypes importado")
except Exception as e:
    log(f"  ❌ ctypes FALHOU: {e}")

# Teste 2: Verificar se pyautogui consegue ler posição do mouse
log("\n[TESTE 2] Lendo posição do mouse...")
try:
    pos = pyautogui.position()
    log(f"  ✅ Posição do mouse: {pos}")
except Exception as e:
    log(f"  ❌ FALHOU: {e}")
    traceback.print_exc()

# Teste 3: Verificar resolução da tela
log("\n[TESTE 3] Resolução da tela...")
try:
    size = pyautogui.size()
    log(f"  ✅ Resolução: {size}")
except Exception as e:
    log(f"  ❌ FALHOU: {e}")

# Teste 4: Verificar backend do pyautogui no Windows
log("\n[TESTE 4] Backend do pyautogui...")
try:
    import pyautogui._pyautogui_win as winmod
    log(f"  ✅ Backend Windows carregado: {winmod}")
except Exception as e:
    log(f"  ⚠ Não carregou backend Windows diretamente: {e}")

# Teste 5: Testar SendInput via ctypes diretamente
log("\n[TESTE 5] Testando ctypes SendInput (API Windows nativa)...")
try:
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    # Verificar se estamos rodando como admin
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        log(f"  Admin: {'SIM' if is_admin else 'NÃO'}")
    except:
        log(f"  Admin: Não foi possível verificar")

    # Estruturas para SendInput
    INPUT_KEYBOARD = 1
    KEYEVENTF_KEYUP = 0x0002
    
    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
        ]

    class INPUT(ctypes.Structure):
        class _INPUT(ctypes.Union):
            _fields_ = [("ki", KEYBDINPUT)]
        _fields_ = [
            ("type", wintypes.DWORD),
            ("_input", _INPUT)
        ]

    # Tentar enviar F7 (que não faz nada perigoso)
    VK_F7 = 0x76
    
    inp = INPUT()
    inp.type = INPUT_KEYBOARD
    inp._input.ki.wVk = VK_F7
    inp._input.ki.dwFlags = 0
    
    result = user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
    log(f"  SendInput key down retornou: {result} (1=sucesso, 0=falha)")
    
    if result == 0:
        err = kernel32.GetLastError()
        log(f"  ❌ Erro Windows: {err}")
        if err == 5:
            log(f"  ❌ ACESSO NEGADO - Precisa rodar como Administrador!")
    else:
        log(f"  ✅ SendInput funcionou!")
    
    # Key up
    inp2 = INPUT()
    inp2.type = INPUT_KEYBOARD
    inp2._input.ki.wVk = VK_F7
    inp2._input.ki.dwFlags = KEYEVENTF_KEYUP
    user32.SendInput(1, ctypes.byref(inp2), ctypes.sizeof(INPUT))
    
except Exception as e:
    log(f"  ❌ FALHOU: {e}")
    traceback.print_exc()

# Teste 6: Testar pyautogui.press diretamente
log("\n[TESTE 6] Testando pyautogui.press('f7')...")
try:
    pyautogui.FAILSAFE = False
    pyautogui.press('f7')
    log(f"  ✅ pyautogui.press('f7') executou sem exceção")
except Exception as e:
    log(f"  ❌ FALHOU: {e}")
    traceback.print_exc()

# Teste 7: Testar threading + pyautogui
log("\n[TESTE 7] Testando pyautogui.press em thread separada...")
import threading
result_thread = {"ok": False, "error": None}

def test_thread():
    try:
        pyautogui.press('f8')
        result_thread["ok"] = True
    except Exception as e:
        result_thread["error"] = str(e)

t = threading.Thread(target=test_thread)
t.start()
t.join(timeout=5)
if result_thread["ok"]:
    log(f"  ✅ pyautogui.press em thread funcionou")
else:
    log(f"  ❌ FALHOU na thread: {result_thread['error']}")

# Teste 8: Testar threading.Lock + pyautogui
log("\n[TESTE 8] Testando Lock + pyautogui.press em thread...")
import threading
lock = threading.Lock()
result_lock = {"ok": False, "error": None}

def test_lock_thread():
    try:
        with lock:
            pyautogui.press('f9')
        result_lock["ok"] = True
    except Exception as e:
        result_lock["error"] = str(e)

t2 = threading.Thread(target=test_lock_thread)
t2.start()
t2.join(timeout=5)
if result_lock["ok"]:
    log(f"  ✅ Lock + pyautogui.press em thread funcionou")
else:
    log(f"  ❌ FALHOU: {result_lock['error']}")

# Teste 9: Verificar se pyautogui usa o módulo correto internamente
log("\n[TESTE 9] Módulos internos do pyautogui...")
try:
    log(f"  platformModule: {pyautogui.platformModule}")
    log(f"  _pyautogui_win existe: {hasattr(pyautogui, '_pyautogui_win')}")
    
    # Verificar funções disponíveis
    for func_name in ['press', 'keyDown', 'keyUp', 'click', 'rightClick', 'moveTo']:
        log(f"  {func_name}: {hasattr(pyautogui, func_name)}")
except Exception as e:
    log(f"  ❌ FALHOU: {e}")

log("\n" + "=" * 60)
log("DIAGNÓSTICO COMPLETO. Verifique diagnostico.log")
log("=" * 60)
