



























import psutil
import pandas as pd
from datetime import datetime

# Dummy processes list (simulated)
dummy_processes = [
    {'pid': 1001, 'name': 'DummyProcess1', 'cpu_percent': 5.2, 'memory_percent': 2.1},
    {'pid': 1002, 'name': 'DummyProcess2', 'cpu_percent': 10.5, 'memory_percent': 4.3},
    {'pid': 1003, 'name': 'DummyProcess3', 'cpu_percent': 2.8, 'memory_percent': 1.7},
    {'pid': 1004, 'name': 'DummyProcess4', 'cpu_percent': 7.1, 'memory_percent': 3.9},
    {'pid': 1005, 'name': 'DummyProcess5', 'cpu_percent': 1.4, 'memory_percent': 0.8},
]

def get_system_stats():
    """
    Get current system statistics: CPU, memory, disk usage.
    Returns a dict with percentages.
    """
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    return {
        'cpu': cpu_percent,
        'memory': memory.percent,
        'disk': disk.percent,
        'timestamp': datetime.now()
    }

def get_process_list():
    """
    Get list of real running processes.
    Returns a pandas DataFrame with pid, name, cpu_percent, memory_percent.
    """
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            processes.append({
                'pid': proc.info['pid'],
                'name': proc.info['name'],
                'cpu_percent': proc.info['cpu_percent'] or 0.0,
                'memory_percent': proc.info['memory_percent'] or 0.0
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return pd.DataFrame(processes)
