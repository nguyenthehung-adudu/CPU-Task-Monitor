import tkinter as tk
from tkinter import ttk, scrolledtext, font
from process_utils import get_process_list, get_icon_from_exe
from main import monitor
import threading, psutil

# ---------------- Menu chức năng ---------------- #
def kill_selected_process(tree, log_box):
    sel = tree.selection()
    if not sel:
        return
    item = sel[0]
    pid_tags = tree.item(item)["tags"]   # chứa 1 hoặc nhiều PID
    if not pid_tags:
        log_box.insert(tk.END, "⚠ Không có PID để kill!\n", "warn")
        return

    killed = []
    for pid_str in pid_tags:
        try:
            pid = int(pid_str)
            p = psutil.Process(pid)
            p.terminate()
            killed.append(pid)
        except Exception as e:
            log_box.insert(tk.END, f"Không thể kill PID {pid_str}: {e}\n", "warn")

    if killed:
        log_box.insert(tk.END, f">>> Đã kill process: {', '.join(map(str, killed))}\n", "kill")

def copy_selected_info(tree, root):
    sel = tree.selection()
    if not sel:
        return
    item = tree.item(sel[0])
    text = item["text"]
    values = item["values"]
    pid_tags = tree.item(sel[0])["tags"]
    pid_info = f"PID(s): {', '.join(pid_tags)}" if pid_tags else "No PID"
    info = f"{text} ({pid_info}) | CPU: {values[0]} | RAM: {values[1]}"
    try:
        import pyperclip
        pyperclip.copy(info)
    except:
        root.clipboard_clear()
        root.clipboard_append(info)
    root.update()

# ---------------- GUI core ---------------- #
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
    tree.heading(col, command=lambda: sort_column(tree, col, not reverse, sort_state))

def update_task_list(tree, sort_state):
    for i in tree.get_children():
        tree.delete(i)

    grouped = get_process_list(group=True)

    for name, data in grouped.items():
        icon = get_icon_from_exe(data["exe"])
        # tiến trình cha (gắn toàn bộ PID con)
        group_pids = [str(pid) for pid, _, _, _ in data["children"]]
        if icon:
            parent = tree.insert("", "end", text=name,
                                 values=(f"{data['cpu']:.1f}%", f"{data['ram']:.1f}%"),
                                 image=icon,
                                 tags=tuple(group_pids))
        else:
            parent = tree.insert("", "end", text=name,
                                 values=(f"{data['cpu']:.1f}%", f"{data['ram']:.1f}%"),
                                 tags=tuple(group_pids))

        # tiến trình con (gắn 1 PID duy nhất)
        for pid, cpu, mem, exe in data["children"]:
            tree.insert(parent, "end",
                        text=name,
                        values=(f"{cpu:.1f}%", f"{mem:.1f}%"),
                        tags=(str(pid),))

    # giữ nguyên sort hiện tại
    if sort_state["col"]:
        sort_column(tree, sort_state["col"], sort_state["reverse"], sort_state)
        tree.heading(sort_state["col"],
                     command=lambda: sort_column(tree, sort_state["col"], not sort_state["reverse"], sort_state))

    tree.after(3000, lambda: update_task_list(tree, sort_state))

def run_gui():
    root = tk.Tk()
    root.title("Task Manager mini (Kill group process OK)")
    root.geometry("950x600")
    root.configure(bg="#eaf2f8")

    running_flag = {"running": False}
    sort_state = {"col": None, "reverse": False}

    title_font = font.Font(family="Arial", size=16, weight="bold")
    tk.Label(root, text="⚡ Task Manager mini (Icon + Sort + Right-click Menu) ⚡",
             bg="#eaf2f8", fg="#2c3e50", font=title_font).pack(pady=10)

    # config input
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

    # buttons
    frame_buttons = tk.Frame(root, bg="#eaf2f8")
    frame_buttons.pack(pady=10)

    tk.Button(frame_buttons, text="▶ Start", width=12, bg="#27ae60", fg="white",
              command=lambda: start_monitor(cpu_entry, dur_entry, int_entry, log_box, running_flag)).grid(row=0, column=0, padx=15)
    tk.Button(frame_buttons, text="■ Stop", width=12, bg="#c0392b", fg="white",
              command=lambda: stop_monitor(log_box, running_flag)).grid(row=0, column=1, padx=15)

    # task tree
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

    # right-click menu
    menu = tk.Menu(root, tearoff=0)
    menu.add_command(label="End Task", command=lambda: kill_selected_process(tree, log_box))
    menu.add_command(label="Copy Info", command=lambda: copy_selected_info(tree, root))

    def on_right_click(event):
        iid = tree.identify_row(event.y)
        if iid:
            tree.selection_set(iid)
            menu.post(event.x_root, event.y_root)

    tree.bind("<Button-3>", on_right_click)

    update_task_list(tree, sort_state)

    # log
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
