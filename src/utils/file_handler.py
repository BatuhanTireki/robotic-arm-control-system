"""
Dosya İşlemleri
CSV, JSON, TXT dosya okuma/yazma işlemleri
"""

import json
import csv
import os
from datetime import datetime


class FileHandler:
    """
    Dosya işlemleri yöneticisi
    """
    
    @staticmethod
    def save_coordinates_to_json(coordinates, filepath):
        """
        Koordinatları JSON dosyasına kaydet
        
        Args:
            coordinates: list - [(x, y), ...]
            filepath: str - Dosya yolu
        
        Returns:
            bool: Başarılı ise True
        """
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'num_points': len(coordinates),
                'coordinates': [{'x': x, 'y': y} for x, y in coordinates]
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            
            print(f"✓ Koordinatlar kaydedildi: {filepath}")
            return True
            
        except Exception as e:
            print(f"❌ JSON kaydetme hatası: {e}")
            return False
    
    @staticmethod
    def load_coordinates_from_json(filepath):
        """
        JSON dosyasından koordinatları yükle
        
        Args:
            filepath: str - Dosya yolu
        
        Returns:
            list: [(x, y), ...] veya None
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            coordinates = [(point['x'], point['y']) for point in data['coordinates']]
            print(f"✓ {len(coordinates)} koordinat yüklendi: {filepath}")
            return coordinates
            
        except Exception as e:
            print(f"❌ JSON yükleme hatası: {e}")
            return None
    
    @staticmethod
    def save_path_to_csv(path_data, filepath):
        """
        Yol verilerini CSV dosyasına kaydet
        
        Args:
            path_data: dict - {
                'tour': [0, 3, 1, 2],
                'coordinates': [(x, y), ...],
                'distances': [d1, d2, ...],
                'cost': total_cost
            }
            filepath: str - Dosya yolu
        
        Returns:
            bool: Başarılı ise True
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Başlık
                writer.writerow(['Adım', 'Nokta ID', 'X (mm)', 'Y (mm)', 'Mesafe (mm)'])
                
                # Veriler
                tour = path_data['tour']
                coords = path_data['coordinates']
                distances = path_data['distances']
                
                for i, (point_id, coord, dist) in enumerate(zip(tour, coords, distances)):
                    writer.writerow([i+1, point_id, coord[0], coord[1], dist])
                
                # Toplam
                writer.writerow([])
                writer.writerow(['Toplam Mesafe', '', '', '', path_data['cost']])
            
            print(f"✓ Yol verileri kaydedildi: {filepath}")
            return True
            
        except Exception as e:
            print(f"❌ CSV kaydetme hatası: {e}")
            return False
    
    @staticmethod
    def save_servo_angles_to_csv(servo_angles_list, filepath):
        """
        Servo açılarını CSV dosyasına kaydet
        
        Args:
            servo_angles_list: list - [(s1, s2, s3), ...]
            filepath: str - Dosya yolu
        
        Returns:
            bool: Başarılı ise True
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Başlık
                writer.writerow(['Adım', 'Servo1 (°)', 'Servo2 (°)', 'Servo3 (°)'])
                
                # Veriler
                for i, (s1, s2, s3) in enumerate(servo_angles_list):
                    writer.writerow([i+1, s1, s2, s3])
            
            print(f"✓ Servo açıları kaydedildi: {filepath}")
            return True
            
        except Exception as e:
            print(f"❌ CSV kaydetme hatası: {e}")
            return False
    
    @staticmethod
    def save_optimization_report(optimization_result, filepath):
        """
        Optimizasyon raporunu TXT dosyasına kaydet
        
        Args:
            optimization_result: dict - Optimizasyon sonucu
            filepath: str - Dosya yolu
        
        Returns:
            bool: Başarılı ise True
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("="*70 + "\n")
                f.write("ROBOTİK KOL YOL OPTİMİZASYONU RAPORU\n")
                f.write("="*70 + "\n\n")
                
                f.write(f"Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                f.write(f"Nokta Sayısı: {len(optimization_result['tour'])}\n")
                f.write(f"Optimal Sıralama: {optimization_result['tour']}\n")
                f.write(f"Toplam Mesafe: {optimization_result['cost']:.2f} mm\n")
                f.write(f"Çalışma Süresi: {optimization_result['execution_time']:.3f} saniye\n\n")
                
                f.write("-"*70 + "\n")
                f.write("NOKTA DETAYLARI\n")
                f.write("-"*70 + "\n")
                
                for i, (idx, coord, dist) in enumerate(zip(
                    optimization_result['tour'],
                    optimization_result['coordinates'],
                    optimization_result['distances']
                )):
                    f.write(f"Adım {i+1}: P{idx} -> ({coord[0]:.2f}, {coord[1]:.2f}) | Mesafe: {dist:.2f} mm\n")
                
                f.write("\n" + "="*70 + "\n")
            
            print(f"✓ Rapor kaydedildi: {filepath}")
            return True
            
        except Exception as e:
            print(f"❌ Rapor kaydetme hatası: {e}")
            return False
    
    @staticmethod
    def create_backup(original_file, backup_dir='backups'):
        """
        Dosya yedeği oluştur
        
        Args:
            original_file: str - Orijinal dosya yolu
            backup_dir: str - Yedek klasörü
        
        Returns:
            str: Yedek dosya yolu veya None
        """
        try:
            if not os.path.exists(original_file):
                return None
            
            # Yedek klasörünü oluştur
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            # Yedek dosya adı
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.basename(original_file)
            name, ext = os.path.splitext(filename)
            backup_file = os.path.join(backup_dir, f"{name}_backup_{timestamp}{ext}")
            
            # Kopyala
            import shutil
            shutil.copy2(original_file, backup_file)
            
            print(f"✓ Yedek oluşturuldu: {backup_file}")
            return backup_file
            
        except Exception as e:
            print(f"❌ Yedekleme hatası: {e}")
            return None