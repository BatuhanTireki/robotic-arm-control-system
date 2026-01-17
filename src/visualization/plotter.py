"""
Temel Çizim Araçları
Matplotlib ile grafik oluşturma
"""

import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime


class Plotter:
    """
    Matplotlib tabanlı çizim araçları
    """
    
    @staticmethod
    def setup_plot(title, xlabel, ylabel, figsize=(10, 8)):
        """
        Plot hazırlığı
        
        Args:
            title, xlabel, ylabel: str - Başlık ve etiketler
            figsize: tuple - Grafik boyutu
        
        Returns:
            tuple: (fig, ax)
        """
        fig, ax = plt.subplots(figsize=figsize)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.grid(True, alpha=0.3, linestyle='--')
        return fig, ax
    
    @staticmethod
    def plot_points(ax, points, labels=None, color='blue', marker='o', size=100):
        """
        Noktaları çiz
        
        Args:
            ax: matplotlib axis
            points: list - [(x, y), ...]
            labels: list - Nokta etiketleri (opsiyonel)
            color, marker, size: plot parametreleri
        """
        x_coords = [p[0] for p in points]
        y_coords = [p[1] for p in points]
        
        ax.scatter(x_coords, y_coords, c=color, marker=marker, s=size, zorder=5)
        
        # Etiketler
        if labels:
            for (x, y), label in zip(points, labels):
                ax.annotate(label, (x, y), xytext=(7, 7),
                           textcoords='offset points',
                           fontsize=10, fontweight='bold',
                           bbox=dict(boxstyle='round,pad=0.3',
                                   facecolor='yellow', alpha=0.7))
    
    @staticmethod
    def plot_path(ax, points, color='blue', linewidth=2, alpha=0.7, label=None):
        """
        Yolu çiz
        
        Args:
            ax: matplotlib axis
            points: list - [(x, y), ...] yol noktaları
            color, linewidth, alpha, label: plot parametreleri
        """
        x_coords = [p[0] for p in points]
        y_coords = [p[1] for p in points]
        
        # Kapalı tur için başlangıca dön
        x_coords.append(points[0][0])
        y_coords.append(points[0][1])
        
        ax.plot(x_coords, y_coords, color=color, linewidth=linewidth,
               alpha=alpha, label=label)
    
    @staticmethod
    def plot_distances(ax, points, distances):
        """
        Kenar mesafelerini göster
        
        Args:
            ax: matplotlib axis
            points: list - [(x, y), ...]
            distances: list - [d1, d2, ...] mesafeler
        """
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            
            # Orta nokta
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            
            # Mesafe etiketi
            ax.annotate(f'{distances[i]:.1f}mm',
                       (mid_x, mid_y),
                       fontsize=9, color='red', fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.3',
                               facecolor='white', edgecolor='red', alpha=0.8))
    
    @staticmethod
    def save_figure(fig, filename=None, dpi=300):
        """
        Grafiği kaydet
        
        Args:
            fig: matplotlib figure
            filename: str - Dosya adı (None ise otomatik)
            dpi: int - Çözünürlük
        
        Returns:
            str: Kaydedilen dosya yolu
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"plot_{timestamp}.png"
        
        fig.savefig(filename, dpi=dpi, bbox_inches='tight')
        print(f"✓ Grafik kaydedildi: {filename}")
        return filename
    
    @staticmethod
    def plot_convergence(temperature_history, cost_history, figsize=(12, 5)):
        """
        SA yakınsama grafiği
        
        Args:
            temperature_history: list - Sıcaklık geçmişi
            cost_history: list - Maliyet geçmişi
            figsize: tuple - Grafik boyutu
        
        Returns:
            matplotlib figure
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)
        
        iterations = range(len(temperature_history))
        
        # Sıcaklık grafiği
        ax1.plot(iterations, temperature_history, 'r-', linewidth=2)
        ax1.set_xlabel('Soğuma Adımı', fontsize=12)
        ax1.set_ylabel('Sıcaklık (T)', fontsize=12)
        ax1.set_title('Soğuma Süreci', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.set_yscale('log')
        
        # Maliyet grafiği
        ax2.plot(iterations, cost_history, 'b-', linewidth=2)
        ax2.set_xlabel('Soğuma Adımı', fontsize=12)
        ax2.set_ylabel('En İyi Maliyet (mm)', fontsize=12)
        ax2.set_title('Maliyet Yakınsaması', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig