import win32gui
import win32process
import psutil
from mss import mss
import pytesseract
import pyperclip
from PIL import Image
import io
from datetime import datetime

class ActivityMonitor:
    def __init__(self):
        self.last_window = None
        self.last_clipboard = ""
        
    def get_active_window(self):
        """Get currently active window title and process name"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            process_name = process.name()
            
            return {
                "title": title,
                "process": process_name,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {"title": "", "process": "", "error": str(e)}
    
    def capture_screen_region(self, monitor_number=1):
        """Capture screenshot of specified monitor"""
        try:
            with mss() as sct:
                monitor = sct.monitors[monitor_number]
                screenshot = sct.grab(monitor)
                img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
                return img
        except Exception as e:
            print(f"Screen capture error: {e}")
            return None
    
    def ocr_screen(self, image=None):
        """Extract text from screen using OCR"""
        try:
            if image is None:
                image = self.capture_screen_region()
            
            if image:
                # Resize for faster OCR
                image.thumbnail((800, 600))
                text = pytesseract.image_to_string(image)
                return text.strip()
            return ""
        except Exception as e:
            print(f"OCR error: {e}")
            return ""
    
    def get_clipboard(self):
        """Get current clipboard content"""
        try:
            content = pyperclip.paste()
            if content != self.last_clipboard:
                self.last_clipboard = content
                return {"content": content, "changed": True}
            return {"content": content, "changed": False}
        except Exception as e:
            return {"content": "", "changed": False, "error": str(e)}
    
    def get_running_processes(self):
        """Get list of running processes"""
        try:
            processes = []
            for proc in psutil.process_iter(['name', 'cpu_percent']):
                try:
                    info = proc.info
                    if info['cpu_percent'] and info['cpu_percent'] > 0:
                        processes.append(info['name'])
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            return processes[:20]  # Top 20
        except Exception as e:
            return []
    
    def get_activity_summary(self, include_ocr=False):
        """Get comprehensive activity summary"""
        summary = {
            "active_window": self.get_active_window(),
            "clipboard": self.get_clipboard(),
            "processes": self.get_running_processes()
        }
        
        if include_ocr:
            summary["screen_text"] = self.ocr_screen()
        
        return summary

activity_monitor = ActivityMonitor()
