"""
Durum Paneli
Sistem durumu ve mesajlarını gösteren panel
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime


class StatusPanel(tk.Frame):
    """Durum paneli sınıfı"""
    
    def __init__(self, parent):
        """
        Args:
            parent: Üst widget
        """
        super().__init__(parent, bg='#f0f0f0', relief=tk.RAISED, borderwidth=2)
        
        # Ana frame
        self.main_frame = tk.Frame(self, bg='#f0f0f0')
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Başlık
        title_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            title_frame,
            text="📊 Sistem Durumu",
            font=('Arial', 11, 'bold'),
            bg='#f0f0f0',
            fg='#333333'
        ).pack(side=tk.LEFT)
        
        # Zaman etiketi
        self.time_label = tk.Label(
            title_frame,
            text="",
            font=('Arial', 9),
            bg='#f0f0f0',
            fg='#666666'
        )
        self.time_label.pack(side=tk.RIGHT)
        
        # Durum mesajı frame
        status_frame = tk.Frame(self.main_frame, bg='white', relief=tk.SUNKEN, borderwidth=1)
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        # Durum metni
        self.status_text = tk.Text(
            status_frame,
            height=6,
            font=('Courier New', 9),
            bg='white',
            fg='#333333',
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        self.status_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(status_frame, command=self.status_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_text.config(yscrollcommand=scrollbar.set)
        
        # Temizle butonu
        tk.Button(
            self.main_frame,
            text="🗑️ Temizle",
            command=self._clear_status,
            bg='#f44336',
            fg='white',
            font=('Arial', 8, 'bold'),
            cursor='hand2'
        ).pack(side=tk.RIGHT, pady=(5, 0))
        
        # İlk mesaj
        self.update_status("✅ Sistem hazır - Bekleniyor...")
        
        # Zaman güncellemesi
        self._update_time()
    
    def update_status(self, message, level='info'):
        """
        Durum mesajını güncelle
        
        Args:
            message: str - Gösterilecek mesaj
            level: str - Mesaj seviyesi ('info', 'success', 'warning', 'error')
        """
        try:
            # Zaman damgası
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # Seviye ikonları
            icons = {
                'info': 'ℹ️',
                'success': '✅',
                'warning': '⚠️',
                'error': '❌'
            }
            icon = icons.get(level, 'ℹ️')
            
            # Mesajı formatla
            formatted_message = f"[{timestamp}] {icon} {message}\n"
            
            # Text widget'a ekle
            self.status_text.config(state=tk.NORMAL)
            self.status_text.insert(tk.END, formatted_message)
            self.status_text.see(tk.END)  # En alta scroll
            self.status_text.config(state=tk.DISABLED)
            
            # Renklendirme
            if level == 'error':
                self.config(bg='#ffcccc')
            elif level == 'warning':
                self.config(bg='#fff9c4')
            elif level == 'success':
                self.config(bg='#c8e6c9')
            else:
                self.config(bg='#f0f0f0')
            
            # Konsola da yazdır
            print(formatted_message.strip())
            
        except Exception as e:
            print(f"❌ Status panel güncelleme hatası: {str(e)}")
    
    def _clear_status(self):
        """Durum mesajlarını temizle"""
        self.status_text.config(state=tk.NORMAL)
        self.status_text.delete(1.0, tk.END)
        self.status_text.config(state=tk.DISABLED)
        self.update_status("Durum mesajları temizlendi")
    
    def _update_time(self):
        """Zaman etiketini güncelle"""
        try:
            current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            self.time_label.config(text=current_time)
            
            # Her saniye güncelle
            self.after(1000, self._update_time)
        except:
            pass
    
    def add_separator(self):
        """Ayırıcı çizgi ekle"""
        separator = "─" * 80 + "\n"
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, separator)
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)
    
    def update_info(self, message):
        """Bilgi mesajı (mavi)"""
        self.update_status(message, level='info')
    
    def update_success(self, message):
        """Başarı mesajı (yeşil)"""
        self.update_status(message, level='success')
    
    def update_warning(self, message):
        """Uyarı mesajı (sarı)"""
        self.update_status(message, level='warning')
    
    def update_error(self, message):
        """Hata mesajı (kırmızı)"""
        self.update_status(message, level='error')