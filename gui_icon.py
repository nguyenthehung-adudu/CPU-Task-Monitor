import tkinter as tk
from tkinter import ttk, scrolledtext, font
from process_utils import get_process_list, get_icon_from_exe
from main import monitor
import threading

def add_log(log_box, message, tag="info"):
    log_box.insert(tk.END, message, tag)
    log_box.see(tk.END)

def start_monitor(cpu_entry, dur_entry, int_entry, log_box, running_flag):
    if not running_flag["running"]:
        running_flag["running"] = True
        cpu_threshold = int(cpu_entry.get())
        duration = int(dur_entry.get())
        interval = int(int_entry.get())
        t = threading.Thread(
            target=monitor,
            args=(cpu_threshold, duration, interval, running_flag,
                  lambda msg, tag: add_log(log_box, msg, tag))
        )
        t.daemon = True
        t.start()
        add_log(log_box, ">>> Bắt đầu giám sát...\n", "info")

def stop_monitor(log_box, running_flag):
    running_flag["running"] = False
    add_log(log_box, ">>> Dừng giám sát.\n", "info")

def sort_column(tree, col, reverse, sort_state):
    """Sắp xếp cột và lưu trạng thái"""
    sort_state["col"] = col
    sort_state["reverse"] = reverse
    data_list = []
    for child in tree.get_children(""):
        val = tree.set(child, col)
        try:
            val_num = float(val.replace("%", ""))
            data_list.append((val_num, child))
        except:
            data_list.append((val, child))
    data_list.sort(reverse=reverse, key=lambda x: x[0])
    for index, (val, child) in enumerate(data_list):
        tree.move(child, "", index)
    # sau khi sort, gắn lại event heading để click tiếp tục đảo chiều
    tree.heading(col, command=lambda: sort_column(tree, col, not reverse, sort_state))

def update_task_list(tree, sort_state):
    for i in tree.get_children():
        tree.delete(i)

    grouped = get_process_list(group=True)

    for name, data in grouped.items():
        icon = get_icon_from_exe(data["exe"])
        # tiến trình cha (tổng CPU & RAM)
        if icon:
            parent = tree.insert("", "end", text=name,
                                 values=(f"{data['cpu']:.1f}%", f"{data['ram']:.1f}%"),
                                 image=icon)
        else:
            parent = tree.insert("", "end", text=name,
                                 values=(f"{data['cpu']:.1f}%", f"{data['ram']:.1f}%"))

        # tiến trình con (PID đưa vào text thay vì cột)
        for pid, cpu, mem, exe in data["children"]:
            tree.insert(parent, "end",
                        text=f"{name} (PID {pid})",
                        values=(f"{cpu:.1f}%", f"{mem:.1f}%"))

    # giữ nguyên sort hiện tại
    if sort_state["col"]:
        sort_column(tree, sort_state["col"], sort_state["reverse"], sort_state)

    # cập nhật lại sau 3s
    tree.after(3000, lambda: update_task_list(tree, sort_state))

def run_gui():
    root = tk.Tk()
    root.title("Ứng dụng quản lý tiến trình (Có icon + Nhóm tiến trình)")
    root.geometry("900x600")
    root.configure(bg="#eaf2f8")

    running_flag = {"running": False}
    sort_state = {"col": None, "reverse": False}

    title_font = font.Font(family="Arial", size=16, weight="bold")
    tk.Label(root, text="⚡ CPU Process Manager (Có Icon + Nhóm tiến trình) ⚡",
             bg="#eaf2f8", fg="#2c3e50", font=title_font).pack(pady=10)

    # vùng nhập config
    frame_inputs = tk.LabelFrame(root, text="Cấu hình giám sát",
                                 padx=10, pady=10, bg="#fdfefe", fg="#2c3e50")
    frame_inputs.pack(pady=10, fill="x", padx=20)

    tk.Label(frame_inputs, text="Ngưỡng CPU (%)").grid(row=0, column=0, padx=5)
    cpu_entry = tk.Entry(frame_inputs, width=8); cpu_entry.insert(0, "50")
    cpu_entry.grid(row=0, column=1, padx=5)

    tk.Label(frame_inputs, text="Số lần vượt ngưỡng").grid(row=0, column=2, padx=5)
    dur_entry = tk.Entry(frame_inputs, width=8); dur_entry.insert(0, "3")
    dur_entry.grid(row=0, column=3, padx=5)

    tk.Label(frame_inputs, text="Thời gian quét (giây)").grid(row=0, column=4, padx=5)
    int_entry = tk.Entry(frame_inputs, width=8); int_entry.insert(0, "5")
    int_entry.grid(row=0, column=5, padx=5)

    # nút điều khiển
    frame_buttons = tk.Frame(root, bg="#eaf2f8")
    frame_buttons.pack(pady=10)

    tk.Button(frame_buttons, text="▶ Start", width=12, bg="#27ae60", fg="white",
              command=lambda: start_monitor(cpu_entry, dur_entry, int_entry, log_box, running_flag)).grid(row=0, column=0, padx=15)

    tk.Button(frame_buttons, text="■ Stop", width=12, bg="#c0392b", fg="white",
              command=lambda: stop_monitor(log_box, running_flag)).grid(row=0, column=1, padx=15)

    # bảng tiến trình
    frame_tasks = tk.LabelFrame(root, text="Danh sách tiến trình", padx=5, pady=5, bg="#fdfefe", fg="#2c3e50")
    frame_tasks.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("CPU %", "RAM %")
    tree = ttk.Treeview(frame_tasks, columns=columns, show="tree headings", height=12)
    tree.heading("#0", text="Tên tiến trình")
    tree.column("#0", width=300)

    for col in columns:
        tree.heading(col, text=col, command=lambda _col=col: sort_column(tree, _col, False, sort_state))
        tree.column(col, width=120, anchor="center")

    tree.pack(fill="both", expand=True)

    update_task_list(tree, sort_state)

    # log box
    frame_log = tk.LabelFrame(root, text="Nhật ký tiến trình", padx=5, pady=5, bg="#fdfefe", fg="#2c3e50")
    frame_log.pack(fill="both", expand=True, padx=20, pady=10)

    log_box = scrolledtext.ScrolledText(frame_log, width=95, height=10, bg="black", fg="white", font=("Consolas", 10))
    log_box.pack(fill="both", expand=True)

    log_box.tag_config("info", foreground="lightgreen")
    log_box.tag_config("warn", foreground="yellow")
    log_box.tag_config("kill", foreground="red")

    root.mainloop()

if __name__ == "__main__":
    run_gui()
