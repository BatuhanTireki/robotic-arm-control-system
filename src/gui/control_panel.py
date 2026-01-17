"""
Kontrol Paneli
Kullanıcı girişleri ve kontrol butonları
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random


class ControlPanel:
    """
    Ana kontrol paneli - koordinat girişi ve butonlar
    """
    
    def __init__(self, parent):
        """
        Args:
            parent: tkinter parent widget
        """
        self.frame = tk.LabelFrame(parent, text="🎮 Kontrol Paneli", 
                                   font=('Arial', 11, 'bold'),
                                   padx=15, pady=15)
        
        self.coordinates = []
        self.coordinate_entries = []
        
        self._create_mode_selector()
        self._create_notebook()
    
    def _create_mode_selector(self):
        """Mod seçim radyo butonları"""
        mode_frame = tk.Frame(self.frame)
        mode_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(mode_frame, text="Koordinat Giriş Modu:", 
                font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        
        self.mode_var = tk.StringVar(value='manual')
        
        tk.Radiobutton(mode_frame, text="✏️ Manuel Giriş", 
                      variable=self.mode_var, value='manual',
                      font=('Arial', 9)).pack(side=tk.LEFT, padx=10)
        
        tk.Radiobutton(mode_frame, text="🎲 Rastgele Üret", 
                      variable=self.mode_var, value='random',
                      font=('Arial', 9)).pack(side=tk.LEFT, padx=10)
    
    def _create_notebook(self):
        """Sekme yapısı oluştur"""
        self.notebook = ttk.Notebook(self.frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Manuel giriş sekmesi
        self.manual_frame = tk.Frame(self.notebook)
        self.notebook.add(self.manual_frame, text="✏️ Manuel Giriş")
        self._create_manual_tab()
        
        # Rastgele üretim sekmesi
        self.random_frame = tk.Frame(self.notebook)
        self.notebook.add(self.random_frame, text="🎲 Rastgele Üret")
        self._create_random_tab()
    
    def _create_manual_tab(self):
        """Manuel koordinat girişi sekmesi"""
        # Nokta sayısı
        count_frame = tk.Frame(self.manual_frame)
        count_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(count_frame, text="Nokta Sayısı:", 
                font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        
        self.point_count_var = tk.IntVar(value=5)
        tk.Spinbox(count_frame, from_=2, to=20, 
                  textvariable=self.point_count_var,
                  width=10, font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(count_frame, text="🔄 Alanları Oluştur", 
                 command=self._generate_entry_fields,
                 bg='#2196F3', fg='white', 
                 font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        
        # Başlangıç noktası
        start_frame = tk.Frame(self.manual_frame)
        start_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(start_frame, text="Başlangıç (SABİT):", 
                font=('Arial', 10, 'bold'), fg='green').pack(side=tk.LEFT, padx=5)
        
        tk.Label(start_frame, text="X:", font=('Arial', 9)).pack(side=tk.LEFT)
        self.start_x_var = tk.DoubleVar(value=75.0)
        tk.Entry(start_frame, textvariable=self.start_x_var, 
                width=8, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        tk.Label(start_frame, text="Y:", font=('Arial', 9)).pack(side=tk.LEFT, padx=(10,0))
        self.start_y_var = tk.DoubleVar(value=75.0)
        tk.Entry(start_frame, textvariable=self.start_y_var, 
                width=8, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        # Koordinat giriş alanı (scrollable)
        canvas_frame = tk.Frame(self.manual_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, height=300)
        scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # İlk alanları oluştur
        self._generate_entry_fields()
    
    def _create_random_tab(self):
        """Rastgele koordinat üretimi sekmesi"""
        # Nokta sayısı
        count_frame = tk.Frame(self.random_frame)
        count_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(count_frame, text="Nokta Sayısı:", 
                font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        
        self.random_count_var = tk.IntVar(value=7)
        tk.Spinbox(count_frame, from_=2, to=20, 
                  textvariable=self.random_count_var,
                  width=10, font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        
        # Çalışma alanı sınırları
        bounds_frame = tk.LabelFrame(self.random_frame, text="Çalışma Alanı Sınırları", 
                                     font=('Arial', 10, 'bold'))
        bounds_frame.pack(fill=tk.X, pady=10, padx=10)
        
        # X sınırları
        x_frame = tk.Frame(bounds_frame)
        x_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(x_frame, text="X Min:", font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        self.x_min_var = tk.DoubleVar(value=0.0)
        tk.Entry(x_frame, textvariable=self.x_min_var, 
                width=10, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        tk.Label(x_frame, text="X Max:", font=('Arial', 9)).pack(side=tk.LEFT, padx=(20,5))
        self.x_max_var = tk.DoubleVar(value=150.0)
        tk.Entry(x_frame, textvariable=self.x_max_var, 
                width=10, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        # Y sınırları
        y_frame = tk.Frame(bounds_frame)
        y_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(y_frame, text="Y Min:", font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        self.y_min_var = tk.DoubleVar(value=0.0)
        tk.Entry(y_frame, textvariable=self.y_min_var, 
                width=10, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        tk.Label(y_frame, text="Y Max:", font=('Arial', 9)).pack(side=tk.LEFT, padx=(20,5))
        self.y_max_var = tk.DoubleVar(value=150.0)
        tk.Entry(y_frame, textvariable=self.y_max_var, 
                width=10, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        # Başlangıç noktası
        start_frame = tk.Frame(self.random_frame)
        start_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(start_frame, text="Başlangıç (SABİT):", 
                font=('Arial', 10, 'bold'), fg='green').pack(side=tk.LEFT, padx=5)
        
        tk.Label(start_frame, text="X:", font=('Arial', 9)).pack(side=tk.LEFT)
        self.random_start_x_var = tk.DoubleVar(value=75.0)
        tk.Entry(start_frame, textvariable=self.random_start_x_var, 
                width=8, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        tk.Label(start_frame, text="Y:", font=('Arial', 9)).pack(side=tk.LEFT, padx=(10,0))
        self.random_start_y_var = tk.DoubleVar(value=75.0)
        tk.Entry(start_frame, textvariable=self.random_start_y_var, 
                width=8, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        
        # Üret butonu
        tk.Button(self.random_frame, text="🎲 Rastgele Koordinat Üret", 
                 command=self._generate_random_coordinates,
                 bg='#FF9800', fg='white', 
                 font=('Arial', 10, 'bold'),
                 height=2).pack(pady=20)
        
        # Sonuç gösterimi
        self.random_result_text = tk.Text(self.random_frame, height=10, 
                                         font=('Consolas', 9), state=tk.DISABLED)
        self.random_result_text.pack(fill=tk.BOTH, expand=True, pady=10)
    
    def _generate_entry_fields(self):
        """Koordinat giriş alanlarını oluştur"""
        # Eski alanları temizle
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        self.coordinate_entries = []
        n = self.point_count_var.get()
        
        # P1, P2, ... girişleri (P0 başlangıç, sabit)
        for i in range(1, n):
            frame = tk.Frame(self.scrollable_frame)
            frame.pack(fill=tk.X, pady=3)
            
            tk.Label(frame, text=f"P{i}:", font=('Arial', 9, 'bold'), 
                    width=5).pack(side=tk.LEFT, padx=5)
            
            tk.Label(frame, text="X:", font=('Arial', 9)).pack(side=tk.LEFT)
            x_entry = tk.Entry(frame, width=10, font=('Arial', 9))
            x_entry.pack(side=tk.LEFT, padx=2)
            x_entry.insert(0, "50")
            
            tk.Label(frame, text="Y:", font=('Arial', 9)).pack(side=tk.LEFT, padx=(10,0))
            y_entry = tk.Entry(frame, width=10, font=('Arial', 9))
            y_entry.pack(side=tk.LEFT, padx=2)
            y_entry.insert(0, "50")
            
            self.coordinate_entries.append((x_entry, y_entry))
    
    def _generate_random_coordinates(self):
        """Rastgele koordinatlar üret"""
        try:
            n = self.random_count_var.get()
            x_min = self.x_min_var.get()
            x_max = self.x_max_var.get()
            y_min = self.y_min_var.get()
            y_max = self.y_max_var.get()
            start_x = self.random_start_x_var.get()
            start_y = self.random_start_y_var.get()
            
            # Başlangıç
            coords = [(start_x, start_y)]
            
            # Rastgele noktalar
            for i in range(1, n):
                x = random.uniform(x_min, x_max)
                y = random.uniform(y_min, y_max)
                coords.append((round(x, 2), round(y, 2)))
            
            self.coordinates = coords
            
            # Sonucu göster
            self.random_result_text.config(state=tk.NORMAL)
            self.random_result_text.delete(1.0, tk.END)
            self.random_result_text.insert(tk.END, f"✓ {n} nokta üretildi:\n\n")
            
            for i, (x, y) in enumerate(coords):
                marker = " (BAŞLANGIÇ)" if i == 0 else ""
                self.random_result_text.insert(tk.END, f"P{i}: ({x:.2f}, {y:.2f}){marker}\n")
            
            self.random_result_text.config(state=tk.DISABLED)
            
            messagebox.showinfo("Başarılı", f"✓ {n} rastgele koordinat üretildi!")
            
        except Exception as e:
            messagebox.showerror("Hata", f"Rastgele üretim hatası:\n{str(e)}")
    
    def get_coordinates(self):
        """
        Girilen/üretilen koordinatları al
        
        Returns:
            list: [(x, y), ...] veya None
        """
        mode = self.mode_var.get()
        
        if mode == 'random':
            if not self.coordinates:
                messagebox.showwarning("Uyarı", "Önce 'Rastgele Üret' butonuna tıklayın!")
                return None
            return self.coordinates
        
        else:  # manuel
            try:
                # Başlangıç noktası
                start_x = self.start_x_var.get()
                start_y = self.start_y_var.get()
                coords = [(start_x, start_y)]
                
                # Diğer noktalar
                for x_entry, y_entry in self.coordinate_entries:
                    x = float(x_entry.get())
                    y = float(y_entry.get())
                    coords.append((x, y))
                
                return coords
                
            except ValueError:
                messagebox.showerror("Hata", "Geçersiz koordinat değeri!\nSayı girmelisiniz.")
                return None
    
    def pack(self, **kwargs):
        """Frame'i pack et"""
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        """Frame'i grid et"""
        self.frame.grid(**kwargs)