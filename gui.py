import tkinter as tk
from tkinter import scrolledtext, font
import threading
from main import monitor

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

def run_gui():
    root = tk.Tk()
    root.title("CPU Process Monitor")
    root.geometry("600x400")
    root.configure(bg="#eaf2f8")

    running_flag = {"running": False}

    title_font = font.Font(family="Arial", size=16, weight="bold")
    tk.Label(root, text="⚡ CPU Process Manager ⚡", bg="#eaf2f8", fg="#2c3e50", font=title_font).pack(pady=10)

    frame_inputs = tk.LabelFrame(root, text="Cấu hình", padx=10, pady=10, bg="#fdfefe")
    frame_inputs.pack(pady=10, fill="x", padx=20)

    tk.Label(frame_inputs, text="CPU (%)").grid(row=0, column=0, padx=5)
    cpu_entry = tk.Entry(frame_inputs, width=8); cpu_entry.insert(0, "50")
    cpu_entry.grid(row=0, column=1, padx=5)

    tk.Label(frame_inputs, text="Số lần vượt ngưỡng").grid(row=0, column=2, padx=5)
    dur_entry = tk.Entry(frame_inputs, width=8); dur_entry.insert(0, "3")
    dur_entry.grid(row=0, column=3, padx=5)

    tk.Label(frame_inputs, text="Thời gian quét (s)").grid(row=0, column=4, padx=5)
    int_entry = tk.Entry(frame_inputs, width=8); int_entry.insert(0, "5")
    int_entry.grid(row=0, column=5, padx=5)

    frame_buttons = tk.Frame(root, bg="#eaf2f8")
    frame_buttons.pack(pady=10)

    tk.Button(frame_buttons, text="▶ Start", width=12, bg="#27ae60", fg="white",
              command=lambda: start_monitor(cpu_entry, dur_entry, int_entry, log_box, running_flag)).grid(row=0, column=0, padx=15)

    tk.Button(frame_buttons, text="■ Stop", width=12, bg="#c0392b", fg="white",
              command=lambda: stop_monitor(log_box, running_flag)).grid(row=0, column=1, padx=15)

    frame_log = tk.LabelFrame(root, text="Nhật ký", padx=5, pady=5, bg="#fdfefe")
    frame_log.pack(fill="both", expand=True, padx=20, pady=10)

    log_box = scrolledtext.ScrolledText(frame_log, width=70, height=15, bg="black", fg="white", font=("Consolas", 10))
    log_box.pack(fill="both", expand=True)

    log_box.tag_config("info", foreground="lightgreen")
    log_box.tag_config("warn", foreground="yellow")
    log_box.tag_config("kill", foreground="red")

    root.mainloop()

if __name__ == "__main__":
    run_gui()
