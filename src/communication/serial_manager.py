"""
Seri Port Yöneticisi
Arduino ile seri haberleşme yönetimi
"""

import serial
import serial.tools.list_ports
import time


class SerialManager:
    """
    Seri Port İletişim Yöneticisi
    """
    
    def __init__(self):
        """Seri port bağlantı yöneticisi"""
        self.serial_connection = None
        self.is_connected = False
        self.port_name = None
        self.baudrate = 9600
    
    def list_available_ports(self):
        """
        Mevcut seri portları listele
        
        Returns:
            list: [(port_name, description), ...]
        """
        ports = serial.tools.list_ports.comports()
        return [(port.device, port.description) for port in ports]
    
    def connect(self, port_name, baudrate=9600, timeout=1.0):
        """
        Seri porta bağlan
        
        Args:
            port_name: str - Port adı (örn: 'COM3', '/dev/ttyUSB0')
            baudrate: int - İletişim hızı (baud)
            timeout: float - Okuma timeout (saniye)
        
        Returns:
            dict: {'success': bool, 'message': str}
        """
        try:
            if self.is_connected:
                self.disconnect()
            
            self.serial_connection = serial.Serial(
                port=port_name,
                baudrate=baudrate,
                timeout=timeout,
                write_timeout=timeout
            )
            
            # Arduino'nun reset olması için bekle
            time.sleep(2)
            
            # Bağlantı testi
            self.serial_connection.reset_input_buffer()
            self.serial_connection.reset_output_buffer()
            
            self.is_connected = True
            self.port_name = port_name
            self.baudrate = baudrate
            
            return {
                'success': True,
                'message': f'✓ {port_name} portuna bağlanıldı (Baudrate: {baudrate})'
            }
            
        except serial.SerialException as e:
            self.is_connected = False
            return {
                'success': False,
                'message': f'❌ Bağlantı hatası: {str(e)}'
            }
        
        except Exception as e:
            self.is_connected = False
            return {
                'success': False,
                'message': f'❌ Beklenmeyen hata: {str(e)}'
            }
    
    def disconnect(self):
        """
        Seri port bağlantısını kes
        
        Returns:
            dict: {'success': bool, 'message': str}
        """
        try:
            if self.serial_connection and self.serial_connection.is_open:
                self.serial_connection.close()
            
            self.is_connected = False
            self.serial_connection = None
            
            return {
                'success': True,
                'message': '✓ Bağlantı kesildi'
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'❌ Bağlantı kesme hatası: {str(e)}'
            }
    
    def send_data(self, data):
        """
        Veri gönder
        
        Args:
            data: str - Gönderilecek veri
        
        Returns:
            dict: {'success': bool, 'message': str}
        """
        if not self.is_connected:
            return {
                'success': False,
                'message': '❌ Bağlantı yok!'
            }
        
        try:
            # Veriyi encode et ve gönder
            self.serial_connection.write((data + '\n').encode('utf-8'))
            self.serial_connection.flush()
            
            return {
                'success': True,
                'message': f'✓ Veri gönderildi: {data}'
            }
            
        except serial.SerialTimeoutException:
            return {
                'success': False,
                'message': '❌ Gönderim timeout!'
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'❌ Gönderim hatası: {str(e)}'
            }
    
    def read_line(self, timeout=1.0):
        """
        Satır oku (\\n'e kadar)
        
        Args:
            timeout: float - Okuma timeout
        
        Returns:
            dict: {'success': bool, 'data': str, 'message': str}
        """
        if not self.is_connected:
            return {
                'success': False,
                'data': None,
                'message': '❌ Bağlantı yok!'
            }
        
        try:
            # Timeout ayarla
            old_timeout = self.serial_connection.timeout
            self.serial_connection.timeout = timeout
            
            # Satır oku
            line = self.serial_connection.readline().decode('utf-8').strip()
            
            # Eski timeout'u geri yükle
            self.serial_connection.timeout = old_timeout
            
            if line:
                return {
                    'success': True,
                    'data': line,
                    'message': '✓ Veri okundu'
                }
            else:
                return {
                    'success': False,
                    'data': None,
                    'message': '⚠ Timeout - veri yok'
                }
            
        except Exception as e:
            return {
                'success': False,
                'data': None,
                'message': f'❌ Okuma hatası: {str(e)}'
            }
    
    def send_and_wait_response(self, data, timeout=2.0):
        """
        Veri gönder ve yanıt bekle
        
        Args:
            data: str - Gönderilecek veri
            timeout: float - Yanıt bekleme süresi
        
        Returns:
            dict: {'success': bool, 'response': str, 'message': str}
        """
        # Veri gönder
        send_result = self.send_data(data)
        if not send_result['success']:
            return {
                'success': False,
                'response': None,
                'message': send_result['message']
            }
        
        # Yanıt bekle
        time.sleep(0.1)  # Küçük gecikme
        read_result = self.read_line(timeout)
        
        return {
            'success': read_result['success'],
            'response': read_result['data'],
            'message': read_result['message']
        }
    
    def get_status(self):
        """
        Bağlantı durumunu al
        
        Returns:
            dict: Durum bilgileri
        """
        return {
            'is_connected': self.is_connected,
            'port_name': self.port_name,
            'baudrate': self.baudrate,
            'is_open': self.serial_connection.is_open if self.serial_connection else False
        }