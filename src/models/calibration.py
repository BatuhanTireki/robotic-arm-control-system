"""
Kalibrasyon Yöneticisi
Servo motor ve kinematik kalibrasyon verilerini yönetir
"""

import json
import os
from datetime import datetime


class CalibrationManager:
    """
    Robot kalibrasyon verilerini yönetir
    """
    
    def __init__(self, calibration_file='calibration.json'):
        """
        Args:
            calibration_file: str - Kalibrasyon dosyası yolu
        """
        self.calibration_file = calibration_file
        
        # Varsayılan kalibrasyon değerleri
        self.servo_offsets = {
            'servo1': 0.0,
            'servo2': 0.0,
            'servo3': 0.0
        }
        
        self.kinematic_corrections = {
            'L1_correction': 0.0,
            'L2_correction': 0.0,
            'angle_offset': 0.0
        }
        
        self.calibration_points = []
        self.last_calibration_date = None
        
        # Dosya varsa yükle
        if os.path.exists(calibration_file):
            self.load()
    
    def load(self):
        """
        Kalibrasyon verilerini dosyadan yükle
        
        Returns:
            bool: Başarılı ise True
        """
        try:
            with open(self.calibration_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.servo_offsets = data.get('servo_offsets', self.servo_offsets)
            self.kinematic_corrections = data.get('kinematic_corrections', self.kinematic_corrections)
            self.calibration_points = data.get('calibration_points', [])
            self.last_calibration_date = data.get('last_calibration_date')
            
            print(f"✓ Kalibrasyon verileri yüklendi: {self.calibration_file}")
            return True
            
        except Exception as e:
            print(f"⚠ Kalibrasyon yükleme hatası: {e}")
            return False
    
    def save(self):
        """
        Kalibrasyon verilerini dosyaya kaydet
        
        Returns:
            bool: Başarılı ise True
        """
        try:
            data = {
                'servo_offsets': self.servo_offsets,
                'kinematic_corrections': self.kinematic_corrections,
                'calibration_points': self.calibration_points,
                'last_calibration_date': datetime.now().isoformat()
            }
            
            with open(self.calibration_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            
            print(f"✓ Kalibrasyon verileri kaydedildi: {self.calibration_file}")
            return True
            
        except Exception as e:
            print(f"❌ Kalibrasyon kaydetme hatası: {e}")
            return False
    
    def set_servo_offset(self, servo_name, offset):
        """
        Servo offset değerini ayarla
        
        Args:
            servo_name: str - 'servo1', 'servo2', 'servo3'
            offset: float - Offset değeri (derece)
        """
        if servo_name in self.servo_offsets:
            self.servo_offsets[servo_name] = offset
            print(f"✓ {servo_name} offset ayarlandı: {offset}°")
        else:
            print(f"❌ Geçersiz servo adı: {servo_name}")
    
    def get_servo_offset(self, servo_name):
        """
        Servo offset değerini al
        
        Args:
            servo_name: str
        
        Returns:
            float: Offset değeri
        """
        return self.servo_offsets.get(servo_name, 0.0)
    
    def apply_calibration(self, servo_angles):
        """
        Kalibrasyon ofsetlerini servo açılarına uygula
        
        Args:
            servo_angles: dict - {'servo1': angle1, 'servo2': angle2, 'servo3': angle3}
        
        Returns:
            dict: Kalibre edilmiş açılar
        """
        calibrated = {}
        for servo_name, angle in servo_angles.items():
            offset = self.get_servo_offset(servo_name)
            calibrated[servo_name] = angle + offset
        
        return calibrated
    
    def add_calibration_point(self, expected, measured):
        """
        Kalibrasyon noktası ekle
        
        Args:
            expected: dict - Beklenen değerler
            measured: dict - Ölçülen değerler
        """
        point = {
            'expected': expected,
            'measured': measured,
            'timestamp': datetime.now().isoformat()
        }
        self.calibration_points.append(point)
    
    def calculate_error_statistics(self):
        """
        Kalibrasyon hatası istatistiklerini hesapla
        
        Returns:
            dict: İstatistikler
        """
        if not self.calibration_points:
            return None
        
        errors = []
        for point in self.calibration_points:
            exp = point['expected']
            meas = point['measured']
            
            if 'x' in exp and 'x' in meas:
                error = ((exp['x'] - meas['x'])**2 + (exp['y'] - meas['y'])**2)**0.5
                errors.append(error)
        
        if not errors:
            return None
        
        return {
            'mean_error': sum(errors) / len(errors),
            'max_error': max(errors),
            'min_error': min(errors),
            'std_dev': (sum((e - sum(errors)/len(errors))**2 for e in errors) / len(errors))**0.5
        }
    
    def reset(self):
        """Kalibrasyon verilerini sıfırla"""
        self.servo_offsets = {k: 0.0 for k in self.servo_offsets}
        self.kinematic_corrections = {k: 0.0 for k in self.kinematic_corrections}
        self.calibration_points = []
        self.last_calibration_date = None
        print("✓ Kalibrasyon verileri sıfırlandı")
    
    def __str__(self):
        """String temsili"""
        return (f"CalibrationManager(Offsets={self.servo_offsets}, "
                f"Points={len(self.calibration_points)}, "
                f"LastCal={self.last_calibration_date})")