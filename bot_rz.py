"""
Bot RZ - Ferramenta de Automação para Windows
Utiliza ctypes SendInput nativo para simulação confiável de teclado/mouse.
"""

import sys
import os
import threading
import time
import random
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import numpy as np
import ctypes
from ctypes import wintypes, Structure, Union, POINTER, sizeof, byref, c_ulong, c_long

# ═══════════════════════════════════════════════════════════════════════════════
# MÓDULO DE INPUT NATIVO WINDOWS (SendInput via ctypes)
# ═══════════════════════════════════════════════════════════════════════════════

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# Constantes
INPUT_MOUSE = 0
INPUT_KEYBOARD = 1
KEYEVENTF_SCANCODE = 0x0008
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_ABSOLUTE = 0x8000

# Mapeamento de teclas para Virtual Key Codes
VK_MAP = {
    'f1': 0x70, 'f2': 0x71, 'f3': 0x72, 'f4': 0x73,
    'f5': 0x74, 'f6': 0x75, 'f7': 0x76, 'f8': 0x77,
    'f9': 0x78, 'f10': 0x79, 'f11': 0x7A, 'f12': 0x7B,
    '0': 0x30, '1': 0x31, '2': 0x32, '3': 0x33, '4': 0x34,
    '5': 0x35, '6': 0x36, '7': 0x37, '8': 0x38, '9': 0x39,
    'a': 0x41, 'b': 0x42, 'c': 0x43, 'd': 0x44, 'e': 0x45,
    'f': 0x46, 'g': 0x47, 'h': 0x48, 'i': 0x49, 'j': 0x4A,
    'k': 0x4B, 'l': 0x4C, 'm': 0x4D, 'n': 0x4E, 'o': 0x4F,
    'p': 0x50, 'q': 0x51, 'r': 0x52, 's': 0x53, 't': 0x54,
    'u': 0x55, 'v': 0x56, 'w': 0x57, 'x': 0x58, 'y': 0x59,
    'z': 0x5A,
    'space': 0x20, 'enter': 0x0D, 'tab': 0x09, 'escape': 0x1B,
    'ctrl': 0xA2, 'lctrl': 0xA2, 'rctrl': 0xA3,
    'shift': 0xA0, 'alt': 0xA4,
    'up': 0x26, 'down': 0x28, 'left': 0x25, 'right': 0x27,
}


class MOUSEINPUT(Structure):
    _fields_ = [
        ("dx", c_long),
        ("dy", c_long),
        ("mouseData", ctypes.c_uint),
        ("dwFlags", ctypes.c_uint),
        ("time", ctypes.c_uint),
        ("dwExtraInfo", POINTER(c_ulong))
    ]


class KEYBDINPUT(Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", POINTER(c_ulong))
    ]


class HARDWAREINPUT(Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD)
    ]


class _INPUT_UNION(Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT)
    ]


class INPUT(Structure):
    _fields_ = [
        ("type", wintypes.DWORD),
        ("union", _INPUT_UNION)
    ]


def _send_input(*inputs):
    """Envia um array de INPUT structs via SendInput."""
    n = len(inputs)
    arr = (INPUT * n)(*inputs)
    result = user32.SendInput(n, arr, sizeof(INPUT))
    return result


def press_key(vk_code):
    """Pressiona e solta uma tecla usando SendInput nativo."""
    scan = user32.MapVirtualKeyW(vk_code, 0)

    # Key down
    inp_down = INPUT()
    inp_down.type = INPUT_KEYBOARD
    inp_down.union.ki.wVk = vk_code
    inp_down.union.ki.wScan = scan
    inp_down.union.ki.dwFlags = 0
    inp_down.union.ki.time = 0
    inp_down.union.ki.dwExtraInfo = None

    # Key up
    inp_up = INPUT()
    inp_up.type = INPUT_KEYBOARD
    inp_up.union.ki.wVk = vk_code
    inp_up.union.ki.wScan = scan
    inp_up.union.ki.dwFlags = KEYEVENTF_KEYUP
    inp_up.union.ki.time = 0
    inp_up.union.ki.dwExtraInfo = None

    _send_input(inp_down, inp_up)


def key_down(vk_code):
    """Segura uma tecla."""
    scan = user32.MapVirtualKeyW(vk_code, 0)
    inp = INPUT()
    inp.type = INPUT_KEYBOARD
    inp.union.ki.wVk = vk_code
    inp.union.ki.wScan = scan
    inp.union.ki.dwFlags = 0
    inp.union.ki.time = 0
    inp.union.ki.dwExtraInfo = None
    _send_input(inp)


def key_up(vk_code):
    """Solta uma tecla."""
    scan = user32.MapVirtualKeyW(vk_code, 0)
    inp = INPUT()
    inp.type = INPUT_KEYBOARD
    inp.union.ki.wVk = vk_code
    inp.union.ki.wScan = scan
    inp.union.ki.dwFlags = KEYEVENTF_KEYUP
    inp.union.ki.time = 0
    inp.union.ki.dwExtraInfo = None
    _send_input(inp)


