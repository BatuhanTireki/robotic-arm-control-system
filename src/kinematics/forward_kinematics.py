"""
İleri Kinematik Çözücü
2-DOF robot kol için ileri kinematik hesaplamaları
"""

import math


class ForwardKinematics:
    """
    2-DOF Robot Kol İleri Kinematik Çözücü
    
    Geometrik Yaklaşım:
    - Verilen servo açıları (θ1, θ2) için
    - End-effector pozisyonunu (x, y, z) hesaplar
    
    Matematiksel Model:
    - θ1: Base açısı
    - θ2: Shoulder açısı
    - Sonuç: (x, y, z) kartezyen koordinatları
    """
    
    def __init__(self, L1, L2):
        """
        Args:
            L1: float - İlk eklem uzunluğu (mm)
            L2: float - İkinci eklem uzunluğu (mm)
        """
        self.L1 = L1
        self.L2 = L2
    
    def solve(self, servo1, servo2):
        """
        İleri kinematik çözümü
        
        Matematiksel Formülasyon:
        -------------------------
        1. Servo açılarını gerçek açılara dönüştür:
           θ1 = servo1 - 90°
           θ2 = -(servo2 - 90°)
        
        2. XY düzleminde yarıçap:
           r = L1 + L2 * cos(θ2)
        
        3. Yükseklik:
           h = L2 * sin(θ2)
        
        4. Kartezyen koordinatlar:
           x = r * cos(θ1)
           y = r * sin(θ1)
           z = h
        
        Args:
            servo1: float - Base servo açısı (0-180°)
            servo2: float - Shoulder servo açısı (0-180°)
        
        Returns:
            dict: {
                'success': bool,
                'x': float (mm),
                'y': float (mm),
                'z': float (mm),
                'message': str
            }
        """
        try:
            # 1. Servo açılarını kontrol et
            if not (0 <= servo1 <= 180 and 0 <= servo2 <= 180):
                return {
                    'success': False,
                    'x': None,
                    'y': None,
                    'z': None,
                    'message': f'Servo açıları limit dışı: servo1={servo1}°, servo2={servo2}°'
                }
            
            # 2. Gerçek açılara dönüştür
            theta1 = servo1 - 90  # -90° ~ +90°
            theta2 = servo2 - 90  # -90° ~ +90°
            theta2 = -theta2      # Ters yön düzeltmesi
            
            # 3. Radyana çevir
            theta1_rad = math.radians(theta1)
            theta2_rad = math.radians(theta2)
            
            # 4. XY düzleminde yarıçap
            r = self.L1 + self.L2 * math.cos(theta2_rad)
            
            # 5. Yükseklik
            h = self.L2 * math.sin(theta2_rad)
            
            # 6. Kartezyen koordinatlar
            x = r * math.cos(theta1_rad)
            y = r * math.sin(theta1_rad)
            z = h
            
            return {
                'success': True,
                'x': round(x, 2),
                'y': round(y, 2),
                'z': round(z, 2),
                'r': round(r, 2),
                'h': round(h, 2),
                'message': 'Başarılı'
            }
            
        except Exception as e:
            return {
                'success': False,
                'x': None,
                'y': None,
                'z': None,
                'message': f'Hata: {str(e)}'
            }
    
    def solve_multiple(self, servo_angles_list):
        """
        Birden fazla servo açısı için ileri kinematik çöz
        
        Args:
            servo_angles_list: list - [(servo1_1, servo2_1), (servo1_2, servo2_2), ...]
        
        Returns:
            list: [result1, result2, ...] - Her biri solve() sonucu
        """
        results = []
        for i, (servo1, servo2) in enumerate(servo_angles_list):
            result = self.solve(servo1, servo2)
            result['point_index'] = i
            result['servo_angles'] = (servo1, servo2)
            results.append(result)
        
        return results
    
    def get_end_effector_trajectory(self, servo1_range, servo2_fixed):
        """
        Base servo dönerken end-effector yörüngesini hesapla
        
        Args:
            servo1_range: tuple - (start, end, step) Base servo açı aralığı
            servo2_fixed: float - Sabit shoulder açısı
        
        Returns:
            list: [(x, y, z), ...] yörünge noktaları
        """
        start, end, step = servo1_range
        trajectory = []
        
        servo1 = start
        while servo1 <= end:
            result = self.solve(servo1, servo2_fixed)
            if result['success']:
                trajectory.append((result['x'], result['y'], result['z']))
            servo1 += step
        
        return trajectory
    
    def validate_against_inverse(self, x, y, inverse_kinematics):
        """
        İleri kinematik sonucunu ters kinematik ile doğrula
        
        Args:
            x, y: float - Hedef koordinatlar
            inverse_kinematics: InverseKinematics instance
        
        Returns:
            dict: Doğrulama sonucu
        """
        # Ters kinematik ile servo açılarını bul
        ik_result = inverse_kinematics.solve(x, y)
        
        if not ik_result['success']:
            return {
                'success': False,
                'message': 'Ters kinematik çözülemedi'
            }
        
        # İleri kinematik ile geri hesapla
        fk_result = self.solve(ik_result['servo1'], ik_result['servo2'])
        
        if not fk_result['success']:
            return {
                'success': False,
                'message': 'İleri kinematik çözülemedi'
            }
        
        # Hata hesapla
        error_x = abs(fk_result['x'] - x)
        error_y = abs(fk_result['y'] - y)
        total_error = math.sqrt(error_x**2 + error_y**2)
        
        return {
            'success': True,
            'original': (x, y),
            'calculated': (fk_result['x'], fk_result['y']),
            'error_x': round(error_x, 3),
            'error_y': round(error_y, 3),
            'total_error': round(total_error, 3),
            'servo_angles': (ik_result['servo1'], ik_result['servo2']),
            'message': f'Toplam hata: {total_error:.3f} mm'
        }