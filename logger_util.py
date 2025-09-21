import csv
import subprocess
import threading
import time

class LatencyLogger:
    def __init__(self, latency_file="latency.csv", gpu_file="gpu_log.csv", cpu_file="cpu_log.csv"):
        self.latency_file = latency_file
        self.gpu_file = gpu_file
        self.cpu_file = cpu_file
        # Initialize CSVs
        for file, header in [(latency_file, ["Row","Service","Time(s)"]),
                             (gpu_file, ["Timestamp","GPU_Util(%)","Mem_Used(MB)"]),
                             (cpu_file, ["Timestamp","CPU_Util(%)","Mem_Used(MB)"])]:
            with open(file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(header)

    def log_latency(self, row, service, time_taken):
        with open(self.latency_file, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([row, service, f"{time_taken:.4f}"])

    def _record_gpu(self):
        with open(self.gpu_file, "a", newline="") as f:
            writer = csv.writer(f)
            while self._gpu_recording:
                output = subprocess.check_output(
                    ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"]
                ).decode("utf-8").strip()
                gpu_util, mem_used = output.split(", ")
                writer.writerow([time.time(), gpu_util, mem_used])
                time.sleep(1)

    def _record_cpu(self):
        with open(self.cpu_file, "a", newline="") as f:
            writer = csv.writer(f)
            while self._cpu_recording:
                # Simple CPU/mem usage using psutil
                import psutil
                writer.writerow([time.time(), psutil.cpu_percent(), psutil.virtual_memory().used / (1024*1024)])
                time.sleep(1)

    def start_monitoring(self):
        self._gpu_recording = True
        self._cpu_recording = True
        self.gpu_thread = threading.Thread(target=self._record_gpu)
        self.cpu_thread = threading.Thread(target=self._record_cpu)
        self.gpu_thread.start()
        self.cpu_thread.start()

    def stop_monitoring(self):
        self._gpu_recording = False
        self._cpu_recording = False
        self.gpu_thread.join()
        self.cpu_thread.join()