def mouse_click_left(x, y):
    """Move o mouse e clica com botão esquerdo."""
    _move_mouse(x, y)
    time.sleep(0.05)
    inp_down = INPUT()
    inp_down.type = INPUT_MOUSE
    inp_down.union.mi.dwFlags = MOUSEEVENTF_LEFTDOWN

    inp_up = INPUT()
    inp_up.type = INPUT_MOUSE
    inp_up.union.mi.dwFlags = MOUSEEVENTF_LEFTUP

    _send_input(inp_down, inp_up)


def mouse_click_right(x=None, y=None):
    """Clica com botão direito. Se x,y fornecidos, move primeiro."""
    if x is not None and y is not None:
        _move_mouse(x, y)
        time.sleep(0.05)

    inp_down = INPUT()
    inp_down.type = INPUT_MOUSE
    inp_down.union.mi.dwFlags = MOUSEEVENTF_RIGHTDOWN

    inp_up = INPUT()
    inp_up.type = INPUT_MOUSE
    inp_up.union.mi.dwFlags = MOUSEEVENTF_RIGHTUP

    _send_input(inp_down, inp_up)


def _move_mouse(x, y):
    """Move o mouse para coordenadas absolutas da tela."""
    screen_w = user32.GetSystemMetrics(0)
    screen_h = user32.GetSystemMetrics(1)
    abs_x = int(x * 65536 / screen_w)
    abs_y = int(y * 65536 / screen_h)

    inp = INPUT()
    inp.type = INPUT_MOUSE
    inp.union.mi.dx = abs_x
    inp.union.mi.dy = abs_y
    inp.union.mi.dwFlags = MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE
    _send_input(inp)


def get_cursor_pos():
    """Retorna posição atual do cursor."""
    pt = wintypes.POINT()
    user32.GetCursorPos(byref(pt))
    return pt.x, pt.y


def take_screenshot():
    """Captura screenshot da tela usando Win32 API."""
    import mss
    with mss.mss() as sct:
        monitor = sct.monitors[0]  # tela inteira
        img = sct.grab(monitor)
        return np.array(img)[:, :, :3]  # Remove alpha, retorna BGR


# ═══════════════════════════════════════════════════════════════════════════════
# LOG PARA DEBUG
# ═══════════════════════════════════════════════════════════════════════════════

LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0] if not getattr(sys, '_MEIPASS', None) else os.path.dirname(sys.executable))), "bot_rz.log")

def write_log(msg):
    """Grava log em arquivo para debug."""
    try:
        ts = time.strftime("%H:%M:%S")
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {msg}\n")
    except:
        pass


# ═══════════════════════════════════════════════════════════════════════════════
# LOCK GLOBAL DE AÇÕES
# ═══════════════════════════════════════════════════════════════════════════════

action_lock = threading.Lock()


# ═══════════════════════════════════════════════════════════════════════════════
# THREAD: HOTKEY PRESSER
# ═══════════════════════════════════════════════════════════════════════════════

class HotkeyThread(threading.Thread):
    """Pressiona uma tecla configurada em intervalos aleatórios (base + até 20% extra)."""

    def __init__(self, key_name, interval_sec, on_status=None):
        super().__init__(daemon=True)
        self.key_name = key_name.lower()
        self.vk_code = VK_MAP.get(self.key_name, 0)
        self.interval = interval_sec
        self.on_status = on_status
        self._stop_event = threading.Event()

    def run(self):
        write_log(f"HotkeyThread iniciada: key={self.key_name} vk=0x{self.vk_code:02X} interval={self.interval}s")
        while not self._stop_event.is_set():
            extra = self.interval * 0.2
            wait = self.interval + random.uniform(0, extra)
            # Espera em chunks pequenos para parar rapidamente
            end_time = time.time() + wait
            while time.time() < end_time and not self._stop_event.is_set():
                time.sleep(0.1)
            if self._stop_event.is_set():
                break
            with action_lock:
                try:
                    press_key(self.vk_code)
                    msg = f"Pressionou {self.key_name.upper()}"
                    write_log(msg)
                    if self.on_status:
                        self.on_status(msg)
                except Exception as e:
                    msg = f"Erro: {e}"
                    write_log(f"HotkeyThread erro: {e}")
                    if self.on_status:
                        self.on_status(msg)
            time.sleep(1.0)
        write_log(f"HotkeyThread parada: key={self.key_name}")

    def stop(self):
        self._stop_event.set()


# ═══════════════════════════════════════════════════════════════════════════════
# THREAD: RIGHT CLICK
# ═══════════════════════════════════════════════════════════════════════════════

class RightClickThread(threading.Thread):
    """Clica com botão direito na posição atual do mouse em intervalos aleatórios."""

    def __init__(self, interval_sec, on_status=None):
        super().__init__(daemon=True)
        self.interval = interval_sec
        self.on_status = on_status
        self._stop_event = threading.Event()

    def run(self):
        write_log(f"RightClickThread iniciada: interval={self.interval}s")
        while not self._stop_event.is_set():
            extra = self.interval * 0.2
            wait = self.interval + random.uniform(0, extra)
            end_time = time.time() + wait
            while time.time() < end_time and not self._stop_event.is_set():
                time.sleep(0.1)
            if self._stop_event.is_set():
                break
            with action_lock:
                try:
                    mouse_click_right()
                    x, y = get_cursor_pos()
                    msg = f"Clique direito em ({x},{y})"
                    write_log(msg)
                    if self.on_status:
                        self.on_status(msg)
                except Exception as e:
                    msg = f"Erro: {e}"
                    write_log(f"RightClickThread erro: {e}")
                    if self.on_status:
                        self.on_status(msg)
            time.sleep(1.0)
        write_log("RightClickThread parada")

    def stop(self):
        self._stop_event.set()


