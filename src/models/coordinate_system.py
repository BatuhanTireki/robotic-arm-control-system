"""
Koordinat Sistemi Sınıfı
Farklı koordinat sistemleri arası dönüşüm ve validasyon
"""

import math
import numpy as np


class CoordinateSystem:
    """
    Koordinat sistemi dönüşümleri ve validasyon işlemleri
    """
    
    @staticmethod
    def cartesian_to_polar(x, y):
        """
        Kartezyen koordinatları polar koordinatlara dönüştür
        
        Args:
            x, y: float - Kartezyen koordinatlar
        
        Returns:
            tuple: (r, theta) - Polar koordinatlar
                   r: yarıçap (mm)
                   theta: açı (derece)
        """
        r = math.sqrt(x**2 + y**2)
        theta = math.degrees(math.atan2(y, x))
        return r, theta
    
    @staticmethod
    def polar_to_cartesian(r, theta):
        """
        Polar koordinatları kartezyen koordinatlara dönüştür
        
        Args:
            r: float - Yarıçap (mm)
            theta: float - Açı (derece)
        
        Returns:
            tuple: (x, y) - Kartezyen koordinatlar
        """
        theta_rad = math.radians(theta)
        x = r * math.cos(theta_rad)
        y = r * math.sin(theta_rad)
        return x, y
    
    @staticmethod
    def calculate_distance(point1, point2):
        """
        İki nokta arası Öklid mesafesini hesapla
        
        Args:
            point1: tuple (x1, y1)
            point2: tuple (x2, y2)
        
        Returns:
            float: Mesafe (mm)
        """
        x1, y1 = point1
        x2, y2 = point2
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    
    @staticmethod
    def calculate_angle_between_vectors(v1, v2):
        """
        İki vektör arasındaki açıyı hesapla
        
        Args:
            v1, v2: tuple - Vektörler (x, y)
        
        Returns:
            float: Açı (derece)
        """
        dot_product = v1[0] * v2[0] + v1[1] * v2[1]
        mag_v1 = math.sqrt(v1[0]**2 + v1[1]**2)
        mag_v2 = math.sqrt(v2[0]**2 + v2[1]**2)
        
        if mag_v1 == 0 or mag_v2 == 0:
            return 0.0
        
        cos_angle = dot_product / (mag_v1 * mag_v2)
        cos_angle = max(-1, min(1, cos_angle))  # Clamp [-1, 1]
        
        angle_rad = math.acos(cos_angle)
        return math.degrees(angle_rad)
    
    @staticmethod
    def normalize_angle(angle):
        """
        Açıyı 0-360 derece aralığına normalize et
        
        Args:
            angle: float - Açı (derece)
        
        Returns:
            float: Normalize edilmiş açı [0, 360)
        """
        while angle < 0:
            angle += 360
        while angle >= 360:
            angle -= 360
        return angle
    
    @staticmethod
    def validate_coordinates(x, y, x_min, x_max, y_min, y_max):
        """
        Koordinatların sınırlar içinde olup olmadığını kontrol et
        
        Args:
            x, y: float - Koordinatlar
            x_min, x_max, y_min, y_max: float - Sınırlar
        
        Returns:
            bool: Geçerli ise True
        """
        return x_min <= x <= x_max and y_min <= y <= y_max
    
    @staticmethod
    def interpolate_path(start, end, num_points):
        """
        İki nokta arasında doğrusal interpolasyon yap
        
        Args:
            start: tuple (x1, y1)
            end: tuple (x2, y2)
            num_points: int - Ara nokta sayısı
        
        Returns:
            list: [(x, y), ...] ara noktalar
        """
        if num_points < 2:
            return [start, end]
        
        x_start, y_start = start
        x_end, y_end = end
        
        x_vals = np.linspace(x_start, x_end, num_points)
        y_vals = np.linspace(y_start, y_end, num_points)
        
        return list(zip(x_vals, y_vals))
    
    @staticmethod
    def calculate_bounding_box(points):
        """
        Noktalar kümesinin sınırlayıcı kutusunu hesapla
        
        Args:
            points: list - [(x, y), ...]
        
        Returns:
            dict: {'x_min', 'x_max', 'y_min', 'y_max'}
        """
        if not points:
            return None
        
        x_coords = [p[0] for p in points]
        y_coords = [p[1] for p in points]
        
        return {
            'x_min': min(x_coords),
            'x_max': max(x_coords),
            'y_min': min(y_coords),
            'y_max': max(y_coords)
        }