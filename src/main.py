"""
ROBOTİK KOL KONTROL SİSTEMİ - ANA PROGRAM
Simulated Annealing Path Optimization ile 2-DOF Robot Kol Kontrolü

Özellikler:
- Manuel ve rastgele koordinat girişi
- Simulated Annealing ile TSP optimizasyonu
- Ters kinematik hesaplama
- Arduino seri haberleşme
- Gerçek zamanlı görselleştirme
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os
import signal

# Modül yolunu ekle
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import MainWindow


def signal_handler(sig, frame):
    """
    Ctrl+C yakalandığında temiz çıkış
    """
    print("\n\n" + "="*80)
    print("⚠️  Program kullanıcı tarafından sonlandırıldı (Ctrl+C)")
    print("="*80)
    sys.exit(0)


def main():
    """Ana program başlatma fonksiyonu"""
    
    # Ctrl+C handler'ı kaydet
    signal.signal(signal.SIGINT, signal_handler)
    
    print("="*80)
    print("🤖 ROBOTİK KOL KONTROL SİSTEMİ v2.0")
    print("   Simulated Annealing Path Optimization")
    print("="*80)
    print()
    print("📦 Modüller yükleniyor...")
    
    try:
        # Tkinter root
        root = tk.Tk()
        
        # Pencere ikonunu ayarla (varsa)
        try:
            icon_path = os.path.join(os.path.dirname(__file__), 'assets', 'icon.ico')
            if os.path.exists(icon_path):
                root.iconbitmap(icon_path)
        except:
            pass  # İkon yoksa devam et
        
        print("✓ Tkinter başlatıldı")
        
        # Ana pencere
        app = MainWindow(root)
        
        print("✓ GUI bileşenleri yüklendi")
        print("✓ Arduino protokolü hazır")
        print("✓ Kinematik motor hazır")
        print("✓ Optimizasyon motoru hazır")
        print()
        print("="*80)
        print("✅ SİSTEM HAZIR - Kullanıma hazır!")
        print("="*80)
        print()
        print("💡 İpuçları:")
        print("   • Koordinatları manuel girin veya rastgele oluşturun")
        print("   • 'Optimize Et' ile en kısa yolu bulun")
        print("   • Arduino'yu bağlayın ve komutları gönderin")
        print("   • Gripper'ı manuel kontrol edebilirsiniz")
        print()
        print("🔴 Çıkış için: Pencereyi kapatın veya Ctrl+C kullanın")
        print("="*80)
        print()
        
        # Ana döngü
        try:
            root.mainloop()
        except KeyboardInterrupt:
            print("\n\n⚠️  Klavye kesintisi algılandı...")
            raise
        
        # Normal çıkış
        print("\n" + "="*80)
        print("✅ Program normal şekilde sonlandırıldı")
        print("="*80)
        
    except KeyboardInterrupt:
        print("\n" + "="*80)
        print("⚠️  Program kullanıcı tarafından durduruldu")
        print("="*80)
        sys.exit(0)
        
    except Exception as e:
        print(f"\n\n{'='*80}")
        print("❌ KRİTİK HATA")
        print("="*80)
        print(f"Hata Türü: {type(e).__name__}")
        print(f"Hata Mesajı: {str(e)}")
        print("="*80)
        
        import traceback
        print("\n📋 Detaylı Hata İzleme:")
        print("-"*80)
        traceback.print_exc()
        print("-"*80)
        
        messagebox.showerror(
            "Kritik Hata", 
            f"Program başlatılamadı!\n\n"
            f"Hata: {type(e).__name__}\n"
            f"Mesaj: {str(e)}\n\n"
            f"Lütfen konsol çıktısını kontrol edin."
        )
        sys.exit(1)
    
    finally:
        # Temizlik işlemleri
        print("\n🧹 Temizlik yapılıyor...")
        try:
            if 'app' in locals() and hasattr(app, 'serial_manager'):
                if app.serial_manager.is_connected:
                    print("   • Seri port bağlantısı kapatılıyor...")
                    app.serial_manager.disconnect()
                    print("   ✓ Seri port kapatıldı")
        except:
            pass
        
        print("✓ Temizlik tamamlandı")
        print("\n👋 Görüşmek üzere!\n")


if __name__ == "__main__":
    # Python versiyonu kontrolü
    if sys.version_info < (3, 7):
        print("❌ HATA: Python 3.7 veya üzeri gereklidir!")
        print(f"   Mevcut versiyon: Python {sys.version}")
        sys.exit(1)
    
    # Gerekli modülleri kontrol et
    required_modules = {
        'tkinter': 'tkinter (GUI için)',
        'numpy': 'numpy (sayısal hesaplamalar)',
        'matplotlib': 'matplotlib (görselleştirme)',
        'serial': 'pyserial (Arduino iletişimi)'
    }
    
    missing_modules = []
    for module, description in required_modules.items():
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(description)
    
    if missing_modules:
        print("="*80)
        print("❌ EKSİK MODÜLLER TESPİT EDİLDİ")
        print("="*80)
        print("\nAşağıdaki Python kütüphaneleri yüklü değil:")
        for i, module in enumerate(missing_modules, 1):
            print(f"   {i}. {module}")
        print("\nYüklemek için:")
        print("   pip install numpy matplotlib pyserial")
        print("="*80)
        sys.exit(1)
    
    # Programı başlat
    main()