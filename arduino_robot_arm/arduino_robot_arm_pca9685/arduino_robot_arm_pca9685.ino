/*
 * ROBOTİK KOL KONTROL SİSTEMİ - ARDUINO KODU
 * PCA9685 PWM Sürücü ile 2-DOF Robot Kol + Gripper
 * 
 * Donanım:
 * - Arduino (Uno/Mega/Nano)
 * - PCA9685 16-Channel PWM Driver
 * - 3x Servo Motor
 *   - Channel 0: Shoulder (Omuz)
 *   - Channel 1: Elbow (Dirsek)
 *   - Channel 2: Gripper (Tutucu)
 * 
 * İletişim Protokolü:
 * - Baud Rate: 9600
 * - Format: "angle1,angle2,angle3\n"
 * - Örnek: "90,45,180\n"
 * 
 * Komutlar:
 * - "TEST\n" -> Bağlantı testi
 * - "angle1,angle2,angle3\n" -> Servo kontrolü
 */

#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// ============================================================
// PCA9685 KONFIGÜRASYONU
// ============================================================
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

// PCA9685 I2C adresi (varsayılan: 0x40)
#define PCA9685_ADDRESS 0x40

// PWM frekansı (servo'lar için genellikle 50Hz)
#define SERVO_FREQ 50

// ============================================================
// SERVO KANAL TANIMLARI
// ============================================================
#define SERVO_SHOULDER  0  // Omuz (0. kanal)
#define SERVO_ELBOW     1  // Dirsek (1. kanal)
#define SERVO_GRIPPER   2  // Tutucu (2. kanal)

// ============================================================
// SERVO AÇISI - PWM PULSE DÖNÜŞÜMÜ
// ============================================================
// SG90/MG90S Servo için tipik değerler:
// 0°   -> ~150 (1ms pulse)
// 90°  -> ~375 (1.5ms pulse)
// 180° -> ~600 (2ms pulse)

#define SERVOMIN  150  // Minimum pulse (0°)
#define SERVOMAX  600  // Maximum pulse (180°)

// ============================================================
// SERVO LİMİTLERİ (Güvenlik)
// ============================================================
struct ServoLimits {
  int min_angle;
  int max_angle;
};

// Her servo için açı limitleri
ServoLimits shoulder_limits = {0, 180};
ServoLimits elbow_limits = {0, 180};
ServoLimits gripper_limits = {0, 180};

// ============================================================
// MEVCUT SERVO POZİSYONLARI
// ============================================================
int current_shoulder = 90;
int current_elbow = 90;
int current_gripper = 90;

// ============================================================
// SERİ İLETİŞİM BUFFER
// ============================================================
#define BUFFER_SIZE 64
char input_buffer[BUFFER_SIZE];
int buffer_index = 0;

// ============================================================
// HAREKETLİ GEÇİŞ AYARLARI
// ============================================================
#define SMOOTH_MOVE true       // Yumuşak geçiş aktif/pasif
#define MOVE_DELAY 15          // Her adım arası gecikme (ms)
#define ANGLE_STEP 2           // Her adımda hareket açısı (derece)

// ============================================================
// SETUP
// ============================================================
void setup() {
  // Seri iletişim başlat
  Serial.begin(9600);
  Serial.println("=====================================");
  Serial.println("ROBOT KOL KONTROLÜ - PCA9685");
  Serial.println("=====================================");
  
  // PCA9685 başlat
  Serial.println("PCA9685 başlatılıyor...");
  pwm.begin();
  pwm.setPWMFreq(SERVO_FREQ);
  
  delay(100);  // Stabilizasyon
  
  Serial.println("✓ PCA9685 hazır");
  
  // Servo'ları başlangıç pozisyonuna al (90°)
  Serial.println("Servo'lar başlangıç pozisyonuna getiriliyor...");
  setServoAngle(SERVO_SHOULDER, 90);
  setServoAngle(SERVO_ELBOW, 90);
  setServoAngle(SERVO_GRIPPER, 90);
  
  delay(1000);  // Servo'ların pozisyona gelmesini bekle
  
  Serial.println("✓ Servo'lar hazır");
  Serial.println("=====================================");
  Serial.println("Sistem hazır! Komut bekleniyor...");
  Serial.println("Format: angle1,angle2,angle3");
  Serial.println("Örnek: 90,45,180");
  Serial.println("Test: TEST");
  Serial.println("=====================================");
}

