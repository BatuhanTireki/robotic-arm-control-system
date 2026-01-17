"""
Robot Konfigürasyon Sınıfı
Robot fiziksel parametrelerini ve çalışma alanı sınırlarını yönetir
"""

import json
import os


class RobotConfig:
    """
    Robot kol fiziksel parametreleri ve çalışma alanı konfigürasyonu
    """
    
    def __init__(self, config_file=None):
        """
        Args:
            config_file: str - Konfigürasyon dosyası yolu (opsiyonel)
        """
        # Varsayılan parametreler
        self.L1 = 100.0  # İlk eklem uzunluğu (mm)
        self.L2 = 150.0  # İkinci eklem uzunluğu (mm)
        
        # Çalışma alanı sınırları
        self.workspace_limits = {
            'x_min': 0.0,
            'x_max': 150.0,
            'y_min': 0.0,
            'y_max': 150.0,
            'z_min': -50.0,
            'z_max': 100.0
        }
        
        # Servo sınırları (derece)
        self.servo_limits = {
            'servo1': {'min': 0, 'max': 180},    # Base
            'servo2': {'min': 0, 'max': 180},    # Shoulder
            'servo3': {'min': 0, 'max': 180}     # Gripper
        }
        
        # Güvenlik parametreleri
        self.max_speed = 50.0  # mm/s
        self.acceleration = 20.0  # mm/s²
        
        # Konfigürasyon dosyası varsa yükle
        if config_file and os.path.exists(config_file):
            self.load_from_file(config_file)
    
    def load_from_file(self, filepath):
        """
        JSON dosyasından konfigürasyonu yükle
        
        Args:
            filepath: str - Dosya yolu
        
        Returns:
            bool: Başarılı ise True
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Parametreleri güncelle
            if 'robot' in config:
                self.L1 = config['robot'].get('L1', self.L1)
                self.L2 = config['robot'].get('L2', self.L2)
            
            if 'workspace' in config:
                self.workspace_limits.update(config['workspace'])
            
            if 'servo_limits' in config:
                self.servo_limits.update(config['servo_limits'])
            
            if 'safety' in config:
                self.max_speed = config['safety'].get('max_speed', self.max_speed)
                self.acceleration = config['safety'].get('acceleration', self.acceleration)
            
            return True
            
        except Exception as e:
            print(f"❌ Konfigürasyon yükleme hatası: {e}")
            return False
    
    def save_to_file(self, filepath):
        """
        Konfigürasyonu JSON dosyasına kaydet
        
        Args:
            filepath: str - Dosya yolu
        
        Returns:
            bool: Başarılı ise True
        """
        try:
            config = {
                'robot': {
                    'L1': self.L1,
                    'L2': self.L2
                },
                'workspace': self.workspace_limits,
                'servo_limits': self.servo_limits,
                'safety': {
                    'max_speed': self.max_speed,
                    'acceleration': self.acceleration
                }
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"❌ Konfigürasyon kaydetme hatası: {e}")
            return False
    
    def is_point_in_workspace(self, x, y, z=0):
        """
        Noktanın çalışma alanı içinde olup olmadığını kontrol et
        
        Args:
            x, y, z: float - Koordinatlar
        
        Returns:
            bool: Çalışma alanı içindeyse True
        """
        return (
            self.workspace_limits['x_min'] <= x <= self.workspace_limits['x_max'] and
            self.workspace_limits['y_min'] <= y <= self.workspace_limits['y_max'] and
            self.workspace_limits['z_min'] <= z <= self.workspace_limits['z_max']
        )
    
    def get_reachable_radius(self):
        """
        Robot kolunun erişebileceği maksimum yarıçapı döndür
        
        Returns:
            tuple: (min_radius, max_radius)
        """
        min_radius = abs(self.L1 - self.L2)
        max_radius = self.L1 + self.L2
        return min_radius, max_radius
    
    def __str__(self):
        """String temsili"""
        return f"RobotConfig(L1={self.L1}mm, L2={self.L2}mm, Workspace={self.workspace_limits})"