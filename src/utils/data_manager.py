"""
Veri Yönetimi
Koordinat, optimizasyon ve rapor kaydetme/yükleme
"""

import json
import csv
import os
from datetime import datetime
from typing import List, Tuple, Dict, Any


class DataManager:
    """
    Proje verilerini kaydetme ve yükleme
    """
    
    def __init__(self, data_folder="data"):
        """
        Args:
            data_folder: str - Veri klasörü yolu
        """
        self.data_folder = data_folder
        
        # Klasörü oluştur
        os.makedirs(data_folder, exist_ok=True)
        os.makedirs(os.path.join(data_folder, "projects"), exist_ok=True)
        os.makedirs(os.path.join(data_folder, "reports"), exist_ok=True)
    
    # ============================================================
    # JSON KAYDETME/YÜKLEME
    # ============================================================
    
    def save_project_json(self, coordinates: List[Tuple[float, float]], 
                          optimization_result: Dict = None,
                          project_name: str = None) -> Dict[str, Any]:
        """
        Projeyi JSON formatında kaydet
        
        Args:
            coordinates: Koordinat listesi
            optimization_result: Optimizasyon sonuçları (opsiyonel)
            project_name: Proje adı (opsiyonel, yoksa timestamp)
        
        Returns:
            dict: {'success': bool, 'filepath': str, 'message': str}
        """
        try:
            # Dosya adı
            if project_name is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                project_name = f"project_{timestamp}"
            
            filepath = os.path.join(self.data_folder, "projects", f"{project_name}.json")
            
            # Veri yapısı
            data = {
                'metadata': {
                    'project_name': project_name,
                    'created_at': datetime.now().isoformat(),
                    'version': '2.0'
                },
                'coordinates': coordinates,
                'optimization': optimization_result if optimization_result else None
            }
            
            # JSON'a kaydet
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return {
                'success': True,
                'filepath': filepath,
                'message': f'✓ Proje kaydedildi: {filepath}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'filepath': '',
                'message': f'❌ Kaydetme hatası: {str(e)}'
            }
    
    def load_project_json(self, filepath: str) -> Dict[str, Any]:
        """
        JSON projesini yükle
        
        Args:
            filepath: JSON dosya yolu
        
        Returns:
            dict: {
                'success': bool,
                'coordinates': list,
                'optimization': dict,
                'metadata': dict,
                'message': str
            }
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return {
                'success': True,
                'coordinates': data.get('coordinates', []),
                'optimization': data.get('optimization'),
                'metadata': data.get('metadata', {}),
                'message': f'✓ Proje yüklendi: {filepath}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'coordinates': [],
                'optimization': None,
                'metadata': {},
                'message': f'❌ Yükleme hatası: {str(e)}'
            }
    
    # ============================================================
    # CSV KAYDETME/YÜKLEME
    # ============================================================
    
    def save_coordinates_csv(self, coordinates: List[Tuple[float, float]], 
                            filename: str = None) -> Dict[str, Any]:
        """
        Koordinatları CSV'ye kaydet
        
        Args:
            coordinates: Koordinat listesi [(x1, y1), (x2, y2), ...]
            filename: Dosya adı (opsiyonel)
        
        Returns:
            dict: {'success': bool, 'filepath': str, 'message': str}
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"coordinates_{timestamp}.csv"
            
            filepath = os.path.join(self.data_folder, "projects", filename)
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Point', 'X', 'Y'])  # Header
                
                for i, (x, y) in enumerate(coordinates, 1):
                    writer.writerow([f'P{i}', x, y])
            
            return {
                'success': True,
                'filepath': filepath,
                'message': f'✓ CSV kaydedildi: {filepath}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'filepath': '',
                'message': f'❌ CSV kaydetme hatası: {str(e)}'
            }
    
    def load_coordinates_csv(self, filepath: str) -> Dict[str, Any]:
        """
        Koordinatları CSV'den yükle
        
        Args:
            filepath: CSV dosya yolu
        
        Returns:
            dict: {'success': bool, 'coordinates': list, 'message': str}
        """
        try:
            coordinates = []
            
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    x = float(row['X'])
                    y = float(row['Y'])
                    coordinates.append((x, y))
            
            return {
                'success': True,
                'coordinates': coordinates,
                'message': f'✓ CSV yüklendi: {len(coordinates)} nokta'
            }
            
        except Exception as e:
            return {
                'success': False,
                'coordinates': [],
                'message': f'❌ CSV yükleme hatası: {str(e)}'
            }
    
    # ============================================================
    # RAPOR OLUŞTURMA (TXT) - ✅ DÜZELTİLDİ
    # ============================================================
    
    def generate_report_txt(self, coordinates: List[Tuple[float, float]],
                           optimization_result: Dict,
                           servo_angles: List[Tuple[float, float, float]],
                           filename: str = None) -> Dict[str, Any]:
        """
        Detaylı TXT raporu oluştur
        
        Args:
            coordinates: Koordinat listesi
            optimization_result: Optimizasyon sonuçları
            servo_angles: Servo açıları listesi
            filename: Dosya adı (opsiyonel)
        
        Returns:
            dict: {'success': bool, 'filepath': str, 'message': str}
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"report_{timestamp}.txt"
            
            filepath = os.path.join(self.data_folder, "reports", filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                # Başlık
                f.write("=" * 80 + "\n")
                f.write("ROBOTİK KOL KONTROL SİSTEMİ - OPTİMİZASYON RAPORU\n")
                f.write("=" * 80 + "\n\n")
                
                # Metadata
                f.write(f"Rapor Tarihi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Versiyon: 2.0\n")
                f.write(f"Algoritma: Simulated Annealing\n\n")
                
                # Özet
                f.write("-" * 80 + "\n")
                f.write("ÖZET BİLGİLER\n")
                f.write("-" * 80 + "\n")
                f.write(f"Toplam Nokta Sayısı: {len(coordinates)}\n")
                f.write(f"Toplam Mesafe: {optimization_result.get('cost', 0):.2f} mm\n")
                f.write(f"Optimizasyon Süresi: {optimization_result.get('execution_time', 0):.3f} saniye\n")
                f.write(f"Optimal Sıralama: {optimization_result.get('tour', [])}\n\n")
                
                # Koordinatlar
                f.write("-" * 80 + "\n")
                f.write("KOORDİNATLAR (Optimal Sırada)\n")
                f.write("-" * 80 + "\n")
                f.write(f"{'No':<5} {'Orijinal':<10} {'X (mm)':<12} {'Y (mm)':<12} {'Mesafe':<12}\n")
                f.write("-" * 80 + "\n")
                
                coords = optimization_result.get('coordinates', [])
                tour = optimization_result.get('tour', [])
                distances = optimization_result.get('distances', [])
                
                for i, (x, y) in enumerate(coords):
                    orig_idx = tour[i] if i < len(tour) else i
                    dist = distances[i] if i < len(distances) else 0
                    f.write(f"{i+1:<5} P{orig_idx:<9} {x:<12.2f} {y:<12.2f} {dist:<12.2f}\n")
                
                f.write("\n")
                
                # Servo Açıları
                f.write("-" * 80 + "\n")
                f.write("SERVO AÇILARI\n")
                f.write("-" * 80 + "\n")
                f.write(f"{'No':<5} {'Servo1 (°)':<12} {'Servo2 (°)':<12} {'Servo3 (°)':<12}\n")
                f.write("-" * 80 + "\n")
                
                for i, (s1, s2, s3) in enumerate(servo_angles):
                    f.write(f"{i+1:<5} {s1:<12.1f} {s2:<12.1f} {s3:<12.1f}\n")
                
                f.write("\n")
                
                # ✅ SA İstatistikleri - DÜZELTİLMİŞ KEY İSİMLERİ
                if 'sa_statistics' in optimization_result:
                    stats = optimization_result['sa_statistics']
                    f.write("-" * 80 + "\n")
                    f.write("SİMULATED ANNEALİNG İSTATİSTİKLERİ\n")
                    f.write("-" * 80 + "\n")
                    
                    # ✅ Güvenli key erişimi (.get() ile)
                    f.write(f"Başlangıç Sıcaklığı (T0): {stats.get('T0', 'N/A')}\n")
                    f.write(f"Soğutma Katsayısı (α): {stats.get('alpha', 'N/A')}\n")
                    f.write(f"Minimum Sıcaklık: {stats.get('T_min', 'N/A')}\n")
                    f.write(f"Toplam İterasyon: {stats.get('total_iterations', 'N/A')}\n")
                    f.write(f"Kabul Edilen Hareket: {stats.get('accepted_moves', 'N/A')}\n")
                    f.write(f"Reddedilen Hareket: {stats.get('rejected_moves', 'N/A')}\n")
                    
                    # Acceptance rate hesapla
                    if 'accepted_moves' in stats and 'total_iterations' in stats:
                        if stats['total_iterations'] > 0:
                            acceptance_rate = (stats['accepted_moves'] / stats['total_iterations']) * 100
                            f.write(f"Kabul Oranı: %{acceptance_rate:.2f}\n")
                        else:
                            f.write(f"Kabul Oranı: N/A\n")
                    else:
                        f.write(f"Kabul Oranı: N/A\n")
                    
                    # Cost history varsa başlangıç ve final
                    if 'cost_history' in stats and len(stats['cost_history']) > 0:
                        f.write(f"Başlangıç Maliyeti: {stats['cost_history'][0]:.2f} mm\n")
                        f.write(f"Final Maliyet: {stats['cost_history'][-1]:.2f} mm\n")
                        
                        # İyileştirme yüzdesi
                        initial = stats['cost_history'][0]
                        final = stats['cost_history'][-1]
                        if initial > 0:
                            improvement = ((initial - final) / initial) * 100
                            f.write(f"İyileştirme: %{improvement:.2f}\n")
                        else:
                            f.write(f"İyileştirme: N/A\n")
                    else:
                        f.write(f"Başlangıç Maliyeti: N/A\n")
                        f.write(f"Final Maliyet: N/A\n")
                        f.write(f"İyileştirme: N/A\n")
                    
                    # Temperature history uzunluğu
                    if 'temperature_history' in stats:
                        f.write(f"Sıcaklık Veri Noktası: {len(stats['temperature_history'])}\n")
                    
                    # Cost history uzunluğu
                    if 'cost_history' in stats:
                        f.write(f"Maliyet Veri Noktası: {len(stats['cost_history'])}\n")
                    
                    f.write("\n")
                else:
                    f.write("-" * 80 + "\n")
                    f.write("SİMULATED ANNEALİNG İSTATİSTİKLERİ\n")
                    f.write("-" * 80 + "\n")
                    f.write("İstatistik verisi mevcut değil.\n\n")
                
                # Footer
                f.write("=" * 80 + "\n")
                f.write("RAPOR SONU\n")
                f.write("=" * 80 + "\n")
            
            return {
                'success': True,
                'filepath': filepath,
                'message': f'✓ Rapor oluşturuldu: {filepath}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'filepath': '',
                'message': f'❌ Rapor oluşturma hatası: {str(e)}'
            }
    
    # ============================================================
    # PROJE LİSTESİ
    # ============================================================
    
    def list_projects(self) -> List[Dict[str, str]]:
        """
        Kaydedilmiş projeleri listele
        
        Returns:
            list: [{'name': str, 'path': str, 'modified': str}, ...]
        """
        projects = []
        projects_folder = os.path.join(self.data_folder, "projects")
        
        if not os.path.exists(projects_folder):
            return projects
        
        for filename in os.listdir(projects_folder):
            if filename.endswith('.json'):
                filepath = os.path.join(projects_folder, filename)
                modified_time = os.path.getmtime(filepath)
                modified_str = datetime.fromtimestamp(modified_time).strftime('%Y-%m-%d %H:%M:%S')
                
                projects.append({
                    'name': filename[:-5],  # .json uzantısını kaldır
                    'path': filepath,
                    'modified': modified_str
                })
        
        # Tarihe göre sırala (en yeni en üstte)
        projects.sort(key=lambda x: x['modified'], reverse=True)
        
        return projects