# ═══════════════════════════════════════════════════════════════════════════════
# THREAD: ANTI-IDLE
# ═══════════════════════════════════════════════════════════════════════════════

class AntiIdleThread(threading.Thread):
    """A cada 10-13 min (random), segura Ctrl e pressiona setas."""

    def __init__(self, on_status=None):
        super().__init__(daemon=True)
        self.on_status = on_status
        self._stop_event = threading.Event()

    def run(self):
        write_log("AntiIdleThread iniciada")
        while not self._stop_event.is_set():
            wait = random.uniform(600, 780)  # 10 a 13 minutos
            write_log(f"AntiIdle: próxima execução em {wait:.0f}s")
            end_time = time.time() + wait
            while time.time() < end_time and not self._stop_event.is_set():
                time.sleep(0.5)
            if self._stop_event.is_set():
                break
            with action_lock:
                try:
                    key_down(VK_MAP['ctrl'])
                    time.sleep(0.1)
                    for arrow in ['up', 'right', 'down', 'left']:
                        press_key(VK_MAP[arrow])
                        time.sleep(random.uniform(0.08, 0.2))
                    key_up(VK_MAP['ctrl'])
                    msg = "Anti-idle executado (Ctrl+Setas)"
                    write_log(msg)
                    if self.on_status:
                        self.on_status(msg)
                except Exception as e:
                    # Garantir que Ctrl seja solto mesmo em caso de erro
                    try:
                        key_up(VK_MAP['ctrl'])
                    except:
                        pass
                    msg = f"Erro: {e}"
                    write_log(f"AntiIdle erro: {e}")
                    if self.on_status:
                        self.on_status(msg)
            time.sleep(1.0)
        write_log("AntiIdleThread parada")

    def stop(self):
        self._stop_event.set()


# ═══════════════════════════════════════════════════════════════════════════════
# FUNÇÕES DE DETECÇÃO DE IMAGEM
# ═══════════════════════════════════════════════════════════════════════════════

def find_image_on_screen(image_path, screen_bgr, confidence=0.6):
    """
    Encontra imagem na tela usando template matching em grayscale.
    Ignora cor e brilho. Multi-escala para robustez.
    """
    img = cv2.imread(image_path)
    if img is None:
        write_log(f"Erro: não conseguiu ler imagem '{image_path}'")
        return []

    gray_screen = cv2.cvtColor(screen_bgr, cv2.COLOR_BGR2GRAY)
    gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    best_locations = []
    for scale in [1.0, 0.95, 1.05, 0.9, 1.1]:
        h, w = gray_img.shape
        new_w = int(w * scale)
        new_h = int(h * scale)
        if new_w < 5 or new_h < 5:
            continue
        scaled = cv2.resize(gray_img, (new_w, new_h))
        if scaled.shape[0] > gray_screen.shape[0] or scaled.shape[1] > gray_screen.shape[1]:
            continue
        result = cv2.matchTemplate(gray_screen, scaled, cv2.TM_CCOEFF_NORMED)
        locations = np.where(result >= confidence)
        for pt in zip(*locations[::-1]):
            best_locations.append((pt[0], pt[1], new_w, new_h))

    return best_locations


def capture_screen_cv2():
    """Captura a tela inteira e retorna como BGR numpy array."""
    try:
        return take_screenshot()
    except Exception:
        # Fallback: usar PIL
        from PIL import ImageGrab
        screen = ImageGrab.grab()
        screen_np = np.array(screen)
        return cv2.cvtColor(screen_np, cv2.COLOR_RGB2BGR)


# ═══════════════════════════════════════════════════════════════════════════════
# THREAD: PESCA
# ═══════════════════════════════════════════════════════════════════════════════

