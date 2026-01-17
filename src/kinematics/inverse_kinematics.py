"""
Ters Kinematik Çözücü
2-DOF robot kol için ters kinematik hesaplamaları
"""

import math


class InverseKinematics:
    """
    2-DOF Robot Kol Ters Kinematik Çözücü
    
    Geometrik Yaklaşım:
    - Verilen (x, y, z) hedef pozisyonu için
    - Servo açılarını (θ1, θ2) hesaplar
    
    Matematiksel Model:
    - θ1: Base (taban) açısı - XY düzleminde rotasyon
    - θ2: Shoulder (omuz) açısı - Kolun açılma açısı
    """
    
    def __init__(self, L1, L2):
        """
        Args:
            L1: float - İlk eklem uzunluğu (mm)
            L2: float - İkinci eklem uzunluğu (mm)
        """
        self.L1 = L1
        self.L2 = L2
    
    def solve(self, x, y, z=0):
        """
        Ters kinematik çözümü
        
        Matematiksel Formülasyon:
        -------------------------
        1. Base açısı (θ1):
           θ1 = atan2(y, x)
        
        2. Hedef yarıçap:
           r = √(x² + y²)
        
        3. Shoulder açısı (θ2):
           cos(θ2) = (r - L1) / L2
           θ2 = acos((r - L1) / L2)
        
        Args:
            x: float - X koordinatı (mm)
            y: float - Y koordinatı (mm)
            z: float - Z koordinatı (mm) - kullanılmıyor (2-DOF)
        
        Returns:
            dict: {
                'success': bool,
                'servo1': float (derece),
                'servo2': float (derece),
                'message': str
            }
        """
        try:
            # 1. Base açısı (θ1) - XY düzleminde
            theta1_rad = math.atan2(y, x)
            theta1_deg = math.degrees(theta1_rad)
            
            # 2. Hedef noktaya olan yarıçap
            r = math.sqrt(x**2 + y**2)
            
            # 3. Erişilebilirlik kontrolü
            min_reach = abs(self.L1 - self.L2)
            max_reach = self.L1 + self.L2
            
            if r < min_reach:
                return {
                    'success': False,
                    'servo1': None,
                    'servo2': None,
                    'message': f'Hedef çok yakın! Min erişim: {min_reach:.1f}mm, Hedef: {r:.1f}mm'
                }
            
            if r > max_reach:
                return {
                    'success': False,
                    'servo1': None,
                    'servo2': None,
                    'message': f'Hedef çok uzak! Max erişim: {max_reach:.1f}mm, Hedef: {r:.1f}mm'
                }
            
            # 4. Shoulder açısı (θ2) hesaplama
            # r = L1 + L2*cos(θ2)
            # cos(θ2) = (r - L1) / L2
            
            cos_theta2 = (r - self.L1) / self.L2
            
            # Numerik stabilite kontrolü
            if cos_theta2 < -1:
                cos_theta2 = -1
            elif cos_theta2 > 1:
                cos_theta2 = 1
            
            theta2_rad = math.acos(cos_theta2)
            theta2_deg = math.degrees(theta2_rad)
            
            # 5. Servo açılarına dönüştür (0-180° aralığına)
            # Servo1: Base rotation
            servo1 = theta1_deg + 90  # -90° ~ +90° → 0° ~ 180°
            
            # Servo2: Shoulder angle
            servo2 = 90 - theta2_deg  # 0° ~ 180° (ters yönde)
            
            # 6. Servo limitleri kontrolü
            if not (0 <= servo1 <= 180):
                return {
                    'success': False,
                    'servo1': None,
                    'servo2': None,
                    'message': f'Servo1 limit dışı: {servo1:.1f}° (0-180° olmalı)'
                }
            
            if not (0 <= servo2 <= 180):
                return {
                    'success': False,
                    'servo1': None,
                    'servo2': None,
                    'message': f'Servo2 limit dışı: {servo2:.1f}° (0-180° olmalı)'
                }
            
            return {
                'success': True,
                'servo1': round(servo1, 2),
                'servo2': round(servo2, 2),
                'message': 'Başarılı',
                'theta1': round(theta1_deg, 2),
                'theta2': round(theta2_deg, 2),
                'reach': round(r, 2)
            }
            
        except ValueError as e:
            return {
                'success': False,
                'servo1': None,
                'servo2': None,
                'message': f'Matematiksel hata: {str(e)}'
            }
        
        except Exception as e:
            return {
                'success': False,
                'servo1': None,
                'servo2': None,
                'message': f'Beklenmeyen hata: {str(e)}'
            }
    
    def solve_multiple(self, coordinates):
        """
        Birden fazla koordinat için ters kinematik çöz
        
        Args:
            coordinates: list - [(x1, y1), (x2, y2), ...]
        
        Returns:
            list: [result1, result2, ...] - Her biri solve() sonucu
        """
        results = []
        for i, (x, y) in enumerate(coordinates):
            result = self.solve(x, y)
            result['point_index'] = i
            result['coordinates'] = (x, y)
            results.append(result)
        
        return results
    
    def get_workspace_limits(self):
        """
        Çalışma alanı limitlerini döndür
        
        Returns:
            dict: {
                'min_radius': float,
                'max_radius': float,
                'min_angle': float,
                'max_angle': float
            }
        """
        return {
            'min_radius': abs(self.L1 - self.L2),
            'max_radius': self.L1 + self.L2,
            'min_angle': 0.0,
            'max_angle': 360.0
        }
    
    def is_reachable(self, x, y):
        """
        Hedef noktanın erişilebilir olup olmadığını kontrol et
        
        Args:
            x, y: float - Koordinatlar
        
        Returns:
            bool: Erişilebilir ise True
        """
        r = math.sqrt(x**2 + y**2)
        min_reach = abs(self.L1 - self.L2)
        max_reach = self.L1 + self.L2
        
        return min_reach <= r <= max_reach


