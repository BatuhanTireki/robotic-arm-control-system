"""
Ana Pencere
Tüm GUI bileşenlerini birleştirir
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sys
import os

# Modülleri import et
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.control_panel import ControlPanel
from gui.log_panel import LogPanel
from gui.visualization_panel import VisualizationPanel
from gui.live_monitor_panel import LiveMonitorPanel
from optimization.path_optimizer import PathOptimizer
from kinematics.inverse_kinematics import InverseKinematics
from communication.serial_manager import SerialManager
from communication.arduino_protocol import ArduinoProtocol
from models.robot_config import RobotConfig
from utils.validators import Validators
from utils.data_manager import DataManager


class MainWindow:
    """
    Ana uygulama penceresi
    """
    
    def __init__(self, root):
        """
        Args:
            root: tk.Tk instance
        """
        self.root = root
        self.root.title("🤖 Robotik Kol Kontrol Sistemi v2.0 - SA Path Optimization")
        self.root.geometry("1400x900")
        self.root.resizable(True, True)
        
        # Robot konfigürasyonu
        self.robot_config = RobotConfig()
        self.robot_config.L1 = 100.0
        self.robot_config.L2 = 150.0
        
        # Kinematik
        self.ik_solver = InverseKinematics(
            L1=self.robot_config.L1,
            L2=self.robot_config.L2
        )
        
        # İletişim
        self.serial_manager = SerialManager()
        self.arduino_protocol = ArduinoProtocol(self.serial_manager)
        
        # ✅ Veri yöneticisi
        self.data_manager = DataManager()
        
        # Optimizasyon sonuçları
        self.optimization_result = None
        self.servo_angles_list = []
        self.valid_coordinates = []
        self.skipped_points = []
        
        # Gripper durumu
        self.gripper_is_open = True
        self.gripper_angle_open = 90
        self.gripper_angle_closed = 180
        
        # ✅ Pick & Place modu
        self.pick_and_place_enabled = tk.BooleanVar(value=False)
        
        # ✅ Canlı izleme penceresi
        self.live_monitor_window = None
        
        # GUI bileşenlerini başlatmadan önce None olarak tanımla
        self.log_panel = None
        self.control_panel = None
        self.viz_panel = None
        self.port_combo = None
        self.connect_btn = None
        self.status_label = None
        self.port_var = None
        self.gripper_btn = None
        self.gripper_status_label = None
        
        # GUI oluştur
        self._create_menu()
        self._create_gui()
        
        # Pencere kapatma
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_menu(self):
        """Menü çubuğu oluştur"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # ============================================================
        # DOSYA MENÜSÜ
        # ============================================================
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="📁 Dosya", menu=file_menu)
        
        file_menu.add_command(label="💾 Projeyi Kaydet (JSON)", 
                             command=self._save_project_json,
                             accelerator="Ctrl+S")
        file_menu.add_command(label="📂 Proje Yükle (JSON)", 
                             command=self._load_project_json,
                             accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="📊 Koordinatları Kaydet (CSV)", 
                             command=self._save_coordinates_csv)
        file_menu.add_command(label="📥 Koordinatları Yükle (CSV)", 
                             command=self._load_coordinates_csv)
        file_menu.add_separator()
        file_menu.add_command(label="📄 Rapor Oluştur (TXT)", 
                             command=self._generate_report)
        file_menu.add_separator()
        file_menu.add_command(label="🗂️ Proje Klasörünü Aç", 
                             command=self._open_data_folder)
        file_menu.add_separator()
        file_menu.add_command(label="❌ Çıkış", 
                             command=self._on_closing,
                             accelerator="Alt+F4")
        
        # ============================================================
        # GÖRÜNÜM MENÜSÜ
        # ============================================================
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="👁️ Görünüm", menu=view_menu)
        
        view_menu.add_command(label="📊 Canlı İzleme Paneli", 
                             command=self._open_live_monitor)
        view_menu.add_separator()
        view_menu.add_command(label="🔄 Log'ları Temizle", 
                             command=self._clear_logs)
        
        # ============================================================
        # ROBOT MENÜSÜ
        # ============================================================
        robot_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="🤖 Robot", menu=robot_menu)
        
        robot_menu.add_checkbutton(label="✋ Pick & Place Modu", 
                                   variable=self.pick_and_place_enabled,
                                   command=self._toggle_pick_and_place)
        robot_menu.add_separator()
        robot_menu.add_command(label="⚙️ Pick & Place Ayarları", 
                              command=self._show_pick_and_place_settings)
        robot_menu.add_separator()
        robot_menu.add_command(label="🏠 Home Pozisyonuna Git", 
                              command=self._go_home)
        
        # ============================================================
        # YARDIM MENÜSÜ
        # ============================================================
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="❓ Yardım", menu=help_menu)
        
        help_menu.add_command(label="📖 Kullanım Kılavuzu", 
                             command=self._show_help)
        help_menu.add_command(label="ℹ️ Hakkında", 
                             command=self._show_about)
        
        # Klavye kısayolları
        self.root.bind('<Control-s>', lambda e: self._save_project_json())
        self.root.bind('<Control-o>', lambda e: self._load_project_json())
    
    def _create_gui(self):
        """GUI bileşenlerini oluştur"""
        # Başlık
        header = tk.Frame(self.root, bg='#2196F3', height=80)
        header.pack(fill=tk.X)
        
        tk.Label(header, text="🤖 ROBOTİK KOL KONTROL SİSTEMİ", 
                font=('Arial', 20, 'bold'), bg='#2196F3', fg='white').pack(pady=10)
        
        tk.Label(header, text="Simulated Annealing Path Optimization + Pick & Place", 
                font=('Arial', 12), bg='#2196F3', fg='white').pack()
        
        # Ana container
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # SOL PANEL - SCROLLABLE CANVAS İLE
        left_container = tk.Frame(main_container, width=620)
        left_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 5))
        left_container.pack_propagate(False)
        
        # Canvas + Scrollbar
        self.canvas = tk.Canvas(left_container, bg='#f5f5f5')
        scrollbar = tk.Scrollbar(left_container, orient="vertical", command=self.canvas.yview)
        
        # Scrollable frame
        self.scrollable_left_panel = tk.Frame(self.canvas, bg='#f5f5f5')
        self.scrollable_left_panel.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        # Canvas içine frame ekle
        self.canvas.create_window((0, 0), window=self.scrollable_left_panel, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas ve scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Mouse wheel binding
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        # SOL PANEL İÇERİĞİ
        self.control_panel = ControlPanel(self.scrollable_left_panel)
        self.control_panel.pack(fill=tk.BOTH, expand=True, pady=(0, 5), padx=5)
        
        self._create_arduino_panel(self.scrollable_left_panel)
        self._create_gripper_panel(self.scrollable_left_panel)
        self._create_pick_and_place_panel(self.scrollable_left_panel)  # ✅ YENİ
        self._create_action_buttons(self.scrollable_left_panel)
        
        self.log_panel = LogPanel(self.scrollable_left_panel)
        self.log_panel.pack(fill=tk.BOTH, expand=True, pady=(5, 0), padx=5)
        
        # SAĞ PANEL
        right_panel = tk.Frame(main_container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.viz_panel = VisualizationPanel(right_panel)
        self.viz_panel.pack(fill=tk.BOTH, expand=True)
    
    def _on_mousewheel(self, event):
        """Mouse wheel ile scroll"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def _create_arduino_panel(self, parent):
        """Arduino bağlantı ve port seçim paneli"""
        arduino_frame = tk.LabelFrame(parent, text="📡 Arduino Bağlantısı", 
                                    font=('Arial', 11, 'bold'), padx=10, pady=10)
        arduino_frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Port seçimi
        port_frame = tk.Frame(arduino_frame)
        port_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(port_frame, text="Port:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.port_var = tk.StringVar()
        self.port_combo = ttk.Combobox(port_frame, textvariable=self.port_var, 
                                       width=18, font=('Arial', 10), state='readonly')
        self.port_combo.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        tk.Button(port_frame, text="🔄", 
                 command=self._refresh_ports,
                 font=('Arial', 9, 'bold'),
                 width=3, bg='#FFC107').pack(side=tk.LEFT, padx=2)
        
        # Baud Rate
        baud_frame = tk.Frame(arduino_frame)
        baud_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(baud_frame, text="Baud Rate:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.baud_var = tk.StringVar(value='9600')
        baud_combo = ttk.Combobox(baud_frame, textvariable=self.baud_var,
                                  values=['9600', '19200', '38400', '57600', '115200'],
                                  width=10, font=('Arial', 10), state='readonly')
        baud_combo.pack(side=tk.LEFT, padx=5)
        
        # Bağlan butonu
        btn_frame = tk.Frame(arduino_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        
        self.connect_btn = tk.Button(btn_frame, text="🔌 BAĞLAN", 
                                     command=self._toggle_connection,
                                     bg='#4CAF50', fg='white', 
                                     font=('Arial', 11, 'bold'),
                                     height=2, relief=tk.RAISED, bd=3)
        self.connect_btn.pack(fill=tk.X)
        
        # Durum
        status_frame = tk.Frame(arduino_frame)
        status_frame.pack(fill=tk.X, pady=5)
        
        self.status_label = tk.Label(status_frame, text="● BAĞLI DEĞİL", 
                                     font=('Arial', 10, 'bold'), fg='red',
                                     bg='#ffebee', relief=tk.SUNKEN, bd=2)
        self.status_label.pack(fill=tk.X, ipady=5)
        
        self._refresh_ports()
    
    def _create_gripper_panel(self, parent):
        """Gripper kontrol paneli"""
        gripper_frame = tk.LabelFrame(parent, text="✋ Gripper Kontrolü", 
                                     font=('Arial', 11, 'bold'), padx=10, pady=10)
        gripper_frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Durum
        status_frame = tk.Frame(gripper_frame)
        status_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(status_frame, text="Durum:", 
                font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.gripper_status_label = tk.Label(status_frame, text="🔓 AÇIK", 
                                             font=('Arial', 11, 'bold'), 
                                             fg='green', bg='#e8f5e9',
                                             relief=tk.SUNKEN, bd=2, width=12)
        self.gripper_status_label.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        # Açı ayarları
        angle_frame = tk.LabelFrame(gripper_frame, text="Açı Ayarları", 
                                   font=('Arial', 9), padx=5, pady=5)
        angle_frame.pack(fill=tk.X, pady=5)
        
        # Açık
        open_frame = tk.Frame(angle_frame)
        open_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(open_frame, text="Açık:", 
                font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        self.gripper_open_var = tk.IntVar(value=self.gripper_angle_open)
        tk.Spinbox(open_frame, from_=0, to=180, 
                  textvariable=self.gripper_open_var,
                  width=8, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        tk.Label(open_frame, text="°", font=('Arial', 9)).pack(side=tk.LEFT)
        
        # Kapalı
        close_frame = tk.Frame(angle_frame)
        close_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(close_frame, text="Kapalı:", 
                font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        self.gripper_close_var = tk.IntVar(value=self.gripper_angle_closed)
        tk.Spinbox(close_frame, from_=0, to=180, 
                  textvariable=self.gripper_close_var,
                  width=8, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        tk.Label(close_frame, text="°", font=('Arial', 9)).pack(side=tk.LEFT)
        
        # Butonlar
        btn_frame = tk.Frame(gripper_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        
        self.gripper_btn = tk.Button(btn_frame, text="🔄 AÇ/KAPA", 
                                     command=self._toggle_gripper,
                                     bg='#FF9800', fg='white', 
                                     font=('Arial', 10, 'bold'),
                                     height=2, relief=tk.RAISED, bd=3)
        self.gripper_btn.pack(fill=tk.X, pady=2)
        
        manual_frame = tk.Frame(btn_frame)
        manual_frame.pack(fill=tk.X, pady=2)
        
        tk.Button(manual_frame, text="🔓 AÇ", 
                 command=lambda: self._set_gripper(True),
                 bg='#4CAF50', fg='white', 
                 font=('Arial', 9, 'bold')).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
        
        tk.Button(manual_frame, text="🔒 KAPAT", 
                 command=lambda: self._set_gripper(False),
                 bg='#f44336', fg='white', 
                 font=('Arial', 9, 'bold')).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=1)
    
    def _create_pick_and_place_panel(self, parent):
        """✅ YENİ: Pick & Place kontrol paneli"""
        pp_frame = tk.LabelFrame(parent, text="🎯 Pick & Place Modu", 
                                font=('Arial', 11, 'bold'), padx=10, pady=10)
        pp_frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Aktif/Pasif
        tk.Checkbutton(pp_frame, text="Pick & Place Modunu Etkinleştir", 
                      variable=self.pick_and_place_enabled,
                      font=('Arial', 10, 'bold'),
                      command=self._toggle_pick_and_place).pack(anchor=tk.W, pady=5)
        
        # Ayarlar
        settings_frame = tk.LabelFrame(pp_frame, text="Z Ekseni Ayarları (Servo2 Offset)", 
                                      font=('Arial', 9))
        settings_frame.pack(fill=tk.X, pady=5)
        
        # Z Yukarı
        z_up_frame = tk.Frame(settings_frame)
        z_up_frame.pack(fill=tk.X, pady=2, padx=5)
        
        tk.Label(z_up_frame, text="Yukarı:", font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        self.z_up_var = tk.IntVar(value=0)
        tk.Spinbox(z_up_frame, from_=-90, to=90, textvariable=self.z_up_var,
                  width=8, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        tk.Label(z_up_frame, text="° offset", font=('Arial', 9)).pack(side=tk.LEFT)
        
        # Z Aşağı
        z_down_frame = tk.Frame(settings_frame)
        z_down_frame.pack(fill=tk.X, pady=2, padx=5)
        
        tk.Label(z_down_frame, text="Aşağı:", font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        self.z_down_var = tk.IntVar(value=30)
        tk.Spinbox(z_down_frame, from_=-90, to=90, textvariable=self.z_down_var,
                  width=8, font=('Arial', 9)).pack(side=tk.LEFT, padx=2)
        tk.Label(z_down_frame, text="° offset", font=('Arial', 9)).pack(side=tk.LEFT)
        
        # Ayarları kaydet butonu
        tk.Button(pp_frame, text="💾 Ayarları Kaydet", 
                 command=self._save_pick_and_place_settings,
                 bg='#2196F3', fg='white', 
                 font=('Arial', 9, 'bold')).pack(fill=tk.X, pady=5)
        
        # Bilgi
        info_text = ("ℹ️ Pick & Place aktif olduğunda:\n"
                    "Her noktada gripper aç → in → kapat → çık\n"
                    "sekansı otomatik çalıştırılır.")
        tk.Label(pp_frame, text=info_text, font=('Arial', 8), 
                fg='#666', justify=tk.LEFT, wraplength=580).pack(pady=5)
    
    def _create_action_buttons(self, parent):
        """Aksiyon butonları"""
        btn_frame = tk.LabelFrame(parent, text="🎯 Yol Optimizasyonu Aksiyonları", 
                                 font=('Arial', 11, 'bold'), padx=10, pady=10)
        btn_frame.pack(fill=tk.X, pady=5, padx=5)
        
        tk.Button(btn_frame, text="🔧 Optimize Et (SA)", 
                 command=self._optimize_path,
                 bg='#4CAF50', fg='white', 
                 font=('Arial', 11, 'bold'), height=2).pack(fill=tk.X, pady=2)
        
        tk.Button(btn_frame, text="📊 Görselleştir", 
                 command=self._visualize_path,
                 bg='#2196F3', fg='white', 
                 font=('Arial', 11, 'bold'), height=2).pack(fill=tk.X, pady=2)
        
        tk.Button(btn_frame, text="📈 Yakınsama Grafiği", 
                 command=self._show_convergence,
                 bg='#9C27B0', fg='white', 
                 font=('Arial', 11, 'bold'), height=2).pack(fill=tk.X, pady=2)
        
        tk.Button(btn_frame, text="🚀 Robota Gönder", 
                 command=self._send_to_robot,
                 bg='#FF5722', fg='white', 
                 font=('Arial', 11, 'bold'), height=2).pack(fill=tk.X, pady=2)
    
    # ============================================================
    # MENÜ FONKSİYONLARI - DOSYA İŞLEMLERİ
    # ============================================================
    
    def _save_project_json(self):
        """Projeyi JSON olarak kaydet"""
        coordinates = self.control_panel.get_coordinates()
        
        if not coordinates:
            messagebox.showwarning("Uyarı", "Kaydedilecek koordinat yok!")
            return
        
        # Proje adı sor
        project_name = tk.simpledialog.askstring(
            "Proje Adı",
            "Proje adını girin:",
            initialvalue=f"project_{len(coordinates)}_points"
        )
        
        if not project_name:
            return
        
        result = self.data_manager.save_project_json(
            coordinates=coordinates,
            optimization_result=self.optimization_result,
            project_name=project_name
        )
        
        self._add_log_safe(result['message'], 
                          'SUCCESS' if result['success'] else 'ERROR')
        
        if result['success']:
            messagebox.showinfo("Başarılı", result['message'])
    
    def _load_project_json(self):
        """JSON projesini yükle"""
        filepath = filedialog.askopenfilename(
            title="Proje Yükle",
            initialdir=os.path.join(self.data_manager.data_folder, "projects"),
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        result = self.data_manager.load_project_json(filepath)
        
        self._add_log_safe(result['message'], 
                          'SUCCESS' if result['success'] else 'ERROR')
        
        if result['success']:
            # Koordinatları panele yükle
            self.control_panel.clear_coordinates()
            for x, y in result['coordinates']:
                self.control_panel.add_coordinate(x, y)
            
            # Optimizasyon sonucu varsa yükle
            if result['optimization']:
                self.optimization_result = result['optimization']
                self._calculate_inverse_kinematics()
            
            messagebox.showinfo("Başarılı", 
                              f"✓ {len(result['coordinates'])} nokta yüklendi")
    
    def _save_coordinates_csv(self):
        """Koordinatları CSV'ye kaydet"""
        coordinates = self.control_panel.get_coordinates()
        
        if not coordinates:
            messagebox.showwarning("Uyarı", "Kaydedilecek koordinat yok!")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="CSV Kaydet",
            initialdir=os.path.join(self.data_manager.data_folder, "projects"),
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        result = self.data_manager.save_coordinates_csv(
            coordinates=coordinates,
            filename=os.path.basename(filepath)
        )
        
        self._add_log_safe(result['message'], 
                          'SUCCESS' if result['success'] else 'ERROR')
        
        if result['success']:
            messagebox.showinfo("Başarılı", result['message'])
    
    def _load_coordinates_csv(self):
        """CSV'den koordinat yükle"""
        filepath = filedialog.askopenfilename(
            title="CSV Yükle",
            initialdir=os.path.join(self.data_manager.data_folder, "projects"),
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if not filepath:
            return
        
        result = self.data_manager.load_coordinates_csv(filepath)
        
        self._add_log_safe(result['message'], 
                          'SUCCESS' if result['success'] else 'ERROR')
        
        if result['success']:
            self.control_panel.clear_coordinates()
            for x, y in result['coordinates']:
                self.control_panel.add_coordinate(x, y)
            
            messagebox.showinfo("Başarılı", result['message'])
    
    def _generate_report(self):
        """Detaylı rapor oluştur"""
        if not self.optimization_result or not self.servo_angles_list:
            messagebox.showwarning("Uyarı", 
                                 "Rapor oluşturmak için önce optimizasyon yapmalısınız!")
            return
        
        coordinates = self.control_panel.get_coordinates()
        
        result = self.data_manager.generate_report_txt(
            coordinates=coordinates,
            optimization_result=self.optimization_result,
            servo_angles=self.servo_angles_list
        )
        
        self._add_log_safe(result['message'], 
                          'SUCCESS' if result['success'] else 'ERROR')
        
        if result['success']:
            response = messagebox.askyesno(
                "Rapor Oluşturuldu",
                f"✓ Rapor kaydedildi:\n{result['filepath']}\n\n"
                "Dosyayı açmak ister misiniz?"
            )
            
            if response:
                os.startfile(result['filepath'])
    
    def _open_data_folder(self):
        """Veri klasörünü aç"""
        folder_path = os.path.abspath(self.data_manager.data_folder)
        
        if os.path.exists(folder_path):
            os.startfile(folder_path)
        else:
            messagebox.showwarning("Uyarı", "Veri klasörü bulunamadı!")
    
    # ============================================================
    # MENÜ FONKSİYONLARI - GÖRÜNÜM
    # ============================================================
    
    def _open_live_monitor(self):
        """✅ Canlı izleme penceresini aç"""
        if self.live_monitor_window is not None:
            try:
                self.live_monitor_window.lift()
                return
            except:
                pass
        
        # Yeni pencere oluştur
        self.live_monitor_window = tk.Toplevel(self.root)
        self.live_monitor_window.title("📊 Canlı İzleme Paneli")
        self.live_monitor_window.geometry("1000x800")
        
        # Panel oluştur
        self.live_monitor_panel = LiveMonitorPanel(self.live_monitor_window)
        self.live_monitor_panel.pack(fill=tk.BOTH, expand=True)
        
        # Pencere kapatıldığında
        def on_close():
            self.live_monitor_window.destroy()
            self.live_monitor_window = None
        
        self.live_monitor_window.protocol("WM_DELETE_WINDOW", on_close)
        
        self._add_log_safe("✓ Canlı izleme paneli açıldı", 'SUCCESS')
    
    def _clear_logs(self):
        """Log'ları temizle"""
        if self.log_panel:
            self.log_panel.clear()
            self._add_log_safe("✓ Log'lar temizlendi", 'INFO')
    
    # ============================================================
    # MENÜ FONKSİYONLARI - ROBOT
    # ============================================================
    
    def _toggle_pick_and_place(self):
        """Pick & Place modunu aç/kapa"""
        if self.pick_and_place_enabled.get():
            self._add_log_safe("✓ Pick & Place modu etkinleştirildi", 'SUCCESS')
        else:
            self._add_log_safe("✓ Pick & Place modu devre dışı", 'INFO')
    
    def _save_pick_and_place_settings(self):
        """Pick & Place ayarlarını kaydet"""
        z_up = self.z_up_var.get()
        z_down = self.z_down_var.get()
        gripper_open = self.gripper_open_var.get()
        gripper_close = self.gripper_close_var.get()
        
        self.arduino_protocol.set_pick_and_place_params(
            z_up=z_up,
            z_down=z_down,
            gripper_open=gripper_open,
            gripper_close=gripper_close
        )
        
        self._add_log_safe(
            f"✓ Pick & Place ayarları kaydedildi: "
            f"Z_up={z_up}°, Z_down={z_down}°, "
            f"Gripper: {gripper_open}°-{gripper_close}°",
            'SUCCESS'
        )
        
        messagebox.showinfo("Başarılı", "✓ Ayarlar kaydedildi!")
    
    def _show_pick_and_place_settings(self):
        """Pick & Place ayarları dialogu"""
        dialog = tk.Toplevel(self.root)
        dialog.title("⚙️ Pick & Place Ayarları")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        
        # ... (ayarlar dialogu detayları)
        # Şimdilik basit bir bilgi
        tk.Label(dialog, text="Pick & Place Ayarları\n\n"
                "Sol paneldeki ayarları kullanın.",
                font=('Arial', 12)).pack(pady=20)
        
        tk.Button(dialog, text="Kapat", command=dialog.destroy,
                 bg='#f44336', fg='white', font=('Arial', 10, 'bold')).pack(pady=10)
    
    def _go_home(self):
        """Robot'u home pozisyonuna götür"""
        if not self.serial_manager.is_connected:
            messagebox.showwarning("Uyarı", "Arduino bağlı değil!")
            return
        
        result = self.arduino_protocol.send_servo_angles(90, 90, 90)
        
        if result['success']:
            self._add_log_safe("✓ Robot home pozisyonuna gitti (90,90,90)", 'SUCCESS')
            
            # Canlı izleme paneli açıksa güncelle
            if self.live_monitor_window and hasattr(self, 'live_monitor_panel'):
                self.live_monitor_panel.update_angles(90, 90, 90)
        else:
            self._add_log_safe(f"❌ Home pozisyonu hatası: {result['message']}", 'ERROR')
    
    # ============================================================
    # MENÜ FONKSİYONLARI - YARDIM
    # ============================================================
    
    def _show_help(self):
        """Kullanım kılavuzunu göster"""
        help_text = """
🤖 ROBOTİK KOL KONTROL SİSTEMİ - KULLANIM KILAVUZU

1️⃣ BAŞLANGIÇ:
   • Arduino'yu bağlayın ve doğru portu seçin
   • "Bağlan" butonuna tıklayın

2️⃣ KOORDİNATLAR:
   • Manuel girin veya "Rastgele Oluştur"
   • CSV'den yükleyebilirsiniz

3️⃣ OPTİMİZASYON:
   • "Optimize Et" ile en kısa yolu bulun
   • "Görselleştir" ile yolu görüntüleyin

4️⃣ ROBOT KONTROLÜ:
   • "Robota Gönder" ile komutu iletin
   • Pick & Place modunu aktifleştirebilirsiniz

5️⃣ VERİ YÖNETİMİ:
   • Dosya menüsünden kaydet/yükle
   • Rapor oluşturun

6️⃣ CANLI İZLEME:
   • Görünüm → Canlı İzleme Paneli
   • Gerçek zamanlı grafik ve durum
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("📖 Kullanım Kılavuzu")
        help_window.geometry("600x500")
        
        text_widget = tk.Text(help_window, wrap=tk.WORD, font=('Courier', 10))
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_widget.insert('1.0', help_text)
        text_widget.config(state=tk.DISABLED)
        
        tk.Button(help_window, text="Kapat", command=help_window.destroy,
                 bg='#2196F3', fg='white', font=('Arial', 10, 'bold')).pack(pady=10)
    
    def _show_about(self):
        """Hakkında dialogu"""
        about_text = """
🤖 ROBOTİK KOL KONTROL SİSTEMİ
Version 2.0

Simulated Annealing Path Optimization
2-DOF Robot Arm Control with Pick & Place

Özellikler:
✅ Simulated Annealing optimizasyonu
✅ Ters kinematik hesaplama
✅ PCA9685 PWM sürücü desteği
✅ Pick & Place modu
✅ Canlı izleme ve raporlama
✅ JSON/CSV veri yönetimi

© 2025 - Bitirme Projesi
        """
        
        messagebox.showinfo("ℹ️ Hakkında", about_text)
    
    # ============================================================
    # MEVCUT FONKSİYONLAR (Önceki koddan devam)
    # ============================================================
    
    def _add_log_safe(self, message, level='INFO'):
        """Log ekleme - güvenli"""
        if self.log_panel is not None:
            self.log_panel.add_log(message, level)
        else:
            print(f"[{level}] {message}")
    
    def _refresh_ports(self):
        """Seri portları tara"""
        ports = self.serial_manager.list_available_ports()
        port_names = [port[0] for port in ports]
        
        if self.port_combo is not None:
            self.port_combo['values'] = port_names
            
            if port_names:
                self.port_combo.current(0)
                self._add_log_safe(f"✓ {len(port_names)} port bulundu", 'INFO')
            else:
                self._add_log_safe("⚠ Seri port bulunamadı!", 'WARNING')
    
    def _toggle_connection(self):
        """Bağlantıyı aç/kapat"""
        if self.serial_manager.is_connected:
            result = self.serial_manager.disconnect()
            if result['success']:
                if self.connect_btn:
                    self.connect_btn.config(text="🔌 BAĞLAN", bg='#4CAF50')
                if self.status_label:
                    self.status_label.config(text="● BAĞLI DEĞİL", fg='red', bg='#ffebee')
                self._add_log_safe(result['message'], 'INFO')
        else:
            port = self.port_var.get()
            if not port:
                messagebox.showwarning("Uyarı", "Lütfen bir port seçin!")
                return
            
            try:
                baudrate = int(self.baud_var.get())
            except:
                baudrate = 9600
            
            result = self.serial_manager.connect(port, baudrate=baudrate)
            
            if result['success']:
                if self.connect_btn:
                    self.connect_btn.config(text="🔌 BAĞLANTIYI KES", bg='#f44336')
                if self.status_label:
                    self.status_label.config(text="● BAĞLI", fg='green', bg='#e8f5e9')
                self._add_log_safe(result['message'], 'SUCCESS')
                
                import time
                time.sleep(2)
                test_result = self.arduino_protocol.test_connection()
                self._add_log_safe(test_result['message'], 
                                  'SUCCESS' if test_result['success'] else 'WARNING')
            else:
                self._add_log_safe(result['message'], 'ERROR')
                messagebox.showerror("Bağlantı Hatası", result['message'])
    
    def _toggle_gripper(self):
        """Gripper durumunu değiştir"""
        if not self.serial_manager.is_connected:
            messagebox.showwarning("Uyarı", "Arduino bağlı değil!")
            return
        
        self.gripper_is_open = not self.gripper_is_open
        self._set_gripper(self.gripper_is_open)
    
    def _set_gripper(self, open_state):
        """Gripper'ı belirli duruma getir"""
        if not self.serial_manager.is_connected:
            messagebox.showwarning("Uyarı", "Arduino bağlı değil!")
            return
        
        self.gripper_angle_open = self.gripper_open_var.get()
        self.gripper_angle_closed = self.gripper_close_var.get()
        
        target_angle = self.gripper_angle_open if open_state else self.gripper_angle_closed
        
        if hasattr(self, 'servo_angles_list') and self.servo_angles_list:
            last_angles = self.servo_angles_list[-1]
            command = f"{last_angles[0]:.0f},{last_angles[1]:.0f},{target_angle:.0f}\n"
        else:
            command = f"90,90,{target_angle:.0f}\n"
        
        self._add_log_safe(f"🤖 Gripper komutu: {command.strip()}", 'INFO')
        
        try:
            self.serial_manager.serial_port.write(command.encode())
            self.serial_manager.serial_port.flush()
            
            import time
            time.sleep(0.5)
            
            self.gripper_is_open = open_state
            
            if self.gripper_status_label:
                if open_state:
                    self.gripper_status_label.config(text="🔓 AÇIK", fg='green', bg='#e8f5e9')
                    status_text = "açıldı"
                else:
                    self.gripper_status_label.config(text="🔒 KAPALI", fg='red', bg='#ffebee')
                    status_text = "kapandı"
            
            self._add_log_safe(f"✓ Gripper {status_text} ({target_angle}°)", 'SUCCESS')
            
        except Exception as e:
            self._add_log_safe(f"❌ Gripper hatası: {str(e)}", 'ERROR')
    
    def _optimize_path(self):
        """Yol optimizasyonu - LİMİT KONTROLÜ İLE"""
        coordinates = self.control_panel.get_coordinates()
        
        if not coordinates:
            return
        
        # Limit kontrolü
        self._add_log_safe("🔍 Koordinatlar limit kontrolünden geçiriliyor...", 'INFO')
        
        valid_coords = []
        invalid_coords = []
        
        for i, (x, y) in enumerate(coordinates):
            ik_result = self.ik_solver.solve(x, y)
            
            if ik_result['success']:
                valid_coords.append((x, y))
                self._add_log_safe(
                    f"✓ P{i+1}: ({x:.1f}, {y:.1f}) - GEÇERLİ",
                    'SUCCESS'
                )
            else:
                invalid_coords.append((i+1, x, y, ik_result['message']))
                self._add_log_safe(
                    f"✗ P{i+1}: ({x:.1f}, {y:.1f}) - GEÇERSİZ: {ik_result['message']}",
                    'WARNING'
                )
        
        self._add_log_safe("="*50, 'INFO')
        self._add_log_safe(f"Toplam nokta: {len(coordinates)}", 'INFO')
        self._add_log_safe(f"✓ Geçerli: {len(valid_coords)}", 'SUCCESS')
        self._add_log_safe(f"✗ Geçersiz: {len(invalid_coords)}", 'WARNING')
        self._add_log_safe("="*50, 'INFO')
        
        if invalid_coords:
            response = messagebox.askyesno(
                "Geçersiz Noktalar Tespit Edildi",
                f"{len(invalid_coords)} nokta robot limitlerinin dışında!\n\n"
                f"Geçersiz noktalar:\n" + 
                "\n".join([f"• P{idx}: ({x:.1f}, {y:.1f})" for idx, x, y, _ in invalid_coords[:5]]) +
                (f"\n... ve {len(invalid_coords)-5} tane daha" if len(invalid_coords) > 5 else "") +
                "\n\nSadece geçerli noktalarla devam edilsin mi?"
            )
            
            if not response:
                self._add_log_safe("❌ Kullanıcı işlemi iptal etti", 'INFO')
                return
        
        if len(valid_coords) < 2:
            messagebox.showerror(
                "Yetersiz Nokta",
                f"En az 2 geçerli nokta gerekli!\n\n"
                f"Mevcut geçerli nokta: {len(valid_coords)}"
            )
            self._add_log_safe("❌ Yetersiz geçerli nokta", 'ERROR')
            return
        
        self._add_log_safe(f"🔧 Optimizasyon başlatılıyor... ({len(valid_coords)} geçerli nokta)", 'INFO')
        
        try:
            optimizer = PathOptimizer(
                coordinates=valid_coords,
                sa_params={
                    'T0': 100,
                    'alpha': 0.95,
                    'T_min': 0.01,
                    'iterations_per_temp': 50 * len(valid_coords)
                }
            )
            
            self.optimization_result = optimizer.optimize(verbose=True)
            
            self._add_log_safe("="*50, 'INFO')
            self._add_log_safe(f"✓ Optimizasyon tamamlandı!", 'SUCCESS')
            self._add_log_safe(f"Optimal Sıralama: {self.optimization_result['tour']}", 'INFO')
            self._add_log_safe(f"Toplam Mesafe: {self.optimization_result['cost']:.2f} mm", 'SUCCESS')
            self._add_log_safe(f"Süre: {self.optimization_result['execution_time']:.3f} saniye", 'INFO')
            self._add_log_safe("="*50, 'INFO')
            
            self._calculate_inverse_kinematics()
            
            info_msg = f"✓ Optimizasyon tamamlandı!\n\n"
            info_msg += f"Geçerli nokta: {len(valid_coords)}\n"
            if invalid_coords:
                info_msg += f"Atlanan nokta: {len(invalid_coords)}\n\n"
            info_msg += f"Toplam Mesafe: {self.optimization_result['cost']:.2f} mm\n"
            info_msg += f"Süre: {self.optimization_result['execution_time']:.3f} saniye"
            
            messagebox.showinfo("Başarılı", info_msg)
            
        except Exception as e:
            self._add_log_safe(f"❌ Optimizasyon hatası: {str(e)}", 'ERROR')
            messagebox.showerror("Hata", f"Optimizasyon hatası:\n{str(e)}")
    
    def _calculate_inverse_kinematics(self):
        """Optimum yol için ters kinematik hesapla"""
        if not self.optimization_result:
            return
        
        self._add_log_safe("🔧 Ters kinematik hesaplanıyor...", 'INFO')
        
        self.servo_angles_list = []
        coordinates = self.optimization_result['coordinates']
        
        gripper_angle = self.gripper_angle_open if self.gripper_is_open else self.gripper_angle_closed
        
        for i, (x, y) in enumerate(coordinates):
            ik_result = self.ik_solver.solve(x, y)
            
            if ik_result['success']:
                servo1 = ik_result['servo1']
                servo2 = ik_result['servo2']
                servo3 = gripper_angle
                
                self.servo_angles_list.append((servo1, servo2, servo3))
                
                self._add_log_safe(
                    f"P{self.optimization_result['tour'][i]}: ({x:.1f}, {y:.1f}) → "
                    f"S1={servo1:.1f}° S2={servo2:.1f}° S3={servo3:.0f}°",
                    'INFO'
                )
            else:
                self._add_log_safe(
                    f"⚠ P{self.optimization_result['tour'][i]}: Beklenmeyen IK hatası",
                    'WARNING'
                )
        
        self._add_log_safe(f"✓ {len(self.servo_angles_list)} nokta için servo açıları hesaplandı", 'SUCCESS')
    
    def _visualize_path(self):
        """Yolu görselleştir"""
        if not self.optimization_result:
            messagebox.showwarning("Uyarı", "Önce optimizasyon yapmalısınız!")
            return
        
        try:
            self.viz_panel.plot_path(
                coordinates=self.optimization_result['coordinates'],
                tour=self.optimization_result['tour'],
                distances=self.optimization_result['distances'],
                total_cost=self.optimization_result['cost']
            )
            
            self._add_log_safe("✓ Yol görselleştirildi", 'SUCCESS')
            
        except Exception as e:
            self._add_log_safe(f"❌ Görselleştirme hatası: {str(e)}", 'ERROR')
    
    def _show_convergence(self):
        """Yakınsama grafiği"""
        if not self.optimization_result:
            messagebox.showwarning("Uyarı", "Önce optimizasyon yapmalısınız!")
            return
        
        try:
            stats = self.optimization_result['sa_statistics']
            
            self.viz_panel.plot_convergence(
                temperature_history=stats['temperature_history'],
                cost_history=stats['cost_history']
            )
            
            self._add_log_safe("✓ Yakınsama grafiği gösterildi", 'SUCCESS')
            
        except Exception as e:
            self._add_log_safe(f"❌ Grafik hatası: {str(e)}", 'ERROR')
    
    def _send_to_robot(self):
        """✅ Servo komutlarını robota gönder (Pick & Place destekli)"""
        if not self.serial_manager.is_connected:
            messagebox.showwarning("Uyarı", "Arduino bağlı değil!")
            return
        
        if not self.servo_angles_list:
            messagebox.showwarning("Uyarı", "Önce optimizasyon yapmalısınız!")
            return
        
        # Pick & Place modu kontrolü
        pp_mode = self.pick_and_place_enabled.get()
        mode_text = "Pick & Place" if pp_mode else "Normal"
        
        response = messagebox.askyesno(
            "Robota Gönder",
            f"{len(self.servo_angles_list)} adımlık yol robota gönderilecek.\n"
            f"Mod: {mode_text}\n\n"
            "Devam etmek istiyor musunuz?"
        )
        
        if not response:
            return
        
        self._add_log_safe("="*50, 'INFO')
        self._add_log_safe(f"🚀 Komutlar robota gönderiliyor ({mode_text} mod)...", 'INFO')
        
        def progress_callback(step, total, success, message):
            """İlerleme callback"""
            status = "✓" if success else "❌"
            self._add_log_safe(f"{status} Adım {step}/{total}: {message}", 
                              'SUCCESS' if success else 'ERROR')
            self.root.update()
            
            # Canlı izleme paneli güncellemesi
            if success and self.live_monitor_window and hasattr(self, 'live_monitor_panel'):
                if step <= len(self.servo_angles_list):
                    angles = self.servo_angles_list[step-1]
                    self.live_monitor_panel.update_angles(*angles)
        
        # ✅ Pick & Place ayarlarını güncelle
        if pp_mode:
            self._save_pick_and_place_settings()
        
        # Gönder
        result = self.arduino_protocol.send_movement_sequence(
            self.servo_angles_list,
            delay_between_moves=2.0,
            callback=progress_callback,
            pick_and_place=pp_mode  # ✅ YENİ PARAMETRE
        )
        
        self._add_log_safe("="*50, 'INFO')
        
        if result['success']:
            self._add_log_safe(
                f"✓ Tüm komutlar gönderildi! ({result['completed_steps']}/{result['total_steps']})",
                'SUCCESS'
            )
            messagebox.showinfo("Başarılı", 
                              f"✓ Robot hareketi tamamlandı!\n\n"
                              f"Başarılı: {result['completed_steps']}\n"
                              f"Başarısız: {result['failed_steps']}\n"
                              f"Mod: {mode_text}")
        else:
            self._add_log_safe(
                f"⚠ Bazı komutlar gönderilemedi! "
                f"Başarılı: {result['completed_steps']}, Başarısız: {result['failed_steps']}",
                'WARNING'
            )
    
    def _on_closing(self):
        """Pencere kapatılırken"""
        if self.serial_manager.is_connected:
            response = messagebox.askyesno(
                "Çıkış",
                "Seri port bağlantısı açık!\n\nYine de çıkmak istiyor musunuz?"
            )
            if response:
                self.serial_manager.disconnect()
                self.root.destroy()
        else:
            self.root.destroy()