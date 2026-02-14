import psutil
import platform

def detect_vm():
    vm_keywords = ["vmware", "virtualbox", "qemu"]
    system = platform.uname().node.lower()
    return any(k in system for k in vm_keywords)

def detect_screen_share():
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and proc.info['name'].lower() in ["obs.exe", "anydesk.exe", "zoom.exe"]:
            return True
    return False