class FishingThread(threading.Thread):
    """Detecta vara de pescar e água na tela e automatiza a pesca."""

    def __init__(self, rod_image_path, water_image_path, confidence=0.6, on_status=None):
        super().__init__(daemon=True)
        self.rod_image_path = rod_image_path
        self.water_image_path = water_image_path
        self.confidence = confidence
        self.on_status = on_status
        self._stop_event = threading.Event()

    def run(self):
        write_log(f"FishingThread iniciada: rod={self.rod_image_path} water={self.water_image_path}")
        while not self._stop_event.is_set():
            with action_lock:
                try:
                    screen_bgr = capture_screen_cv2()

                    # Encontra vara de pescar
                    rod_positions = find_image_on_screen(
                        self.rod_image_path, screen_bgr, self.confidence)

                    if rod_positions:
                        rx, ry, rw, rh = rod_positions[0]
                        cx = rx + rw // 2
                        cy = ry + rh // 2
                        mouse_click_right(cx, cy)
                        msg = f"Vara clicada em ({cx},{cy})"
                        write_log(msg)
                        if self.on_status:
                            self.on_status(msg)
                        time.sleep(0.5)

                        # Re-captura após clicar na vara
                        screen_bgr = capture_screen_cv2()

                    # Encontra água
                    water_positions = find_image_on_screen(
                        self.water_image_path, screen_bgr, self.confidence)

                    if water_positions:
                        wp = random.choice(water_positions)
                        wx, wy, ww, wh = wp
                        tx = wx + ww // 2
                        ty = wy + wh // 2
                        mouse_click_left(tx, ty)
                        msg = f"Água clicada em ({tx},{ty})"
                        write_log(msg)
                        if self.on_status:
                            self.on_status(msg)
                    elif not rod_positions:
                        if self.on_status:
                            self.on_status("Procurando vara/água...")
                except Exception as e:
                    msg = f"Erro: {e}"
                    write_log(f"FishingThread erro: {e}")
                    if self.on_status:
                        self.on_status(msg)
            # Espera antes do próximo ciclo
            time.sleep(1.0)
            sleep_time = random.uniform(1.0, 2.5)
            end_time = time.time() + sleep_time
            while time.time() < end_time and not self._stop_event.is_set():
                time.sleep(0.1)
        write_log("FishingThread parada")

    def stop(self):
        self._stop_event.set()


# ═══════════════════════════════════════════════════════════════════════════════
# THREAD: MONSTER TARGETING
# ═══════════════════════════════════════════════════════════════════════════════

class MonsterTargetThread(threading.Thread):
    """Detecta imagem do nome do monstro na tela e clica no centro."""

    def __init__(self, monster_image_path, confidence=0.6, on_status=None):
        super().__init__(daemon=True)
        self.monster_image_path = monster_image_path
        self.confidence = confidence
        self.on_status = on_status
        self._stop_event = threading.Event()

    def run(self):
        write_log(f"MonsterTargetThread iniciada: img={self.monster_image_path}")
        while not self._stop_event.is_set():
            with action_lock:
                try:
                    screen_bgr = capture_screen_cv2()
                    positions = find_image_on_screen(
                        self.monster_image_path, screen_bgr, self.confidence)

                    if positions:
                        mx, my, mw, mh = positions[0]
                        cx = mx + mw // 2
                        cy = my + mh // 2
                        mouse_click_left(cx, cy)
                        msg = f"Monstro clicado em ({cx},{cy})"
                        write_log(msg)
                        if self.on_status:
                            self.on_status(msg)
                    else:
                        if self.on_status:
                            self.on_status("Procurando monstro...")
                except Exception as e:
                    msg = f"Erro: {e}"
                    write_log(f"MonsterTargetThread erro: {e}")
                    if self.on_status:
                        self.on_status(msg)
            time.sleep(1.0)
            sleep_time = random.uniform(0.5, 1.5)
            end_time = time.time() + sleep_time
            while time.time() < end_time and not self._stop_event.is_set():
                time.sleep(0.1)
        write_log("MonsterTargetThread parada")

    def stop(self):
        self._stop_event.set()


# ═══════════════════════════════════════════════════════════════════════════════
# APLICAÇÃO GUI
# ═══════════════════════════════════════════════════════════════════════════════

