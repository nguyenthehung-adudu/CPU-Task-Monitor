import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from process_utils import get_process_list

def show_stats(root):
    grouped = get_process_list(group=True)

    # Top 5 CPU
    top_cpu = sorted(grouped.items(), key=lambda x: x[1]["cpu"], reverse=True)[:5]
    cpu_names = [name for name, data in top_cpu]
    cpu_values = [data["cpu"] for _, data in top_cpu]

    # Top 5 RAM
    top_ram = sorted(grouped.items(), key=lambda x: x[1]["ram"], reverse=True)[:5]
    ram_names = [name for name, data in top_ram]
    ram_values = [data["ram"] for _, data in top_ram]

    # Cửa sổ thống kê
    win = tk.Toplevel(root)
    win.title("📊 Thống kê tài nguyên")
    win.geometry("800x600")

    fig, axs = plt.subplots(1, 2, figsize=(10, 4))

    # Biểu đồ CPU
    axs[0].barh(cpu_names, cpu_values, color="orange")
    axs[0].set_title("Top 5 CPU usage (%)")
    axs[0].invert_yaxis()

    # Biểu đồ RAM
    axs[1].barh(ram_names, ram_values, color="skyblue")
    axs[1].set_title("Top 5 RAM usage (%)")
    axs[1].invert_yaxis()

    plt.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)
