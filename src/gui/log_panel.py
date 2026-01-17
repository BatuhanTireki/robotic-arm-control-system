"""
Log Paneli
Sistem mesajlarını gösterir
"""

import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime


class LogPanel:
    """
    Sistem log görüntüleme paneli
    """
    
    def __init__(self, parent):
        """
        Args:
            parent: tkinter parent widget
        """
        self.frame = tk.LabelFrame(parent, text="📋 Sistem Logları", 
                                   font=('Arial', 11, 'bold'),
                                   padx=10, pady=10)
        
        # ScrolledText widget
        self.log_text = scrolledtext.ScrolledText(
            self.frame,
            width=80,
            height=12,
            font=('Consolas', 9),
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Tag'ler (renkli log için)
        self.log_text.tag_config('INFO', foreground='black')
        self.log_text.tag_config('SUCCESS', foreground='green', font=('Consolas', 9, 'bold'))
        self.log_text.tag_config('WARNING', foreground='orange', font=('Consolas', 9, 'bold'))
        self.log_text.tag_config('ERROR', foreground='red', font=('Consolas', 9, 'bold'))
        
        # Temizleme butonu
        btn_frame = tk.Frame(self.frame)
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        tk.Button(btn_frame, text="🗑️ Temizle", command=self.clear,
                 bg='#f44336', fg='white', font=('Arial', 9)).pack(side=tk.LEFT)
        
        # İlk mesaj
        self.add_log("Sistem başlatıldı...", 'SUCCESS')
    
    def add_log(self, message, level='INFO'):
        """
        Log mesajı ekle
        
        Args:
            message: str - Log mesajı
            level: str - 'INFO', 'SUCCESS', 'WARNING', 'ERROR'
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, formatted_message, level)
        self.log_text.see(tk.END)  # Auto-scroll
        self.log_text.config(state=tk.DISABLED)
    
    def clear(self):
        """Log'ları temizle"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.add_log("Log temizlendi", 'INFO')
    
    def pack(self, **kwargs):
        """Frame'i pack et"""
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """Frame'i grid et"""
        self.frame.grid(**kwargs)