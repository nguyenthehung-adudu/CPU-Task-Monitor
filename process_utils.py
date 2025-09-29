import psutil, os
from PIL import Image, ImageTk
import win32gui, win32con, win32ui

_icon_cache = {}

def get_icon_from_exe(path, size=(16, 16)):
    """Trích xuất icon từ file exe"""
    if not path or not os.path.exists(path):
        return None
    if path in _icon_cache:
        return _icon_cache[path]

    large, small = win32gui.ExtractIconEx(path, 0)
    if small:
        hicon = small[0]
    elif large:
        hicon = large[0]
    else:
        return None

    hdc = win32ui.CreateDCFromHandle(win32gui.GetDC(0))
    hbmp = win32ui.CreateBitmap()
    hbmp.CreateCompatibleBitmap(hdc, size[0], size[1])
    hdc_mem = hdc.CreateCompatibleDC()
    hdc_mem.SelectObject(hbmp)
    win32gui.DrawIconEx(hdc_mem.GetHandleOutput(), 0, 0, hicon, size[0], size[1], 0, None, win32con.DI_NORMAL)

    bmpinfo = hbmp.GetInfo()
    bmpstr = hbmp.GetBitmapBits(True)
    img = Image.frombuffer('RGB', (bmpinfo['bmWidth'], bmpinfo['bmHeight']), bmpstr, 'raw', 'BGRX', 0, 1)
    img = img.resize(size, Image.LANCZOS)
    photo = ImageTk.PhotoImage(img)

    _icon_cache[path] = photo
    return photo

def get_process_list(group=True):
    """Lấy danh sách tiến trình, có thể gộp theo tên"""
    grouped = {}
    result = []

    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'exe']):
        try:
            name = proc.info['name']
            pid = proc.info['pid']
            exe = proc.info.get('exe', "")
            cpu = proc.cpu_percent(interval=0.0)
            mem = proc.info['memory_percent']

            if group:
                if name not in grouped:
                    grouped[name] = {"cpu": 0, "ram": 0, "exe": exe, "children": []}
                grouped[name]["cpu"] += cpu
                grouped[name]["ram"] += mem
                grouped[name]["children"].append((pid, cpu, mem, exe))
            else:
                result.append((name, pid, cpu, mem, exe))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if group:
        return grouped
    return result
