"""
Simulated Annealing Algoritması
Genel amaçlı SA implementasyonu
"""

import random
import math
import time


class SimulatedAnnealing:
    """
    Simulated Annealing (Tavlama Benzetimi) Algoritması
    
    Metasezgisel optimizasyon algoritması:
    - Fiziksel tavlama sürecinin bilgisayar simülasyonu
    - Global optimum arayışı için lokal optimumlardan kaçış mekanizması
    - Metropolis kabul kriteri
    """
    
    def __init__(self, T0=100, alpha=0.95, T_min=0.01, iterations_per_temp=100):
        """
        Args:
            T0: float - Başlangıç sıcaklığı
            alpha: float - Soğuma katsayısı (0 < alpha < 1)
            T_min: float - Minimum sıcaklık (durdurma kriteri)
            iterations_per_temp: int - Her sıcaklık seviyesinde iterasyon sayısı
        """
        self.T0 = T0
        self.alpha = alpha
        self.T_min = T_min
        self.iterations_per_temp = iterations_per_temp
        
        # İstatistikler
        self.temperature_history = []
        self.cost_history = []
        self.acceptance_history = []
        self.best_solution = None
        self.best_cost = float('inf')
    
    def acceptance_probability(self, delta_cost, temperature):
        """
        Metropolis kabul kriteri
        
        P(ΔE, T) = {
            1,              if ΔE ≤ 0  (iyileştirme)
            exp(-ΔE/T),    if ΔE > 0   (kötüleşme)
        }
        
        Args:
            delta_cost: float - Maliyet farkı (yeni - eski)
            temperature: float - Mevcut sıcaklık
        
        Returns:
            float: Kabul olasılığı [0, 1]
        """
        if delta_cost <= 0:
            return 1.0
        return math.exp(-delta_cost / temperature)
    
    def optimize(self, initial_solution, cost_function, neighbor_function, verbose=False):
        """
        SA optimizasyon döngüsü
        
        Args:
            initial_solution: any - Başlangıç çözümü
            cost_function: callable - Maliyet hesaplama fonksiyonu
            neighbor_function: callable - Komşu çözüm üretme fonksiyonu
            verbose: bool - Detaylı çıktı
        
        Returns:
            dict: {
                'best_solution': en iyi çözüm,
                'best_cost': en iyi maliyet,
                'iterations': toplam iterasyon,
                'time': çalışma süresi
            }
        """
        start_time = time.time()
        
        # Başlangıç
        current_solution = initial_solution
        current_cost = cost_function(current_solution)
        
        self.best_solution = current_solution
        self.best_cost = current_cost
        
        temperature = self.T0
        total_iterations = 0
        total_accepted = 0
        
        if verbose:
            print("="*70)
            print("SIMULATED ANNEALING BAŞLADI")
            print("="*70)
            print(f"Başlangıç Maliyeti: {current_cost:.2f}")
            print(f"T0={self.T0}, alpha={self.alpha}, T_min={self.T_min}")
            print("-"*70)
        
        # Ana döngü
        while temperature > self.T_min:
            accepted_in_temp = 0
            
            for _ in range(self.iterations_per_temp):
                total_iterations += 1
                
                # Komşu çözüm üret
                neighbor = neighbor_function(current_solution)
                neighbor_cost = cost_function(neighbor)
                
                # Maliyet farkı
                delta_cost = neighbor_cost - current_cost
                
                # Kabul kriteri
                if random.random() < self.acceptance_probability(delta_cost, temperature):
                    current_solution = neighbor
                    current_cost = neighbor_cost
                    total_accepted += 1
                    accepted_in_temp += 1
                    
                    # En iyi çözüm güncelle
                    if current_cost < self.best_cost:
                        self.best_solution = current_solution
                        self.best_cost = current_cost
            
            # İstatistik kaydet
            self.temperature_history.append(temperature)
            self.cost_history.append(self.best_cost)
            self.acceptance_history.append(accepted_in_temp / self.iterations_per_temp)
            
            if verbose and len(self.temperature_history) % 10 == 0:
                print(f"T={temperature:6.2f} | Best={self.best_cost:8.2f} | "
                      f"Current={current_cost:8.2f} | "
                      f"Accept={accepted_in_temp/self.iterations_per_temp:.2%}")
            
            # Soğuma
            temperature *= self.alpha
        
        execution_time = time.time() - start_time
        
        if verbose:
            print("-"*70)
            print(f"✓ Optimizasyon tamamlandı!")
            print(f"En İyi Maliyet: {self.best_cost:.2f}")
            print(f"Toplam İterasyon: {total_iterations}")
            print(f"Kabul Oranı: {total_accepted/total_iterations:.1%}")
            print(f"Süre: {execution_time:.3f} saniye")
            print("="*70)
        
        return {
            'best_solution': self.best_solution,
            'best_cost': self.best_cost,
            'iterations': total_iterations,
            'time': execution_time,
            'acceptance_rate': total_accepted / total_iterations
        }
    
    def get_statistics(self):
        """
        Optimizasyon istatistiklerini döndür
        
        Returns:
            dict: İstatistikler
        """
        return {
            'temperature_history': self.temperature_history,
            'cost_history': self.cost_history,
            'acceptance_history': self.acceptance_history,
            'best_cost': self.best_cost,
            'iterations': len(self.temperature_history) * self.iterations_per_temp
        }