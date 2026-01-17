"""
Arduino İletişim Protokolü
Servo komutlarını gönderme ve yanıt alma
"""

import time


class ArduinoProtocol:
    """Arduino ile yüksek seviye iletişim protokolü"""
    
    def __init__(self, serial_manager):
        """
        Args:
            serial_manager: SerialManager instance
        """
        self.serial_manager = serial_manager
        self.command_timeout = 2.0
        self.movement_timeout = 5.0
        
        # ✅ PICK & PLACE AYARLARI
        self.z_up_angle = 0        # Z ekseni yukarı (servo2 açısı eklenecek)
        self.z_down_angle = 30     # Z ekseni aşağı (servo2 açısı + bu değer)
        self.gripper_open_angle = 90
        self.gripper_close_angle = 180
    
    def test_connection(self):
        """Bağlantı testi"""
        if not self.serial_manager.is_connected:
            return {
                'success': False,
                'message': 'Seri port bağlı değil'
            }
        
        try:
            self.serial_manager.serial_port.write(b'TEST\n')
            self.serial_manager.serial_port.flush()
            
            time.sleep(0.5)
            
            if self.serial_manager.serial_port.in_waiting > 0:
                response = self.serial_manager.serial_port.readline().decode().strip()
                
                if 'OK' in response:
                    return {
                        'success': True,
                        'message': f'✓ Arduino yanıt verdi: {response}'
                    }
            
            return {
                'success': False,
                'message': '⚠ Arduino yanıt vermedi'
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Test hatası: {str(e)}'
            }
    
    def send_servo_angles(self, servo1, servo2, servo3):
        """
        Servo açılarını gönder
        
        Args:
            servo1: float - 1. servo açısı (0-180)
            servo2: float - 2. servo açısı (0-180)
            servo3: float - 3. servo açısı (0-180)
        
        Returns:
            dict: {'success': bool, 'message': str, 'response': str}
        """
        if not self.serial_manager.is_connected:
            return {
                'success': False,
                'message': 'Seri port bağlı değil',
                'response': ''
            }
        
        try:
            command = f"{servo1:.0f},{servo2:.0f},{servo3:.0f}\n"
            
            self.serial_manager.serial_port.write(command.encode())
            self.serial_manager.serial_port.flush()
            
            time.sleep(0.3)
            
            response = ""
            if self.serial_manager.serial_port.in_waiting > 0:
                response = self.serial_manager.serial_port.readline().decode().strip()
            
            if 'OK' in response or response == "":
                return {
                    'success': True,
                    'message': f'Komut gönderildi: {command.strip()}',
                    'response': response
                }
            elif 'ERROR' in response:
                return {
                    'success': False,
                    'message': f'Arduino hatası: {response}',
                    'response': response
                }
            else:
                return {
                    'success': True,
                    'message': f'Bilinmeyen yanıt: {response}',
                    'response': response
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'Gönderim hatası: {str(e)}',
                'response': ''
            }
    
    def send_movement_sequence(self, angles_list, delay_between_moves=2.0, 
                              callback=None, pick_and_place=False):
        """
        Servo açıları dizisini sırayla gönder
        
        Args:
            angles_list: list of (servo1, servo2, servo3) tuples
            delay_between_moves: float - Hareketler arası bekleme (saniye)
            callback: function(step, total, success, message) - İlerleme callback
            pick_and_place: bool - Pick & Place modu aktif mi?
        
        Returns:
            dict: {
                'success': bool,
                'total_steps': int,
                'completed_steps': int,
                'failed_steps': int
            }
        """
        if not self.serial_manager.is_connected:
            return {
                'success': False,
                'total_steps': len(angles_list),
                'completed_steps': 0,
                'failed_steps': len(angles_list)
            }
        
        total_steps = len(angles_list)
        completed = 0
        failed = 0
        
        for i, (s1, s2, s3) in enumerate(angles_list):
            step_num = i + 1
            
            # ✅ PICK & PLACE MODU
            if pick_and_place:
                success = self._execute_pick_and_place(s1, s2, s3, step_num, 
                                                       total_steps, callback)
            else:
                # Normal hareket
                result = self.send_servo_angles(s1, s2, s3)
                success = result['success']
                
                if callback:
                    callback(step_num, total_steps, success, 
                           f"S1={s1:.0f}° S2={s2:.0f}° S3={s3:.0f}°")
            
            if success:
                completed += 1
            else:
                failed += 1
            
            # Son hareketten sonra bekleme
            if i < len(angles_list) - 1:
                time.sleep(delay_between_moves)
        
        return {
            'success': failed == 0,
            'total_steps': total_steps,
            'completed_steps': completed,
            'failed_steps': failed
        }
    
    def _execute_pick_and_place(self, s1, s2, s3, step_num, total_steps, callback):
        """
        Pick & Place sekansını çalıştır
        
        Sekans:
        1. Gripper aç
        2. Noktaya git (yukarıda)
        3. Aşağı in
        4. Gripper kapat
        5. Yukarı çık
        
        Args:
            s1, s2, s3: Hedef servo açıları
            step_num: Mevcut adım numarası
            total_steps: Toplam adım sayısı
            callback: İlerleme callback fonksiyonu
        
        Returns:
            bool: Başarı durumu
        """
        try:
            # 1. Gripper'ı aç
            result = self.send_servo_angles(s1, s2, self.gripper_open_angle)
            if callback:
                callback(step_num, total_steps, result['success'], 
                        "1/5: Gripper açıldı")
            if not result['success']:
                return False
            time.sleep(0.5)
            
            # 2. Noktaya git (Z yukarıda)
            result = self.send_servo_angles(s1, s2 - self.z_up_angle, 
                                           self.gripper_open_angle)
            if callback:
                callback(step_num, total_steps, result['success'], 
                        "2/5: Noktaya gidildi (yukarıda)")
            if not result['success']:
                return False
            time.sleep(1.0)
            
            # 3. Aşağı in
            result = self.send_servo_angles(s1, s2 + self.z_down_angle, 
                                           self.gripper_open_angle)
            if callback:
                callback(step_num, total_steps, result['success'], 
                        "3/5: Aşağı indi")
            if not result['success']:
                return False
            time.sleep(1.0)
            
            # 4. Gripper'ı kapat
            result = self.send_servo_angles(s1, s2 + self.z_down_angle, 
                                           self.gripper_close_angle)
            if callback:
                callback(step_num, total_steps, result['success'], 
                        "4/5: Gripper kapandı")
            if not result['success']:
                return False
            time.sleep(1.0)
            
            # 5. Yukarı çık
            result = self.send_servo_angles(s1, s2 - self.z_up_angle, 
                                           self.gripper_close_angle)
            if callback:
                callback(step_num, total_steps, result['success'], 
                        "5/5: Yukarı çıkıldı")
            if not result['success']:
                return False
            time.sleep(0.5)
            
            return True
            
        except Exception as e:
            if callback:
                callback(step_num, total_steps, False, f"Hata: {str(e)}")
            return False
    
    def set_pick_and_place_params(self, z_up=0, z_down=30, 
                                  gripper_open=90, gripper_close=180):
        """
        Pick & Place parametrelerini ayarla
        
        Args:
            z_up: int - Z ekseni yukarı offset (derece)
            z_down: int - Z ekseni aşağı offset (derece)
            gripper_open: int - Gripper açık açısı (0-180)
            gripper_close: int - Gripper kapalı açısı (0-180)
        """
        self.z_up_angle = z_up
        self.z_down_angle = z_down
        self.gripper_open_angle = gripper_open
        self.gripper_close_angle = gripper_close