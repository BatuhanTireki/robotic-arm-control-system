"""
Yol Görselleştirme
Optimizasyon sonuçlarını görselleştirir
"""

from .plotter import Plotter
import matplotlib.pyplot as plt


class PathVisualizer:
    """
    Robot kol yol optimizasyonu görselleştirme
    """
    
    @staticmethod
    def visualize_path(optimization_result, save_file=None):
        """
        Optimal yolu görselleştir
        
        Args:
            optimization_result: dict - Optimizasyon sonucu
            save_file: str - Kayıt dosyası (opsiyonel)
        
        Returns:
            matplotlib figure
        """
        fig, ax = Plotter.setup_plot(
            title=f'Optimal Robot Kolu Yolu - Toplam: {optimization_result["cost"]:.2f} mm',
            xlabel='X (mm)',
            ylabel='Y (mm)',
            figsize=(12, 10)
        )
        
        coords = optimization_result['coordinates']
        distances = optimization_result['distances']
        tour = optimization_result['tour']
        
        # Yolu çiz
        Plotter.plot_path(ax, coords, color='blue', linewidth=2.5, label='Optimal Yol')
        
        # Noktaları çiz
        labels = [f'P{idx}' for idx in tour]
        Plotter.plot_points(ax, coords, labels=labels, color='blue', marker='o', size=150)
        
        # Başlangıç noktası
        ax.plot(coords[0][0], coords[0][1], 'go', markersize=20,
               label='Başlangıç', zorder=10)
        
        # Mesafeleri göster
        Plotter.plot_distances(ax, coords, distances)
        
        ax.legend(fontsize=11, loc='best')
        ax.axis('equal')
        
        if save_file:
            Plotter.save_figure(fig, save_file)
        
        return fig
    
    @staticmethod
    def visualize_comparison(sa_path, optimal_path, save_file=None):
        """
        SA ve optimal yolu karşılaştır
        
        Args:
            sa_path: dict - SA sonucu
            optimal_path: dict - Optimal sonuç
            save_file: str - Kayıt dosyası
        
        Returns:
            matplotlib figure
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
        
        # SA yolu
        ax1.set_title(f'SA Çözümü - {sa_path["cost"]:.2f} mm',
                     fontsize=14, fontweight='bold')
        ax1.set_xlabel('X (mm)', fontsize=12)
        ax1.set_ylabel('Y (mm)', fontsize=12)
        ax1.grid(True, alpha=0.3)
        
        Plotter.plot_path(ax1, sa_path['coordinates'], color='blue', linewidth=2.5)
        Plotter.plot_points(ax1, sa_path['coordinates'], color='blue', size=150)
        ax1.axis('equal')
        
        # Optimal yol
        ax2.set_title(f'Optimal Çözüm - {optimal_path["cost"]:.2f} mm',
                     fontsize=14, fontweight='bold')
        ax2.set_xlabel('X (mm)', fontsize=12)
        ax2.set_ylabel('Y (mm)', fontsize=12)
        ax2.grid(True, alpha=0.3)
        
        Plotter.plot_path(ax2, optimal_path['coordinates'], color='green', linewidth=2.5)
        Plotter.plot_points(ax2, optimal_path['coordinates'], color='green', size=150)
        ax2.axis('equal')
        
        plt.tight_layout()
        
        if save_file:
            Plotter.save_figure(fig, save_file)
        
        return fig
    
    @staticmethod
    def visualize_optimization_progress(sa_statistics, save_file=None):
        """
        Optimizasyon ilerlemesini görselleştir
        
        Args:
            sa_statistics: dict - SA istatistikleri
            save_file: str - Kayıt dosyası
        
        Returns:
            matplotlib figure
        """
        fig = Plotter.plot_convergence(
            temperature_history=sa_statistics['temperature_history'],
            cost_history=sa_statistics['cost_history']
        )
        
        if save_file:
            Plotter.save_figure(fig, save_file)
        
        return fig