// ============================================================
// ANA DÖNGÜ
// ============================================================
void loop() {
  // Seri porttan veri geldi mi?
  while (Serial.available() > 0) {
    char c = Serial.read();
    
    // Satır sonu karakteri (\n) geldi mi?
    if (c == '\n') {
      input_buffer[buffer_index] = '\0';  // String sonlandır
      
      if (buffer_index > 0) {
        processCommand(input_buffer);
      }
      
      buffer_index = 0;  // Buffer'ı sıfırla
    }
    // Normal karakter
    else if (buffer_index < BUFFER_SIZE - 1) {
      input_buffer[buffer_index++] = c;
    }
    // Buffer doldu (overflow koruması)
    else {
      Serial.println("ERROR:Buffer overflow");
      buffer_index = 0;
    }
  }
}

// ============================================================
// KOMUT İŞLEME
// ============================================================
void processCommand(char* cmd) {
  // Boşlukları temizle
  char* trimmed = trim(cmd);
  
  // TEST komutu
  if (strcmp(trimmed, "TEST") == 0) {
    Serial.println("OK:Connection test successful");
    return;
  }
  
  // Servo açıları parse et
  int angle1, angle2, angle3;
  if (parseAngles(trimmed, &angle1, &angle2, &angle3)) {
    // Açıları kontrol et ve uygula
    if (validateAndMove(angle1, angle2, angle3)) {
      Serial.print("OK:Moved to ");
      Serial.print(angle1);
      Serial.print(",");
      Serial.print(angle2);
      Serial.print(",");
      Serial.println(angle3);
    }
  } else {
    Serial.println("ERROR:Invalid format. Use: angle1,angle2,angle3");
  }
}

// ============================================================
// AÇI PARSE ETME
// ============================================================
bool parseAngles(char* input, int* angle1, int* angle2, int* angle3) {
  char* token;
  int count = 0;
  
  // İlk açı
  token = strtok(input, ",");
  if (token == NULL) return false;
  *angle1 = atoi(token);
  count++;
  
  // İkinci açı
  token = strtok(NULL, ",");
  if (token == NULL) return false;
  *angle2 = atoi(token);
  count++;
  
  // Üçüncü açı
  token = strtok(NULL, ",");
  if (token == NULL) return false;
  *angle3 = atoi(token);
  count++;
  
  // Ekstra veri var mı kontrol et
  token = strtok(NULL, ",");
  if (token != NULL) return false;
  
  return (count == 3);
}

// ============================================================
// AÇI DOĞRULAMA VE HAREKET
// ============================================================
bool validateAndMove(int angle1, int angle2, int angle3) {
  // Shoulder açı kontrolü
  if (angle1 < shoulder_limits.min_angle || angle1 > shoulder_limits.max_angle) {
    Serial.print("ERROR:Shoulder angle out of range (");
    Serial.print(shoulder_limits.min_angle);
    Serial.print("-");
    Serial.print(shoulder_limits.max_angle);
    Serial.println(")");
    return false;
  }
  
  // Elbow açı kontrolü
  if (angle2 < elbow_limits.min_angle || angle2 > elbow_limits.max_angle) {
    Serial.print("ERROR:Elbow angle out of range (");
    Serial.print(elbow_limits.min_angle);
    Serial.print("-");
    Serial.print(elbow_limits.max_angle);
    Serial.println(")");
    return false;
  }
  
  // Gripper açı kontrolü
  if (angle3 < gripper_limits.min_angle || angle3 > gripper_limits.max_angle) {
    Serial.print("ERROR:Gripper angle out of range (");
    Serial.print(gripper_limits.min_angle);
    Serial.print("-");
    Serial.print(gripper_limits.max_angle);
    Serial.println(")");
    return false;
  }
  
  // Yumuşak geçiş ile hareket ettir
  if (SMOOTH_MOVE) {
    smoothMove(angle1, angle2, angle3);
  } else {
    // Direkt hareket
    setServoAngle(SERVO_SHOULDER, angle1);
    setServoAngle(SERVO_ELBOW, angle2);
    setServoAngle(SERVO_GRIPPER, angle3);
    
    current_shoulder = angle1;
    current_elbow = angle2;
    current_gripper = angle3;
  }
  
  return true;
}

// ============================================================
// YUMUŞAK HAREKETLİ GEÇİŞ
// ============================================================
void smoothMove(int target_shoulder, int target_elbow, int target_gripper) {
  bool moving = true;
  
  while (moving) {
    moving = false;
    
    // Shoulder hareketi
    if (current_shoulder != target_shoulder) {
      moving = true;
      if (current_shoulder < target_shoulder) {
        current_shoulder = min(current_shoulder + ANGLE_STEP, target_shoulder);
      } else {
        current_shoulder = max(current_shoulder - ANGLE_STEP, target_shoulder);
      }
      setServoAngle(SERVO_SHOULDER, current_shoulder);
    }
    
    // Elbow hareketi
    if (current_elbow != target_elbow) {
      moving = true;
      if (current_elbow < target_elbow) {
        current_elbow = min(current_elbow + ANGLE_STEP, target_elbow);
      } else {
        current_elbow = max(current_elbow - ANGLE_STEP, target_elbow);
      }
      setServoAngle(SERVO_ELBOW, current_elbow);
    }
    
    // Gripper hareketi
    if (current_gripper != target_gripper) {
      moving = true;
      if (current_gripper < target_gripper) {
        current_gripper = min(current_gripper + ANGLE_STEP, target_gripper);
      } else {
        current_gripper = max(current_gripper - ANGLE_STEP, target_gripper);
      }
      setServoAngle(SERVO_GRIPPER, current_gripper);
    }
    
    if (moving) {
      delay(MOVE_DELAY);
    }
  }
}

// ============================================================
// SERVO AÇISI AYARLAMA (PCA9685)
// ============================================================
void setServoAngle(uint8_t channel, int angle) {
  // Açıyı 0-180 aralığında sınırla
  angle = constrain(angle, 0, 180);
  
  // Açıyı PWM pulse'a çevir
  // Formül: pulse = map(açı, 0, 180, SERVOMIN, SERVOMAX)
  int pulse = map(angle, 0, 180, SERVOMIN, SERVOMAX);
  
  // PWM sinyalini ayarla
  pwm.setPWM(channel, 0, pulse);
}

// ============================================================
// STRING TRİMLEME (Boşlukları temizle)
// ============================================================
char* trim(char* str) {
  // Baştan boşlukları atla
  while (*str == ' ' || *str == '\t' || *str == '\r') {
    str++;
  }
  
  // Sondan boşlukları kaldır
  char* end = str + strlen(str) - 1;
  while (end > str && (*end == ' ' || *end == '\t' || *end == '\r')) {
    *end = '\0';
    end--;
  }
  
  return str;
}

// ============================================================
// DEBUGging: Mevcut durumu yazdır
// ============================================================
void printStatus() {
  Serial.print("Status - Shoulder:");
  Serial.print(current_shoulder);
  Serial.print("° Elbow:");
  Serial.print(current_elbow);
  Serial.print("° Gripper:");
  Serial.print(current_gripper);
  Serial.println("°");
}