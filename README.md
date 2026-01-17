# 🤖 Robotik Kol Kontrol Sistemi v2.0
## Simulated Annealing Path Optimization

---

## 📖 Proje Açıklaması

2-DOF (2 Serbestlik Dereceli) robot kol için **Simulated Annealing** algoritması ile 
**Traveling Salesman Problem (TSP)** çözümü yapan kontrol sistemi.

### ✨ Özellikler

- ✏️ Manuel koordinat girişi
- 🎲 Rastgele koordinat üretimi
- 🔧 Simulated Annealing ile yol optimizasyonu
- 📊 Gerçek zamanlı görselleştirme
- 🔌 Arduino seri haberleşme
- 📈 Yakınsama analizi
- 🤖 Ters kinematik hesaplama

---

## 🚀 Kurulum

### 1️⃣ Gereksinimler

- Python 3.8+
- Arduino (servo kontrolü için)
- Windows/Linux/macOS

### 2️⃣ Kütüphaneleri Yükle

```bash
pip install -r requirements.txt
```

### Proje Yapısı

```
robotic_arm_control/
│
├── main.py
├── gui.py
├── kinematics.py
├── communication.py
├── optimization.py
├── config.py
└── requirements.txt
```

### 1. `main.py`

Uygulamanın giriş noktasıdır.

```python
from gui import RobotArmGUI

def main():
    app = RobotArmGUI()
    app.run()

if __name__ == "__main__":
    main()
```

### 2. `gui.py`

Bu modül, grafiksel kullanıcı arayüzünü yönetir.

```python
import tkinter as tk
from tkinter import ttk, messagebox
from communication import ArduinoCommunication
from kinematics import RobotKinematics
from optimization import SimulatedAnnealing

class RobotArmGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Robotic Arm Control System")
        self.kinematics = RobotKinematics()
        self.communication = ArduinoCommunication()
        self.optimizer = SimulatedAnnealing()

        self.create_widgets()

    def create_widgets(self):
        # UI öğelerini burada oluşturun
        pass

    def run(self):
        self.root.mainloop()

    def send_coordinates(self):
        # Robot koluna koordinat göndermek için mantık
        pass

    def optimize_path(self):
        # Yolun Simulated Annealing ile optimize edilmesi için mantık
        pass
```

### 3. `kinematics.py`

Bu modül, robot kolu için kinematik hesaplamaları yönetir.

```python
import math

class RobotKinematics:
    def __init__(self, L1=50, L2=130):
        self.L1 = L1
        self.L2 = L2

    def inverse_kinematics(self, x, y, h):
        # Ters kinematik hesaplamaları burada uygulayın
        pass

    def forward_kinematics(self, servo1, servo2):
        # İleri kinematik hesaplamaları burada uygulayın
        pass
```

### 4. `communication.py`

Bu modül, mikrodenetleyici ile seri haberleşmeyi yönetir.

```python
import serial
import serial.tools.list_ports
import time

class ArduinoCommunication:
    def __init__(self):
        self.port = None
        self.connection_active = False

    def list_ports(self):
        # Mevcut COM portlarını listele
        return [port.device for port in serial.tools.list_ports.comports()]

    def connect(self, port_name, baudrate=9600):
        # Arduino'ya bağlan
        self.port = serial.Serial(port_name, baudrate, timeout=1)
        time.sleep(2)
        self.connection_active = True

    def disconnect(self):
        # Arduino'dan bağlantıyı kes
        if self.port and self.port.is_open:
            self.port.close()
            self.connection_active = False

    def send_data(self, servo1, servo2):
        # Servo açılarını Arduino'ya gönder
        if self.connection_active:
            data = f"{servo1},{servo2}\n"
            self.port.write(data.encode('utf-8'))
```

### 5. `optimization.py`

Bu modül, yol optimizasyonu için Simulated Annealing algoritmasını uygular.

```python
import random
import math

class SimulatedAnnealing:
    def __init__(self, initial_temp=1000, cooling_rate=0.95):
        self.initial_temp = initial_temp
        self.cooling_rate = cooling_rate

    def optimize(self, path):
        # Simulated Annealing algoritmasını burada uygulayın
        pass

    def cost_function(self, path):
        # Yol için bir maliyet fonksiyonu tanımlayın
        pass
```

### 6. `config.py`

Bu modül, yapılandırma ayarları için kullanılabilir.

```python
# Robot kolu için yapılandırma ayarları
BAUDRATE = 9600
DEFAULT_PORT = "COM3"
```

### 7. `requirements.txt`

Gerekli paketleri listeleyin.

```
pyserial
tkinter
```

### Uygulama Adımları

1. **Kinematik**: `kinematics.py` dosyasında ters ve ileri kinematiği uygulayın.
2. **İletişim**: `communication.py` dosyasında Arduino'ya bağlanma ve veri gönderme yöntemlerini uygulayın.
3. **Optimizasyon**: `optimization.py` dosyasında Simulated Annealing algoritmasını ve maliyet fonksiyonunu uygulayın.
4. **GUI**: `gui.py` dosyasında kullanıcıların koordinatları manuel veya otomatik olarak girmesine izin veren kullanıcı arayüzünü oluşturun ve optimize edilmiş yolu görüntüleyin.
5. **Entegrasyon**: Tüm modülleri `main.py` dosyasında entegre ederek uyumlu bir uygulama oluşturun.

### Projeyi Çalıştırma

1. Gerekli paketleri `pip install -r requirements.txt` komutuyla yükleyin.
2. Robot kolunu USB aracılığıyla bilgisayara bağlayın.
3. Uygulamayı `python main.py` komutuyla çalıştırın.

Bu modüler yaklaşım, robot kol kontrol sisteminin bakımını ve ölçeklenebilirliğini kolaylaştırır. Her modül bağımsız olarak geliştirilebilir ve test edilebilir, bu da genel projeyi yönetmeyi kolaylaştırır.