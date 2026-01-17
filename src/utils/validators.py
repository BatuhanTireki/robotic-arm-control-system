"""
Veri Doğrulama Araçları
Kullanıcı girdilerini ve sistem verilerini doğrular
"""

import math


class Validators:
    """
    Veri doğrulama fonksiyonları
    """
    
    @staticmethod
    def validate_coordinate(x, y, x_min, x_max, y_min, y_max):
        """
        Koordinat geçerliliği kontrolü
        
        Args:
            x, y: float - Koordinatlar
            x_min, x_max, y_min, y_max: float - Sınırlar
        
        Returns:
            dict: {'valid': bool, 'message': str}
        """
        try:
            x = float(x)
            y = float(y)
            
            if not (x_min <= x <= x_max):
                return {
                    'valid': False,
                    'message': f'X koordinatı sınır dışı: {x} (aralık: {x_min}-{x_max})'
                }
            
            if not (y_min <= y <= y_max):
                return {
                    'valid': False,
                    'message': f'Y koordinatı sınır dışı: {y} (aralık: {y_min}-{y_max})'
                }
            
            return {'valid': True, 'message': 'Geçerli koordinat'}
            
        except ValueError:
            return {'valid': False, 'message': 'Geçersiz sayı formatı'}
    
    @staticmethod
    def validate_servo_angle(angle, min_angle=0, max_angle=180):
        """
        Servo açısı geçerliliği kontrolü
        
        Args:
            angle: float - Servo açısı
            min_angle, max_angle: float - Açı sınırları
        
        Returns:
            dict: {'valid': bool, 'message': str}
        """
        try:
            angle = float(angle)
            
            if not (min_angle <= angle <= max_angle):
                return {
                    'valid': False,
                    'message': f'Servo açısı sınır dışı: {angle}° (aralık: {min_angle}°-{max_angle}°)'
                }
            
            return {'valid': True, 'message': 'Geçerli servo açısı'}
            
        except ValueError:
            return {'valid': False, 'message': 'Geçersiz açı formatı'}
    
    @staticmethod
    def validate_coordinates_list(coordinates, min_points=2, max_points=100):
        """
        Koordinat listesi geçerliliği
        
        Args:
            coordinates: list - [(x, y), ...]
            min_points, max_points: int - Nokta sayısı sınırları
        
        Returns:
            dict: {'valid': bool, 'message': str}
        """
        if not isinstance(coordinates, list):
            return {'valid': False, 'message': 'Koordinatlar liste olmalı'}
        
        if len(coordinates) < min_points:
            return {
                'valid': False,
                'message': f'En az {min_points} nokta gerekli (mevcut: {len(coordinates)})'
            }
        
        if len(coordinates) > max_points:
            return {
                'valid': False,
                'message': f'En fazla {max_points} nokta olabilir (mevcut: {len(coordinates)})'
            }
        
        # Her koordinatı kontrol et
        for i, coord in enumerate(coordinates):
            if not isinstance(coord, (tuple, list)) or len(coord) != 2:
                return {
                    'valid': False,
                    'message': f'P{i} geçersiz format (tuple/list ve 2 eleman olmalı)'
                }
            
            try:
                x, y = float(coord[0]), float(coord[1])
                if math.isnan(x) or math.isnan(y) or math.isinf(x) or math.isinf(y):
                    return {
                        'valid': False,
                        'message': f'P{i} geçersiz sayı: ({coord[0]}, {coord[1]})'
                    }
            except (ValueError, TypeError):
                return {
                    'valid': False,
                    'message': f'P{i} sayıya dönüştürülemedi: ({coord[0]}, {coord[1]})'
                }
        
        return {'valid': True, 'message': f'{len(coordinates)} nokta geçerli'}
    
    @staticmethod
    def validate_sa_parameters(T0, alpha, T_min, iterations_per_temp):
        """
        Simulated Annealing parametrelerini doğrula
        
        Args:
            T0: float - Başlangıç sıcaklığı
            alpha: float - Soğuma katsayısı
            T_min: float - Minimum sıcaklık
            iterations_per_temp: int - İterasyon sayısı
        
        Returns:
            dict: {'valid': bool, 'message': str}
        """
        errors = []
        
        try:
            T0 = float(T0)
            if T0 <= 0:
                errors.append("T0 pozitif olmalı")
        except ValueError:
            errors.append("T0 geçersiz sayı")
        
        try:
            alpha = float(alpha)
            if not (0 < alpha < 1):
                errors.append("alpha (0, 1) aralığında olmalı")
        except ValueError:
            errors.append("alpha geçersiz sayı")
        
        try:
            T_min = float(T_min)
            if T_min <= 0:
                errors.append("T_min pozitif olmalı")
            if T_min >= T0:
                errors.append("T_min < T0 olmalı")
        except ValueError:
            errors.append("T_min geçersiz sayı")
        
        try:
            iterations_per_temp = int(iterations_per_temp)
            if iterations_per_temp < 1:
                errors.append("iterations_per_temp >= 1 olmalı")
        except ValueError:
            errors.append("iterations_per_temp geçersiz sayı")
        
        if errors:
            return {'valid': False, 'message': '; '.join(errors)}
        
        return {'valid': True, 'message': 'SA parametreleri geçerli'}
    
    @staticmethod
    def validate_port_name(port_name):
        """
        Seri port adı geçerliliği
        
        Args:
            port_name: str - Port adı
        
        Returns:
            dict: {'valid': bool, 'message': str}
        """
        if not port_name:
            return {'valid': False, 'message': 'Port adı boş olamaz'}
        
        if not isinstance(port_name, str):
            return {'valid': False, 'message': 'Port adı string olmalı'}
        
        # Windows: COMx
        # Linux: /dev/ttyUSBx, /dev/ttyACMx
        valid_prefixes = ['COM', '/dev/tty']
        
        if not any(port_name.startswith(prefix) for prefix in valid_prefixes):
            return {
                'valid': False,
                'message': f'Geçersiz port formatı (örn: COM3, /dev/ttyUSB0)'
            }
        
        return {'valid': True, 'message': 'Geçerli port adı'}