"""
Görselleştirme Paneli
Matplotlib ile grafik çizimi
"""

import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np


class VisualizationPanel(tk.Frame):
    """
    Yol ve yakınsama grafiği görselleştirme paneli
    """
    
    def __init__(self, parent):
        """
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        
        # Matplotlib figure
        self.figure = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, self)
        
        # Toolbar
        toolbar = NavigationToolbar2Tk(self.canvas, self)
        toolbar.update()
        
        # Pack
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Başlangıç mesajı
        self._show_welcome_message()
    
    def _show_welcome_message(self):
        """Başlangıç hoş geldin mesajı"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        ax.text(0.5, 0.5, 
                '📊 GÖRSELLEŞTİRME PANELİ\n\n'
                '1. Koordinatları girin\n'
                '2. "Optimize Et" butonuna tıklayın\n'
                '3. "Görselleştir" ile yolu görüntüleyin',
                ha='center', va='center',
                fontsize=14, color='#666',
                bbox=dict(boxstyle='round', facecolor='#f0f0f0', alpha=0.8))
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        self.canvas.draw()
    
    def plot_path(self, coordinates, tour, distances, total_cost):
        """
        Optimal yolu görselleştir (MESAFELER İLE)
        
        Args:
            coordinates: list of (x, y) tuples - Optimize edilmiş sıradaki koordinatlar
            tour: list of int - Nokta indeksleri
            distances: list of float - Ardışık noktalar arası mesafeler
            total_cost: float - Toplam yol uzunluğu
        """
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        # Koordinatları numpy array'e çevir
        coords = np.array(coordinates)
        x_coords = coords[:, 0]
        y_coords = coords[:, 1]
        
        # Yolu çiz (kapalı döngü)
        x_path = np.append(x_coords, x_coords[0])
        y_path = np.append(y_coords, y_coords[0])
        
        # Ana yol çizgisi
        ax.plot(x_path, y_path, 'b-', linewidth=2, alpha=0.6, 
                label=f'Optimal Yol (Toplam: {total_cost:.1f} mm)', zorder=1)
        
        # ✅ MESAFELERI ÇIZGILER ÜZERINE YAZ
        for i in range(len(coordinates)):
            x1, y1 = coordinates[i]
            x2, y2 = coordinates[(i + 1) % len(coordinates)]  # Döngü için mod
            
            # Çizginin orta noktası
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            
            # Mesafe
            distance = distances[i] if i < len(distances) else distances[0]
            
            # Çizgi yönüne göre metin rotasyonu
            angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            
            # Mesafe metnini çiz (beyaz arka plan ile)
            ax.text(mid_x, mid_y, f'{distance:.1f}', 
                   fontsize=9, fontweight='bold',
                   ha='center', va='center',
                   color='#d32f2f',
                   rotation=angle if abs(angle) < 90 else angle + 180,
                   bbox=dict(boxstyle='round,pad=0.3', 
                            facecolor='white', 
                            edgecolor='#d32f2f',
                            alpha=0.9,
                            linewidth=1.5),
                   zorder=5)
        
        # Noktaları çiz
        ax.scatter(x_coords, y_coords, c='red', s=150, 
                  zorder=3, edgecolors='darkred', linewidths=2,
                  label='Noktalar')
        
        # Başlangıç noktasını özel işaretle
        ax.scatter(x_coords[0], y_coords[0], c='green', s=250, 
                  marker='*', zorder=4, edgecolors='darkgreen', linewidths=2,
                  label='Başlangıç')
        
        # Nokta etiketleri (orijinal sıra numaraları)
        for i, (x, y) in enumerate(coordinates):
            # Nokta numarası (tour'daki orijinal indeks)
            label = f'P{tour[i]}'
            
            # Metin offseti (nokta dışına yerleştir)
            offset_x = 8
            offset_y = 8
            
            ax.annotate(label, (x, y), 
                       xytext=(offset_x, offset_y), 
                       textcoords='offset points',
                       fontsize=10, fontweight='bold',
                       color='darkblue',
                       bbox=dict(boxstyle='round,pad=0.4', 
                                facecolor='lightyellow', 
                                edgecolor='darkblue',
                                alpha=0.9),
                       zorder=6)
        
        # Yön okları ekle (hangi yöne gidildiğini göster)
        for i in range(len(coordinates)):
            x1, y1 = coordinates[i]
            x2, y2 = coordinates[(i + 1) % len(coordinates)]
            
            # Ok uzunluğu ve pozisyonu (çizginin 2/3'ünde)
            arrow_x = x1 + 0.65 * (x2 - x1)
            arrow_y = y1 + 0.65 * (y2 - y1)
            
            dx = x2 - x1
            dy = y2 - y1
            
            # Ok çiz
            ax.annotate('', xy=(arrow_x + dx*0.05, arrow_y + dy*0.05),
                       xytext=(arrow_x, arrow_y),
                       arrowprops=dict(arrowstyle='->', 
                                      color='blue', 
                                      lw=2,
                                      alpha=0.7),
                       zorder=2)
        
        # Eksen ayarları
        ax.set_xlabel('X Koordinatı (mm)', fontsize=11, fontweight='bold')
        ax.set_ylabel('Y Koordinatı (mm)', fontsize=11, fontweight='bold')
        ax.set_title(f'🗺️ Optimal Yol Haritası\n'
                    f'Toplam Mesafe: {total_cost:.2f} mm | '
                    f'Nokta Sayısı: {len(coordinates)}',
                    fontsize=13, fontweight='bold', pad=15)
        
        # Grid
        ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
        
        # Legend
        ax.legend(loc='best', fontsize=10, framealpha=0.9)
        
        # Eşit oran (daire gibi görünmesin)
        ax.set_aspect('equal', adjustable='box')
        
        # Marjin ekle
        x_margin = (x_coords.max() - x_coords.min()) * 0.15
        y_margin = (y_coords.max() - y_coords.min()) * 0.15
        
        ax.set_xlim(x_coords.min() - x_margin, x_coords.max() + x_margin)
        ax.set_ylim(y_coords.min() - y_margin, y_coords.max() + y_margin)
        
        # Arka plan rengi
        ax.set_facecolor('#f9f9f9')
        self.figure.patch.set_facecolor('white')
        
        # Layout optimize et
        self.figure.tight_layout()
        
        # Çiz
        self.canvas.draw()
    
    def plot_convergence(self, temperature_history, cost_history):
        """
        SA yakınsama grafiği çiz
        
        Args:
            temperature_history: list - Sıcaklık geçmişi
            cost_history: list - Maliyet geçmişi
        """
        self.figure.clear()
        
        # İki subplot oluştur
        ax1 = self.figure.add_subplot(211)
        ax2 = self.figure.add_subplot(212)
        
        iterations = range(len(temperature_history))
        
        # Sıcaklık grafiği
        ax1.plot(iterations, temperature_history, 'r-', linewidth=2, alpha=0.7)
        ax1.set_xlabel('İterasyon', fontsize=10, fontweight='bold')
        ax1.set_ylabel('Sıcaklık (T)', fontsize=10, fontweight='bold', color='red')
        ax1.set_title('🌡️ Simulated Annealing Sıcaklık Düşüşü', 
                     fontsize=12, fontweight='bold', pad=10)
        ax1.tick_params(axis='y', labelcolor='red')
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.set_facecolor('#fff5f5')
        
        # Maliyet grafiği
        ax2.plot(iterations, cost_history, 'b-', linewidth=2, alpha=0.7)
        ax2.set_xlabel('İterasyon', fontsize=10, fontweight='bold')
        ax2.set_ylabel('Toplam Mesafe (mm)', fontsize=10, fontweight='bold', color='blue')
        ax2.set_title('📉 Maliyet Fonksiyonu Yakınsaması', 
                     fontsize=12, fontweight='bold', pad=10)
        ax2.tick_params(axis='y', labelcolor='blue')
        ax2.grid(True, alpha=0.3, linestyle='--')
        ax2.set_facecolor('#f5f9ff')
        
        # İstatistikler ekle
        min_cost = min(cost_history)
        max_cost = max(cost_history)
        final_cost = cost_history[-1]
        improvement = ((max_cost - final_cost) / max_cost) * 100
        
        stats_text = (f'Başlangıç: {cost_history[0]:.1f} mm\n'
                     f'Minimum: {min_cost:.1f} mm\n'
                     f'Final: {final_cost:.1f} mm\n'
                     f'İyileştirme: %{improvement:.1f}')
        
        ax2.text(0.98, 0.97, stats_text,
                transform=ax2.transAxes,
                fontsize=9,
                verticalalignment='top',
                horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        # Layout
        self.figure.tight_layout()
        self.canvas.draw()
    
    def clear(self):
        """Grafikleri temizle"""
        self.figure.clear()
        self._show_welcome_message()