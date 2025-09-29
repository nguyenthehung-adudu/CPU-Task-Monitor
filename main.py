import psutil
import time

def monitor(cpu_threshold, duration, interval, running_flag, log_callback):
    """Theo dõi tiến trình và kill nếu vượt CPU threshold"""
    counter = {}

    while running_flag["running"]:
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
            try:
                cpu = proc.cpu_percent(interval=0.0)
                if cpu > cpu_threshold:
                    counter[proc.pid] = counter.get(proc.pid, 0) + 1
                    log_callback(f"[CẢNH BÁO] {proc.info['name']} (PID {proc.pid}) vượt CPU {cpu:.1f}%\n", "warn")

                    if counter[proc.pid] >= duration:
                        proc.kill()
                        log_callback(f"[KILL] Đã tắt {proc.info['name']} (PID {proc.pid})\n", "kill")
                        counter[proc.pid] = 0
                else:
                    counter[proc.pid] = 0
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        time.sleep(interval)
