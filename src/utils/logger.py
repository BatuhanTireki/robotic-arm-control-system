"""
Loglama Sistemi
Sistem olaylarını kaydetme ve görüntüleme
"""

import os
from datetime import datetime


class Logger:
    """
    Sistem log yöneticisi
    Hem dosyaya hem de konsola log yazmayı destekler
    """
    
    def __init__(self, log_file=None, console_output=True):
        """
        Args:
            log_file: str - Log dosyası yolu (None ise otomatik oluşturulur)
            console_output: bool - Konsola yazdır
        """
        self.console_output = console_output
        
        # Log dosyası
        if log_file is None:
            # logs klasörünü oluştur
            log_dir = "logs"
            if not os.path.exists(log_dir):
                os.makedirs(log_dir)
            
            # Tarih bazlı dosya adı
            timestamp = datetime.now().strftime("%Y%m%d")
            log_file = os.path.join(log_dir, f"system_log_{timestamp}.txt")
        
        self.log_file = log_file
        
        # Log seviyesi
        self.levels = {
            'DEBUG': 0,
            'INFO': 1,
            'WARNING': 2,
            'ERROR': 3,
            'CRITICAL': 4
        }
        self.min_level = self.levels['INFO']
        
        # İlk log mesajı
        self._write_header()
    
    def _write_header(self):
        """Log dosyasına başlık yaz"""
        header = f"""
{'='*80}
ROBOTİK KOL KONTROL SİSTEMİ - LOG BAŞLATILDI
Tarih: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
{'='*80}
"""
        self._write_to_file(header)
    
    def _write_to_file(self, message):
        """Dosyaya yaz"""
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(message + '\n')
        except Exception as e:
            print(f"❌ Log yazma hatası: {e}")
    
    def _format_message(self, level, message):
        """Log mesajını formatla"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"[{timestamp}] [{level:8s}] {message}"
    
    def log(self, level, message):
        """
        Log mesajı yaz
        
        Args:
            level: str - 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'
            message: str - Log mesajı
        """
        if self.levels.get(level, 0) < self.min_level:
            return
        
        formatted = self._format_message(level, message)
        
        # Konsola yaz
        if self.console_output:
            if level == 'ERROR' or level == 'CRITICAL':
                print(f"❌ {formatted}")
            elif level == 'WARNING':
                print(f"⚠ {formatted}")
            else:
                print(formatted)
        
        # Dosyaya yaz
        self._write_to_file(formatted)
    
    def debug(self, message):
        """DEBUG seviye log"""
        self.log('DEBUG', message)
    
    def info(self, message):
        """INFO seviye log"""
        self.log('INFO', message)
    
    def warning(self, message):
        """WARNING seviye log"""
        self.log('WARNING', message)
    
    def error(self, message):
        """ERROR seviye log"""
        self.log('ERROR', message)
    
    def critical(self, message):
        """CRITICAL seviye log"""
        self.log('CRITICAL', message)
    
    def set_level(self, level):
        """
        Minimum log seviyesi ayarla
        
        Args:
            level: str - 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'
        """
        if level in self.levels:
            self.min_level = self.levels[level]
            self.info(f"Log seviyesi ayarlandı: {level}")
    
    def get_log_file_path(self):
        """Log dosyası yolunu döndür"""
        return self.log_file
    
    def clear_logs(self):
        """Log dosyasını temizle"""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write("")
            self._write_header()
            self.info("Log dosyası temizlendi")
        except Exception as e:
            self.error(f"Log temizleme hatası: {e}")