class InverseKinematicsWithHeight(InverseKinematics):
    """
    Yükseklik (h) parametresi ile genişletilmiş ters kinematik
    
    Kullanım: Hedef noktanın zeminden yüksekliği de kontrol edilebilir
    """
    
    def solve_with_height(self, x, y, h):
        """
        Yükseklik dahil ters kinematik
        
        Args:
            x, y: float - XY koordinatları (mm)
            h: float - Yükseklik (mm)
        
        Returns:
            dict: Çözüm sonucu
        """
        try:
            # Base açısı
            theta1_rad = math.atan2(y, x)
            theta1_deg = math.degrees(theta1_rad)
            
            # XY düzlemindeki yarıçap
            r_xy = math.sqrt(x**2 + y**2)
            
            # 3D uzaydaki gerçek mesafe
            r_3d = math.sqrt(r_xy**2 + h**2)
            
            # Erişim kontrolü
            min_reach = abs(self.L1 - self.L2)
            max_reach = self.L1 + self.L2
            
            if r_3d < min_reach or r_3d > max_reach:
                return {
                    'success': False,
                    'servo1': None,
                    'servo2': None,
                    'message': f'Hedef erişim dışı: {r_3d:.1f}mm (aralık: {min_reach:.1f}-{max_reach:.1f}mm)'
                }
            
            # Yükseklik açısı
            phi = math.atan2(h, r_xy)
            
            # Kosinüs teoremi ile θ2
            cos_theta2 = (r_3d**2 - self.L1**2 - self.L2**2) / (2 * self.L1 * self.L2)
            cos_theta2 = max(-1, min(1, cos_theta2))
            
            theta2_rad = math.acos(cos_theta2)
            theta2_deg = math.degrees(theta2_rad)
            
            # Servo açıları
            servo1 = theta1_deg + 90
            servo2 = 90 - theta2_deg + math.degrees(phi)
            
            # Limit kontrolü
            if not (0 <= servo1 <= 180 and 0 <= servo2 <= 180):
                return {
                    'success': False,
                    'servo1': None,
                    'servo2': None,
                    'message': 'Servo limitleri aşıldı'
                }
            
            return {
                'success': True,
                'servo1': round(servo1, 2),
                'servo2': round(servo2, 2),
                'message': 'Başarılı (yükseklik dahil)',
                'height': h,
                'reach_3d': round(r_3d, 2)
            }
            
        except Exception as e:
            return {
                'success': False,
                'servo1': None,
                'servo2': None,
                'message': f'Hata: {str(e)}'
            }