class BotApp:
    AVAILABLE_KEYS = [
        'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12',
        '1', '2', '3', '4', '5', '6', '7', '8', '9', '0',
        'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm',
        'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z',
        'space', 'enter', 'tab', 'escape',
    ]

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Bot RZ")
        self.root.geometry("520x620")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        # DPI awareness para renderização nítida
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

        # Configuração de estilos
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._configure_styles()

        # Referências das threads
        self.hotkey_threads = [None] * 5
        self.hotkey_active = [False] * 5
        self.right_click_thread = None
        self.right_click_active = False
        self.anti_idle_thread = None
        self.anti_idle_active = False
        self.fishing_thread = None
        self.fishing_active = False
        self.monster_thread = None
        self.monster_active = False

        # Caminhos de imagens
        self.rod_image_path = tk.StringVar(value="")
        self.water_image_path = tk.StringVar(value="")
        self.monster_image_path = tk.StringVar(value="")

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        write_log("Bot RZ iniciado")

    def _configure_styles(self):
        bg = "#1e1e2e"
        fg = "#cdd6f4"
        accent = "#89b4fa"
        surface = "#313244"
        green = "#a6e3a1"
        red = "#f38ba8"

        self.style.configure("TNotebook", background=bg, borderwidth=0)
        self.style.configure("TNotebook.Tab", background=surface, foreground=fg,
                             padding=[12, 6], font=("Segoe UI", 10, "bold"))
        self.style.map("TNotebook.Tab",
                       background=[("selected", accent)],
                       foreground=[("selected", "#1e1e2e")])
        self.style.configure("TFrame", background=bg)
        self.style.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 9))
        self.style.configure("TLabelframe", background=bg, foreground=accent,
                             font=("Segoe UI", 10, "bold"))
        self.style.configure("TLabelframe.Label", background=bg, foreground=accent)
        self.style.configure("TEntry", fieldbackground=surface, foreground=fg,
                             insertcolor=fg, font=("Segoe UI", 9))
        self.style.configure("TCombobox", fieldbackground=surface, foreground=fg,
                             font=("Segoe UI", 9))
        self.style.configure("TButton", background=surface, foreground=fg,
                             font=("Segoe UI", 9, "bold"), padding=[8, 4])
        self.style.map("TButton",
                       background=[("active", accent)],
                       foreground=[("active", "#1e1e2e")])
        self.style.configure("Green.TButton", background=green, foreground="#1e1e2e")
        self.style.map("Green.TButton", background=[("active", "#74c790")])
        self.style.configure("Red.TButton", background=red, foreground="#1e1e2e")
        self.style.map("Red.TButton", background=[("active", "#e06080")])
        self.style.configure("Status.TLabel", background=surface, foreground="#a6adc8",
                             font=("Consolas", 8), padding=[4, 2])

    def _build_ui(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=6, pady=6)

        # Aba 1: Hotkeys
        tab_hotkeys = ttk.Frame(notebook)
        notebook.add(tab_hotkeys, text="⌨ Hotkeys")
        self._build_hotkey_tab(tab_hotkeys)

        # Aba 2: Clique Direito
        tab_rclick = ttk.Frame(notebook)
        notebook.add(tab_rclick, text="🖱 Clique Direito")
        self._build_right_click_tab(tab_rclick)

        # Aba 3: Anti-Idle
        tab_idle = ttk.Frame(notebook)
        notebook.add(tab_idle, text="🛡 Anti-Idle")
        self._build_anti_idle_tab(tab_idle)

        # Aba 4: Pesca
        tab_fish = ttk.Frame(notebook)
        notebook.add(tab_fish, text="🎣 Pesca")
        self._build_fishing_tab(tab_fish)

        # Aba 5: Monstro
        tab_monster = ttk.Frame(notebook)
        notebook.add(tab_monster, text="⚔ Monstro")
        self._build_monster_tab(tab_monster)

        # Aba 6: Tutorial
        tab_tutorial = ttk.Frame(notebook)
        notebook.add(tab_tutorial, text="📖 Tutorial")
        self._build_tutorial_tab(tab_tutorial)

        # Barra de status
        self.status_var = tk.StringVar(value="Pronto")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, style="Status.TLabel",
                               anchor='w')
        status_bar.pack(fill='x', padx=6, pady=(0, 6))

    # ── Aba Hotkeys ───────────────────────────────────────────────────────────
    def _build_hotkey_tab(self, parent):
        self.hotkey_vars = []
        self.hotkey_interval_vars = []
        self.hotkey_buttons = []
        self.hotkey_status_labels = []

        info = ttk.Label(parent, text="Configure até 5 teclas. Cada uma roda independente.\n"
                                      "Intervalo = segundos base. Real: base até base+20%.",
                         wraplength=480, justify='left')
        info.pack(padx=10, pady=(10, 5), anchor='w')

        for i in range(5):
            frame = ttk.LabelFrame(parent, text=f"  Slot {i + 1}  ")
            frame.pack(fill='x', padx=10, pady=3)

            inner = ttk.Frame(frame)
            inner.pack(fill='x', padx=8, pady=4)

            ttk.Label(inner, text="Tecla:").pack(side='left')
            key_var = tk.StringVar(value='f1')
            combo = ttk.Combobox(inner, textvariable=key_var, values=self.AVAILABLE_KEYS,
                                 width=6, state='readonly')
            combo.pack(side='left', padx=(2, 10))
            self.hotkey_vars.append(key_var)

            ttk.Label(inner, text="Intervalo (s):").pack(side='left')
            interval_var = tk.StringVar(value='20')
            entry = ttk.Entry(inner, textvariable=interval_var, width=6)
            entry.pack(side='left', padx=(2, 10))
            self.hotkey_interval_vars.append(interval_var)

            btn = ttk.Button(inner, text="▶ Iniciar", style="Green.TButton",
                             command=lambda idx=i: self._toggle_hotkey(idx))
            btn.pack(side='left', padx=(5, 5))
            self.hotkey_buttons.append(btn)

            status_lbl = ttk.Label(inner, text="OFF", foreground="#f38ba8",
                                   font=("Consolas", 8))
            status_lbl.pack(side='left', padx=5)
            self.hotkey_status_labels.append(status_lbl)

    def _toggle_hotkey(self, idx):
        if self.hotkey_active[idx]:
            if self.hotkey_threads[idx]:
                self.hotkey_threads[idx].stop()
                self.hotkey_threads[idx] = None
            self.hotkey_active[idx] = False
            self.hotkey_buttons[idx].configure(text="▶ Iniciar", style="Green.TButton")
            self.hotkey_status_labels[idx].configure(text="OFF", foreground="#f38ba8")
            write_log(f"Hotkey slot {idx + 1} parado")
        else:
            try:
                interval = float(self.hotkey_interval_vars[idx].get())
                if interval <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Inválido", "Digite um número positivo para o intervalo.")
                return
            key = self.hotkey_vars[idx].get()
            if key not in VK_MAP:
                messagebox.showwarning("Inválido", f"Tecla '{key}' não suportada.")
                return
            self.hotkey_active[idx] = True
            self.hotkey_buttons[idx].configure(text="■ Parar", style="Red.TButton")
            self.hotkey_status_labels[idx].configure(text="ON", foreground="#a6e3a1")

            def on_status(msg, i=idx):
                self._set_status(f"[Hotkey {i + 1}] {msg}")

            t = HotkeyThread(key, interval, on_status=on_status)
            self.hotkey_threads[idx] = t
            t.start()
            write_log(f"Hotkey slot {idx + 1} iniciado: key={key} interval={interval}s")

    # ── Aba Clique Direito ────────────────────────────────────────────────────
    def _build_right_click_tab(self, parent):
        info = ttk.Label(parent, text="Clica com o botão direito na posição atual do mouse.\n"
                                      "Intervalo = segundos base. Real: base até base+20%.",
                         wraplength=480, justify='left')
        info.pack(padx=10, pady=(15, 10), anchor='w')

        frame = ttk.LabelFrame(parent, text="  Clique Direito  ")
        frame.pack(fill='x', padx=10, pady=5)
        inner = ttk.Frame(frame)
        inner.pack(fill='x', padx=8, pady=8)

        ttk.Label(inner, text="Intervalo (s):").pack(side='left')
        self.rclick_interval_var = tk.StringVar(value='5')
        ttk.Entry(inner, textvariable=self.rclick_interval_var, width=8).pack(side='left', padx=(2, 15))

        self.rclick_btn = ttk.Button(inner, text="▶ Iniciar", style="Green.TButton",
                                     command=self._toggle_right_click)
        self.rclick_btn.pack(side='left', padx=5)
        self.rclick_status = ttk.Label(inner, text="OFF", foreground="#f38ba8",
                                       font=("Consolas", 9))
        self.rclick_status.pack(side='left', padx=10)

    def _toggle_right_click(self):
        if self.right_click_active:
            if self.right_click_thread:
                self.right_click_thread.stop()
                self.right_click_thread = None
            self.right_click_active = False
            self.rclick_btn.configure(text="▶ Iniciar", style="Green.TButton")
            self.rclick_status.configure(text="OFF", foreground="#f38ba8")
        else:
            try:
                interval = float(self.rclick_interval_var.get())
                if interval <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Inválido", "Digite um número positivo para o intervalo.")
                return
            self.right_click_active = True
            self.rclick_btn.configure(text="■ Parar", style="Red.TButton")
            self.rclick_status.configure(text="ON", foreground="#a6e3a1")
            t = RightClickThread(interval, on_status=lambda m: self._set_status(f"[Clique] {m}"))
            self.right_click_thread = t
            t.start()

    # ── Aba Anti-Idle ─────────────────────────────────────────────────────────
    def _build_anti_idle_tab(self, parent):
        info = ttk.Label(parent, text="A cada 10-13 minutos (aleatório), segura Ctrl e\n"
                                      "pressiona as setas ↑ → ↓ ← para evitar desconexão.",
                         wraplength=480, justify='left')
        info.pack(padx=10, pady=(15, 10), anchor='w')

        frame = ttk.LabelFrame(parent, text="  Anti-Idle  ")
        frame.pack(fill='x', padx=10, pady=5)
        inner = ttk.Frame(frame)
        inner.pack(fill='x', padx=8, pady=8)

        self.idle_btn = ttk.Button(inner, text="▶ Iniciar", style="Green.TButton",
                                   command=self._toggle_anti_idle)
        self.idle_btn.pack(side='left', padx=5)
        self.idle_status = ttk.Label(inner, text="OFF", foreground="#f38ba8",
                                     font=("Consolas", 9))
        self.idle_status.pack(side='left', padx=10)

    def _toggle_anti_idle(self):
        if self.anti_idle_active:
            if self.anti_idle_thread:
                self.anti_idle_thread.stop()
                self.anti_idle_thread = None
            self.anti_idle_active = False
            self.idle_btn.configure(text="▶ Iniciar", style="Green.TButton")
            self.idle_status.configure(text="OFF", foreground="#f38ba8")
        else:
            self.anti_idle_active = True
            self.idle_btn.configure(text="■ Parar", style="Red.TButton")
            self.idle_status.configure(text="ON", foreground="#a6e3a1")
            t = AntiIdleThread(on_status=lambda m: self._set_status(f"[AntiIdle] {m}"))
            self.anti_idle_thread = t
            t.start()

    # ── Aba Pesca ─────────────────────────────────────────────────────────────
    def _build_fishing_tab(self, parent):
        info = ttk.Label(parent, text="Selecione imagens da vara de pescar e da água.\n"
                                      "O bot clica com botão direito na vara, depois na água.",
                         wraplength=480, justify='left')
        info.pack(padx=10, pady=(10, 5), anchor='w')

        # Imagem da vara
        rod_frame = ttk.LabelFrame(parent, text="  Imagem da Vara  ")
        rod_frame.pack(fill='x', padx=10, pady=3)
        rod_inner = ttk.Frame(rod_frame)
        rod_inner.pack(fill='x', padx=8, pady=4)

        self.rod_label = ttk.Label(rod_inner, text="Nenhuma imagem selecionada", foreground="#a6adc8")
        self.rod_label.pack(side='left', expand=True, fill='x')
        ttk.Button(rod_inner, text="📂 Selecionar", command=self._select_rod_image).pack(side='right')

        self.rod_preview = ttk.Label(rod_frame)
        self.rod_preview.pack(padx=8, pady=4)

        # Imagem da água
        water_frame = ttk.LabelFrame(parent, text="  Imagem da Água  ")
        water_frame.pack(fill='x', padx=10, pady=3)
        water_inner = ttk.Frame(water_frame)
        water_inner.pack(fill='x', padx=8, pady=4)

        self.water_label = ttk.Label(water_inner, text="Nenhuma imagem selecionada", foreground="#a6adc8")
        self.water_label.pack(side='left', expand=True, fill='x')
        ttk.Button(water_inner, text="📂 Selecionar", command=self._select_water_image).pack(side='right')

        self.water_preview = ttk.Label(water_frame)
        self.water_preview.pack(padx=8, pady=4)

        # Controles
        ctrl_frame = ttk.Frame(parent)
        ctrl_frame.pack(fill='x', padx=10, pady=8)

        self.fish_btn = ttk.Button(ctrl_frame, text="▶ Iniciar Pesca", style="Green.TButton",
                                   command=self._toggle_fishing)
        self.fish_btn.pack(side='left', padx=5)
        self.fish_status = ttk.Label(ctrl_frame, text="OFF", foreground="#f38ba8",
                                     font=("Consolas", 9))
        self.fish_status.pack(side='left', padx=10)

    def _select_rod_image(self):
        path = filedialog.askopenfilename(filetypes=[("Imagens", "*.png *.jpg *.bmp")])
        if path:
            self.rod_image_path.set(path)
            self.rod_label.configure(text=os.path.basename(path))
            self._show_preview(self.rod_preview, path)

    def _select_water_image(self):
        path = filedialog.askopenfilename(filetypes=[("Imagens", "*.png *.jpg *.bmp")])
        if path:
            self.water_image_path.set(path)
            self.water_label.configure(text=os.path.basename(path))
            self._show_preview(self.water_preview, path)

    def _show_preview(self, label_widget, path):
        try:
            img = Image.open(path)
            img.thumbnail((80, 80))
            photo = ImageTk.PhotoImage(img)
            label_widget.configure(image=photo)
            label_widget.image = photo
        except Exception:
            pass

    def _toggle_fishing(self):
        if self.fishing_active:
            if self.fishing_thread:
                self.fishing_thread.stop()
                self.fishing_thread = None
            self.fishing_active = False
            self.fish_btn.configure(text="▶ Iniciar Pesca", style="Green.TButton")
            self.fish_status.configure(text="OFF", foreground="#f38ba8")
        else:
            rod = self.rod_image_path.get()
            water = self.water_image_path.get()
            if not rod or not water:
                messagebox.showwarning("Faltando", "Selecione ambas as imagens (vara e água).")
                return
            if not os.path.isfile(rod) or not os.path.isfile(water):
                messagebox.showwarning("Faltando", "Um ou mais arquivos de imagem não encontrados.")
                return
            self.fishing_active = True
            self.fish_btn.configure(text="■ Parar Pesca", style="Red.TButton")
            self.fish_status.configure(text="ON", foreground="#a6e3a1")
            t = FishingThread(rod, water, confidence=0.6,
                              on_status=lambda m: self._set_status(f"[Pesca] {m}"))
            self.fishing_thread = t
            t.start()

    # ── Aba Monstro ───────────────────────────────────────────────────────────
    def _build_monster_tab(self, parent):
        info = ttk.Label(parent, text="Selecione uma imagem do nome do monstro.\n"
                                      "O bot detecta na tela e clica no centro.",
                         wraplength=480, justify='left')
        info.pack(padx=10, pady=(10, 5), anchor='w')

        img_frame = ttk.LabelFrame(parent, text="  Imagem do Nome do Monstro  ")
        img_frame.pack(fill='x', padx=10, pady=5)
        img_inner = ttk.Frame(img_frame)
        img_inner.pack(fill='x', padx=8, pady=4)

        self.monster_label = ttk.Label(img_inner, text="Nenhuma imagem selecionada", foreground="#a6adc8")
        self.monster_label.pack(side='left', expand=True, fill='x')
        ttk.Button(img_inner, text="📂 Selecionar", command=self._select_monster_image).pack(side='right')

        self.monster_preview = ttk.Label(img_frame)
        self.monster_preview.pack(padx=8, pady=4)

        ctrl_frame = ttk.Frame(parent)
        ctrl_frame.pack(fill='x', padx=10, pady=8)

        self.monster_btn = ttk.Button(ctrl_frame, text="▶ Iniciar Targeting", style="Green.TButton",
                                      command=self._toggle_monster)
        self.monster_btn.pack(side='left', padx=5)
        self.monster_status_lbl = ttk.Label(ctrl_frame, text="OFF", foreground="#f38ba8",
                                            font=("Consolas", 9))
        self.monster_status_lbl.pack(side='left', padx=10)

    def _select_monster_image(self):
        path = filedialog.askopenfilename(filetypes=[("Imagens", "*.png *.jpg *.bmp")])
        if path:
            self.monster_image_path.set(path)
            self.monster_label.configure(text=os.path.basename(path))
            self._show_preview(self.monster_preview, path)

    def _toggle_monster(self):
        if self.monster_active:
            if self.monster_thread:
                self.monster_thread.stop()
                self.monster_thread = None
            self.monster_active = False
            self.monster_btn.configure(text="▶ Iniciar Targeting", style="Green.TButton")
            self.monster_status_lbl.configure(text="OFF", foreground="#f38ba8")
        else:
            mpath = self.monster_image_path.get()
            if not mpath or not os.path.isfile(mpath):
                messagebox.showwarning("Faltando", "Selecione uma imagem do nome do monstro.")
                return
            self.monster_active = True
            self.monster_btn.configure(text="■ Parar Targeting", style="Red.TButton")
            self.monster_status_lbl.configure(text="ON", foreground="#a6e3a1")
            t = MonsterTargetThread(mpath, confidence=0.6,
                                    on_status=lambda m: self._set_status(f"[Monstro] {m}"))
            self.monster_thread = t
            t.start()

    # ── Aba Tutorial ──────────────────────────────────────────────────────────
    def _build_tutorial_tab(self, parent):
        text_widget = tk.Text(parent, wrap='word', bg="#1e1e2e", fg="#cdd6f4",
                              font=("Segoe UI", 10), bd=0, padx=12, pady=12,
                              insertbackground="#cdd6f4", selectbackground="#45475a")
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        text_widget.pack(fill='both', expand=True)

        tutorial = (
            "═══════════════════════════════════════\n"
            "           BOT RZ - TUTORIAL\n"
            "═══════════════════════════════════════\n\n"
            "⌨ ABA HOTKEYS\n"
            "─────────────────────────────────\n"
            "• Escolha uma tecla (F1-F12, letras, etc.)\n"
            "  e defina o intervalo em segundos.\n"
            "• O bot pressionará a tecla a cada X segundos,\n"
            "  com até 20% de atraso aleatório adicional.\n"
            "• Exemplo: 20s → pressiona entre 20s e 24s.\n"
            "• Você pode rodar até 5 teclas ao mesmo tempo.\n"
            "• Clique ▶ Iniciar para começar, ■ Parar para parar.\n\n"
            "🖱 ABA CLIQUE DIREITO\n"
            "─────────────────────────────────\n"
            "• Defina o intervalo em segundos.\n"
            "• O bot clicará com botão direito na posição\n"
            "  atual do mouse a cada X segundos (+20% random).\n\n"
            "🛡 ABA ANTI-IDLE\n"
            "─────────────────────────────────\n"
            "• Clique Iniciar. A cada 10 a 13 minutos\n"
            "  (aleatório), o bot segura CTRL e pressiona\n"
            "  as setas (↑ → ↓ ←) para evitar desconexão.\n\n"
            "🎣 ABA PESCA\n"
            "─────────────────────────────────\n"
            "• Clique 📂 Selecionar para escolher uma\n"
            "  imagem da vara de pescar e da água.\n"
            "• DICA: Tire um print pequeno (recorte) de\n"
            "  apenas a vara e apenas a água do jogo.\n"
            "• O bot clicará com direito na vara, depois\n"
            "  clicará em um ponto aleatório de água.\n\n"
            "⚔ ABA MONSTRO\n"
            "─────────────────────────────────\n"
            "• Clique 📂 Selecionar para escolher uma\n"
            "  imagem do nome do monstro na tela.\n"
            "• DICA: Tire um print pequeno (recorte) de\n"
            "  apenas o texto do nome.\n"
            "• O bot detectará o nome na tela e clicará\n"
            "  no centro dele.\n\n"
            "⚠ NOTAS IMPORTANTES\n"
            "─────────────────────────────────\n"
            "• Todas as ações compartilham um lock: se\n"
            "  uma ação está executando, as outras esperam\n"
            "  (+1s de intervalo entre ações).\n"
            "• Você pode fechar o programa a qualquer momento.\n"
            "• Use imagens .png para melhores resultados.\n"
            "• Mantenha as imagens pequenas e específicas.\n"
            "• Um arquivo bot_rz.log é gerado para debug.\n"
            "═══════════════════════════════════════\n"
        )
        text_widget.insert('1.0', tutorial)
        text_widget.configure(state='disabled')

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _set_status(self, msg):
        """Atualização thread-safe da barra de status."""
        try:
            self.root.after(0, lambda: self.status_var.set(msg))
        except Exception:
            pass

    def _on_close(self):
        """Para todas as threads de forma limpa."""
        write_log("Encerrando Bot RZ...")
        for i in range(5):
            if self.hotkey_threads[i]:
                self.hotkey_threads[i].stop()
        if self.right_click_thread:
            self.right_click_thread.stop()
        if self.anti_idle_thread:
            self.anti_idle_thread.stop()
        if self.fishing_thread:
            self.fishing_thread.stop()
        if self.monster_thread:
            self.monster_thread.stop()
        write_log("Bot RZ encerrado")
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    # Limpar log anterior
    try:
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            f.write("")
    except:
        pass
    app = BotApp()
    app.run()
