"""
Canlı İzleme Paneli
Robot'un gerçek zamanlı durumunu gösterir
"""

import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import numpy as np
from collections import deque
import time


class LiveMonitorPanel(tk.Frame):
    """
    Canlı izleme ve grafik paneli
    """
    
    def __init__(self, parent):
        """
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        
        # Veri depoları (son 100 veri)
        self.time_data = deque(maxlen=100)
        self.servo1_data = deque(maxlen=100)
        self.servo2_data = deque(maxlen=100)
        self.servo3_data = deque(maxlen=100)
        self.speed_data = deque(maxlen=100)
        
        self.start_time = time.time()
        self.last_update = time.time()
        self.current_angles = [90, 90, 90]  # Mevcut açılar
        
        # Matplotlib figure (2x2 grid)
        self.figure = Figure(figsize=(10, 8), dpi=100)
        
        # 4 subplot oluştur
        self.ax_position = self.figure.add_subplot(221)    # Robot pozisyonu
        self.ax_servo = self.figure.add_subplot(222)       # Servo açıları
        self.ax_speed = self.figure.add_subplot(223)       # Hız
        self.ax_status = self.figure.add_subplot(224)      # Durum bilgisi
        
        # Canvas
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # İlk çizimleri yap
        self._setup_plots()
        
        # Animasyon (her 200ms'de güncelle)
        self.animation = FuncAnimation(
            self.figure, 
            self._update_plots, 
            interval=200,  # 200ms = 5 FPS
            blit=False
        )
    
    def _setup_plots(self):
        """Grafiklerin ilk kurulumu"""
        # 1. Robot Pozisyonu (2D)
        self.ax_position.set_xlim(-300, 300)
        self.ax_position.set_ylim(-50, 300)
        self.ax_position.set_xlabel('X (mm)', fontweight='bold')
        self.ax_position.set_ylabel('Y (mm)', fontweight='bold')
        self.ax_position.set_title('🤖 Robot Pozisyonu (Canlı)', fontweight='bold')
        self.ax_position.grid(True, alpha=0.3)
        self.ax_position.set_aspect('equal')
        
        # Robot kol çizgisi
        self.robot_line, = self.ax_position.plot([], [], 'b-', linewidth=3, marker='o', 
                                                 markersize=8, label='Robot Kol')
        self.end_effector, = self.ax_position.plot([], [], 'ro', markersize=12, 
                                                   label='End Effector')
        self.ax_position.legend(loc='upper right')
        
        # 2. Servo Açıları (Zamana Göre)
        self.ax_servo.set_xlim(0, 60)  # Son 60 saniye
        self.ax_servo.set_ylim(0, 180)
        self.ax_servo.set_xlabel('Zaman (s)', fontweight='bold')
        self.ax_servo.set_ylabel('Açı (°)', fontweight='bold')
        self.ax_servo.set_title('📐 Servo Açıları (Zamana Göre)', fontweight='bold')
        self.ax_servo.grid(True, alpha=0.3)
        
        self.line_s1, = self.ax_servo.plot([], [], 'r-', linewidth=2, label='Servo 1 (Shoulder)')
        self.line_s2, = self.ax_servo.plot([], [], 'g-', linewidth=2, label='Servo 2 (Elbow)')
        self.line_s3, = self.ax_servo.plot([], [], 'b-', linewidth=2, label='Servo 3 (Gripper)')
        self.ax_servo.legend(loc='upper right')
        
        # 3. Hız Grafiği
        self.ax_speed.set_xlim(0, 60)
        self.ax_speed.set_ylim(0, 10)
        self.ax_speed.set_xlabel('Zaman (s)', fontweight='bold')
        self.ax_speed.set_ylabel('Hız (°/s)', fontweight='bold')
        self.ax_speed.set_title('⚡ Hareket Hızı', fontweight='bold')
        self.ax_speed.grid(True, alpha=0.3)
        
        self.line_speed, = self.ax_speed.plot([], [], 'purple', linewidth=2)
        
        # 4. Durum Bilgisi (Metin)
        self.ax_status.axis('off')
        self.status_text = self.ax_status.text(
            0.1, 0.9, '', 
            fontsize=11, 
            verticalalignment='top',
            family='monospace'
        )
        
        self.figure.tight_layout()
    
    def _update_plots(self, frame):
        """Grafikleri güncelle (animasyon callback)"""
        current_time = time.time() - self.start_time
        
        # Veri ekle
        self.time_data.append(current_time)
        self.servo1_data.append(self.current_angles[0])
        self.servo2_data.append(self.current_angles[1])
        self.servo3_data.append(self.current_angles[2])
        
        # Hız hesapla (son 2 veri noktası arası)
        speed = 0
        if len(self.time_data) >= 2:
            dt = self.time_data[-1] - self.time_data[-2]
            if dt > 0:
                d_angle = abs(self.servo1_data[-1] - self.servo1_data[-2])
                speed = d_angle / dt
        self.speed_data.append(speed)
        
        # 1. Robot pozisyonu güncelle
        self._update_robot_position()
        
        # 2. Servo açıları güncelle
        time_array = np.array(self.time_data)
        self.line_s1.set_data(time_array, np.array(self.servo1_data))
        self.line_s2.set_data(time_array, np.array(self.servo2_data))
        self.line_s3.set_data(time_array, np.array(self.servo3_data))
        
        # X eksenini kaydır
        if len(time_array) > 0:
            max_time = max(time_array[-1], 60)
            self.ax_servo.set_xlim(max(0, max_time - 60), max_time)
        
        # 3. Hız grafiği güncelle
        self.line_speed.set_data(time_array, np.array(self.speed_data))
        if len(time_array) > 0:
            max_time = max(time_array[-1], 60)
            self.ax_speed.set_xlim(max(0, max_time - 60), max_time)
            
            # Y ekseni dinamik
            if len(self.speed_data) > 0:
                max_speed = max(self.speed_data)
                self.ax_speed.set_ylim(0, max(10, max_speed * 1.2))
        
        # 4. Durum bilgisi güncelle
        self._update_status_text()
        
        return (self.robot_line, self.end_effector, self.line_s1, 
                self.line_s2, self.line_s3, self.line_speed, self.status_text)
    
    def _update_robot_position(self):
        """Robot kolunun 2D pozisyonunu çiz"""
        # Basit 2-link robot kinematiği
        L1 = 100  # mm
        L2 = 150  # mm
        
        theta1 = np.radians(self.current_angles[0])
        theta2 = np.radians(self.current_angles[1])
        
        # Joint pozisyonları
        x0, y0 = 0, 0  # Base
        x1 = L1 * np.cos(theta1)
        y1 = L1 * np.sin(theta1)
        x2 = x1 + L2 * np.cos(theta1 + theta2)
        y2 = y1 + L2 * np.sin(theta1 + theta2)
        
        # Robot kolunu çiz
        self.robot_line.set_data([x0, x1, x2], [y0, y1, y2])
        self.end_effector.set_data([x2], [y2])
    
    def _update_status_text(self):
        """Durum bilgisi metnini güncelle"""
        status = f"""
╔════════════════════════════════╗
║      ROBOT DURUM BİLGİSİ      ║
╠════════════════════════════════╣
║ Servo 1:  {self.current_angles[0]:6.1f}°        ║
║ Servo 2:  {self.current_angles[1]:6.1f}°        ║
║ Servo 3:  {self.current_angles[2]:6.1f}°        ║
╠════════════════════════════════╣
║ Hız:      {self.speed_data[-1] if self.speed_data else 0:6.1f}°/s      ║
║ Çalışma:  {self.time_data[-1] if self.time_data else 0:6.1f}s         ║
╚════════════════════════════════╝
        """
        self.status_text.set_text(status)
    
    def update_angles(self, servo1, servo2, servo3):
        """
        Servo açılarını güncelle (dışarıdan çağrılacak)
        
        Args:
            servo1, servo2, servo3: float - Servo açıları
        """
        self.current_angles = [servo1, servo2, servo3]
    
    def reset(self):
        """Verileri sıfırla"""
        self.time_data.clear()
        self.servo1_data.clear()
        self.servo2_data.clear()
        self.servo3_data.clear()
        self.speed_data.clear()
        self.start_time = time.time()