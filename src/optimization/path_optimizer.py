"""
Yol Optimizasyonu - Simulated Annealing
Travelling Salesman Problem (TSP) çözümü
"""

import numpy as np
import time
from typing import List, Tuple, Dict


class PathOptimizer:
    """
    Simulated Annealing ile yol optimizasyonu
    """
    
    def __init__(self, coordinates: List[Tuple[float, float]], sa_params: Dict = None):
        """
        Args:
            coordinates: list of (x, y) tuples
            sa_params: dict - SA parametreleri
                {
                    'T0': float - Başlangıç sıcaklığı (default: 100)
                    'alpha': float - Soğutma katsayısı (default: 0.95)
                    'T_min': float - Minimum sıcaklık (default: 0.01)
                    'iterations_per_temp': int - Her sıcaklıkta iterasyon (default: 100)
                }
        """
        self.coordinates = coordinates
        self.n_cities = len(coordinates)
        
        # SA parametreleri
        if sa_params is None:
            sa_params = {}
        
        self.T0 = sa_params.get('T0', 100)
        self.alpha = sa_params.get('alpha', 0.95)
        self.T_min = sa_params.get('T_min', 0.01)
        self.iterations_per_temp = sa_params.get('iterations_per_temp', 100)
        
        # İstatistik takibi
        self.temperature_history = []
        self.cost_history = []
        self.accepted_moves = 0
        self.rejected_moves = 0
    
    def calculate_distance(self, coord1: Tuple[float, float], 
                          coord2: Tuple[float, float]) -> float:
        """
        İki nokta arası Euclidean mesafe
        
        Args:
            coord1: (x1, y1)
            coord2: (x2, y2)
        
        Returns:
            float: Mesafe
        """
        return np.sqrt((coord1[0] - coord2[0])**2 + (coord1[1] - coord2[1])**2)
    
    def calculate_total_distance(self, tour: List[int]) -> float:
        """
        Tur'un toplam mesafesini hesapla
        
        Args:
            tour: list of city indices
        
        Returns:
            float: Toplam mesafe
        """
        total_dist = 0
        for i in range(len(tour)):
            city1 = self.coordinates[tour[i]]
            city2 = self.coordinates[tour[(i + 1) % len(tour)]]
            total_dist += self.calculate_distance(city1, city2)
        return total_dist
    
    def get_neighbor(self, tour: List[int]) -> List[int]:
        """
        Komşu çözüm üret (2-opt swap)
        
        Args:
            tour: Mevcut tur
        
        Returns:
            list: Yeni tur
        """
        new_tour = tour.copy()
        
        # Rastgele iki şehir seç ve aralarını ters çevir
        i, j = sorted(np.random.choice(len(tour), 2, replace=False))
        new_tour[i:j+1] = reversed(new_tour[i:j+1])
        
        return new_tour
    
    def acceptance_probability(self, current_cost: float, 
                              new_cost: float, 
                              temperature: float) -> float:
        """
        Metropolis kabul olasılığı
        
        Args:
            current_cost: Mevcut maliyet
            new_cost: Yeni maliyet
            temperature: Mevcut sıcaklık
        
        Returns:
            float: Kabul olasılığı (0-1)
        """
        if new_cost < current_cost:
            return 1.0
        else:
            return np.exp(-(new_cost - current_cost) / temperature)
    
    def optimize(self, verbose: bool = True) -> Dict:
        """
        Simulated Annealing optimizasyonu
        
        Args:
            verbose: bool - İlerleme mesajlarını yazdır
        
        Returns:
            dict: {
                'tour': list - Optimal sıralama
                'coordinates': list - Sıralanmış koordinatlar
                'distances': list - Ardışık mesafeler
                'cost': float - Toplam mesafe
                'execution_time': float - Çalışma süresi
                'sa_statistics': dict - SA istatistikleri
            }
        """
        start_time = time.time()
        
        # Başlangıç çözümü (rastgele)
        current_tour = list(range(self.n_cities))
        np.random.shuffle(current_tour)
        
        current_cost = self.calculate_total_distance(current_tour)
        
        # En iyi çözüm
        best_tour = current_tour.copy()
        best_cost = current_cost
        
        # İstatistik sıfırlama
        self.temperature_history = []
        self.cost_history = []
        self.accepted_moves = 0
        self.rejected_moves = 0
        
        # SA döngüsü
        temperature = self.T0
        iteration = 0
        
        if verbose:
            print("\n" + "="*60)
            print("🔥 SIMULATED ANNEALING BAŞLATILIYOR")
            print("="*60)
            print(f"Başlangıç sıcaklığı (T0): {self.T0}")
            print(f"Soğutma katsayısı (α): {self.alpha}")
            print(f"Minimum sıcaklık: {self.T_min}")
            print(f"Her sıcaklıkta iterasyon: {self.iterations_per_temp}")
            print(f"Başlangıç maliyeti: {current_cost:.2f}")
            print("="*60 + "\n")
        
        temp_step = 0
        
        while temperature > self.T_min:
            for _ in range(self.iterations_per_temp):
                # Komşu çözüm üret
                new_tour = self.get_neighbor(current_tour)
                new_cost = self.calculate_total_distance(new_tour)
                
                # Kabul kararı
                if self.acceptance_probability(current_cost, new_cost, temperature) > np.random.rand():
                    current_tour = new_tour
                    current_cost = new_cost
                    self.accepted_moves += 1
                    
                    # En iyi çözümü güncelle
                    if current_cost < best_cost:
                        best_tour = current_tour.copy()
                        best_cost = current_cost
                else:
                    self.rejected_moves += 1
                
                iteration += 1
                
                # Her iterasyonda kaydet
                self.temperature_history.append(temperature)
                self.cost_history.append(current_cost)
            
            # Sıcaklığı düşür
            temperature *= self.alpha
            temp_step += 1
            
            # İlerleme yazdır
            if verbose and temp_step % 10 == 0:
                print(f"Sıcaklık: {temperature:8.4f} | "
                      f"Mevcut: {current_cost:7.2f} | "
                      f"En İyi: {best_cost:7.2f} | "
                      f"Kabul: %{(self.accepted_moves/iteration)*100:5.2f}")
        
        # Sonuç hesaplama
        execution_time = time.time() - start_time
        
        # Sıralı koordinatlar
        ordered_coordinates = [self.coordinates[i] for i in best_tour]
        
        # Ardışık mesafeler
        distances = []
        for i in range(len(best_tour)):
            coord1 = self.coordinates[best_tour[i]]
            coord2 = self.coordinates[best_tour[(i + 1) % len(best_tour)]]
            distances.append(self.calculate_distance(coord1, coord2))
        
        # ✅ İSTATİSTİKLER - DÜZELTME
        sa_statistics = {
            'T0': self.T0,                              # ✅ Başlangıç sıcaklığı
            'alpha': self.alpha,                        # ✅ Soğutma katsayısı
            'T_min': self.T_min,                        # ✅ Minimum sıcaklık
            'iterations_per_temp': self.iterations_per_temp,
            'total_iterations': iteration,              # ✅ Toplam iterasyon
            'accepted_moves': self.accepted_moves,      # ✅ Kabul edilen
            'rejected_moves': self.rejected_moves,      # ✅ Reddedilen
            'temperature_history': self.temperature_history,
            'cost_history': self.cost_history
        }
        
        if verbose:
            print("\n" + "="*60)
            print("✅ OPTİMİZASYON TAMAMLANDI")
            print("="*60)
            print(f"En iyi tur: {best_tour}")
            print(f"Toplam mesafe: {best_cost:.2f} mm")
            print(f"Çalışma süresi: {execution_time:.3f} saniye")
            print(f"Toplam iterasyon: {iteration}")
            print(f"Kabul edilen: {self.accepted_moves} (%{(self.accepted_moves/iteration)*100:.2f})")
            print(f"Reddedilen: {self.rejected_moves} (%{(self.rejected_moves/iteration)*100:.2f})")
            
            # İyileştirme oranı
            initial_cost = self.cost_history[0] if self.cost_history else current_cost
            improvement = ((initial_cost - best_cost) / initial_cost) * 100
            print(f"İyileştirme: %{improvement:.2f}")
            print("="*60 + "\n")
        
        return {
            'tour': best_tour,
            'coordinates': ordered_coordinates,
            'distances': distances,
            'cost': best_cost,
            'execution_time': execution_time,
            'sa_statistics': sa_statistics
        }
    
    def optimize_multiple_runs(self, n_runs: int = 10, verbose: bool = False) -> Dict:
        """
        Birden fazla kez çalıştır, en iyiyi seç
        
        Args:
            n_runs: Kaç kere çalıştırılacak
            verbose: İlerleme yazdır
        
        Returns:
            dict: En iyi sonuç
        """
        best_result = None
        best_cost = float('inf')
        
        print(f"\n🔄 {n_runs} kez optimizasyon yapılıyor...\n")
        
        for run in range(n_runs):
            result = self.optimize(verbose=False)
            
            if result['cost'] < best_cost:
                best_cost = result['cost']
                best_result = result
                print(f"✓ Run {run+1}/{n_runs}: {result['cost']:.2f} mm (EN İYİ)")
            else:
                print(f"  Run {run+1}/{n_runs}: {result['cost']:.2f} mm")
        
        print(f"\n🏆 En iyi sonuç: {best_cost:.2f} mm\n")
        
        return best_result