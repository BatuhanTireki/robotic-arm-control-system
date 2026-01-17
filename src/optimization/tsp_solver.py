"""
TSP Çözücü
Gezgin Satıcı Problemi için özel çözücü
"""

import math
import random
import numpy as np


class TSPSolver:
    """
    Traveling Salesman Problem (TSP) Çözücü
    
    Robotik kol için hedef noktaları ziyaret sıralaması optimize edilir.
    Simulated Annealing ile kombinasyon halinde kullanılır.
    """
    
    def __init__(self, coordinates):
        """
        Args:
            coordinates: list - [(x, y), ...] koordinat listesi
                        İlk eleman (index 0) başlangıç noktası (SABİT)
        """
        self.coordinates = coordinates
        self.n = len(coordinates)
        self.distance_matrix = self._compute_distance_matrix()
    
    def _compute_distance_matrix(self):
        """
        Öklid mesafe matrisi hesaplama
        
        d(i,j) = √[(x_i - x_j)² + (y_i - y_j)²]
        
        Returns:
            numpy.ndarray: n×n mesafe matrisi
        """
        n = self.n
        matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(i+1, n):
                x1, y1 = self.coordinates[i]
                x2, y2 = self.coordinates[j]
                dist = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                matrix[i][j] = dist
                matrix[j][i] = dist
        
        return matrix
    
    def calculate_tour_cost(self, tour):
        """
        Kapalı tur maliyeti hesaplama
        
        Cost = Σ(i=0 to n-1) d(tour[i], tour[(i+1) mod n])
        
        Args:
            tour: list - [0, 3, 1, 4, 2] şeklinde düğüm sıralaması
        
        Returns:
            float: Toplam yol maliyeti (mm)
        """
        cost = 0.0
        n = len(tour)
        
        for i in range(n):
            from_node = tour[i]
            to_node = tour[(i + 1) % n]
            cost += self.distance_matrix[from_node][to_node]
        
        return cost
    
    def generate_initial_solution(self):
        """
        Başlangıç çözümü üretimi
        
        Strateji: Başlangıç noktası (index 0) sabit, diğerleri rastgele
        
        Returns:
            list: İlk tur sıralaması [0, 3, 1, 4, 2, ...]
        """
        tour = list(range(self.n))
        # İlk düğüm sabit, diğerleri karışık
        remaining = tour[1:]
        random.shuffle(remaining)
        return [tour[0]] + remaining
    
    def generate_neighbor(self, tour):
        """
        Komşu çözüm üretimi - 2-opt Swap
        
        Mekanizma:
        - Rastgele iki pozisyon seç (başlangıç hariç)
        - Bu pozisyonları yer değiştir
        
        Args:
            tour: list - Mevcut tur
        
        Returns:
            list: Komşu tur
        """
        neighbor = tour.copy()
        n = len(neighbor)
        
        # Başlangıç noktası (index 0) sabit
        if n > 2:
            i, j = random.sample(range(1, n), 2)
            neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
        
        return neighbor
    
    def get_coordinates_path(self, tour):
        """
        Tur sıralamasını koordinatlara dönüştür
        
        Args:
            tour: list - [0, 3, 1, 4, 2]
        
        Returns:
            list: [(x0, y0), (x3, y3), (x1, y1), ...]
        """
        return [self.coordinates[i] for i in tour]
    
    def get_edge_distance(self, from_idx, to_idx):
        """
        İki düğüm arası mesafe
        
        Args:
            from_idx, to_idx: int - Düğüm indeksleri
        
        Returns:
            float: Mesafe (mm)
        """
        return self.distance_matrix[from_idx][to_idx]
    
    def get_tour_details(self, tour):
        """
        Tur detaylarını al
        
        Args:
            tour: list - Tur sıralaması
        
        Returns:
            dict: {
                'tour': tur sıralaması,
                'coordinates': koordinat sıralaması,
                'distances': her adımdaki mesafe,
                'total_cost': toplam maliyet
            }
        """
        n = len(tour)
        coordinates = self.get_coordinates_path(tour)
        distances = []
        
        for i in range(n):
            from_idx = tour[i]
            to_idx = tour[(i + 1) % n]
            dist = self.get_edge_distance(from_idx, to_idx)
            distances.append(dist)
        
        return {
            'tour': tour,
            'coordinates': coordinates,
            'distances': distances,
            'total_cost': sum(distances)
        }
    
    def validate_tour(self, tour):
        """
        Tur geçerliliğini kontrol et
        
        Args:
            tour: list - Kontrol edilecek tur
        
        Returns:
            dict: {'valid': bool, 'message': str}
        """
        # Uzunluk kontrolü
        if len(tour) != self.n:
            return {'valid': False, 'message': f'Tur uzunluğu hatalı: {len(tour)} != {self.n}'}
        
        # Başlangıç kontrolü
        if tour[0] != 0:
            return {'valid': False, 'message': 'Tur başlangıcı 0 olmalı'}
        
        # Tekrar eden düğüm kontrolü
        if len(set(tour)) != len(tour):
            return {'valid': False, 'message': 'Tekrar eden düğümler var'}
        
        # Tüm düğümlerin varlığı
        if set(tour) != set(range(self.n)):
            return {'valid': False, 'message': 'Eksik veya fazla düğüm var'}
        
        return {'valid': True, 'message': 'Geçerli tur'}
    
    def brute_force_optimal(self):
        """
        Brute Force ile optimal çözüm (sadece n ≤ 10 için!)
        
        UYARI: n! kompleksitesi - Küçük problemler için
        
        Returns:
            dict: {'tour': optimal_tour, 'cost': optimal_cost} veya None
        """
        if self.n > 10:
            print("⚠ Brute force n>10 için çok yavaş!")
            return None
        
        import itertools
        
        fixed_start = 0
        remaining = list(range(1, self.n))
        
        best_tour = None
        best_cost = float('inf')
        
        for perm in itertools.permutations(remaining):
            tour = [fixed_start] + list(perm)
            cost = self.calculate_tour_cost(tour)
            
            if cost < best_cost:
                best_cost = cost
                best_tour = tour
        
        return {'tour': best_tour, 'cost': best_cost}