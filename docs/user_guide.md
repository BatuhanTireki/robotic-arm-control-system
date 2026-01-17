### Project Structure

```
robotic_arm_control/
│
├── main.py
├── arm_control.py
├── path_optimizer.py
├── communication.py
├── gui.py
└── requirements.txt
```

### 1. `main.py`

This is the entry point of the application.

```python
from gui import RobotArmGUI

def main():
    app = RobotArmGUI()
    app.run()

if __name__ == "__main__":
    main()
```

### 2. `arm_control.py`

This module handles the kinematics of the robotic arm.

```python
import math

class RobotArm:
    def __init__(self, L1=50, L2=130):
        self.L1 = L1
        self.L2 = L2

    def inverse_kinematics(self, x, y):
        """Calculate the angles for the given x, y coordinates."""
        r = math.sqrt(x**2 + y**2)
        if r > (self.L1 + self.L2) or r < abs(self.L1 - self.L2):
            raise ValueError("Target is out of reach")

        theta2 = math.acos((x**2 + y**2 - self.L1**2 - self.L2**2) / (2 * self.L1 * self.L2))
        theta1 = math.atan2(y, x) - math.atan2(self.L2 * math.sin(theta2), self.L1 + self.L2 * math.cos(theta2))

        return math.degrees(theta1), math.degrees(theta2)
```

### 3. `path_optimizer.py`

This module implements the Simulated Annealing algorithm for path optimization.

```python
import random
import math

class SimulatedAnnealing:
    def __init__(self, initial_temp=1000, cooling_rate=0.95):
        self.initial_temp = initial_temp
        self.cooling_rate = cooling_rate

    def optimize(self, path):
        current_path = path
        current_cost = self.calculate_cost(current_path)
        temperature = self.initial_temp

        while temperature > 1:
            new_path = self.get_neighbor(current_path)
            new_cost = self.calculate_cost(new_path)

            if self.acceptance_probability(current_cost, new_cost, temperature) > random.random():
                current_path = new_path
                current_cost = new_cost

            temperature *= self.cooling_rate

        return current_path

    def calculate_cost(self, path):
        # Implement cost calculation based on the path
        return sum(math.sqrt((path[i][0] - path[i + 1][0])**2 + (path[i][1] - path[i + 1][1])**2) for i in range(len(path) - 1))

    def get_neighbor(self, path):
        # Generate a neighboring path by slightly modifying the current path
        new_path = path[:]
        idx = random.randint(0, len(path) - 1)
        new_path[idx] = (new_path[idx][0] + random.uniform(-1, 1), new_path[idx][1] + random.uniform(-1, 1))
        return new_path

    def acceptance_probability(self, current_cost, new_cost, temperature):
        if new_cost < current_cost:
            return 1.0
        return math.exp((current_cost - new_cost) / temperature)
```

### 4. `communication.py`

This module handles serial communication with the microcontroller.

```python
import serial
import time

class SerialCommunication:
    def __init__(self, port, baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.connection = None

    def connect(self):
        self.connection = serial.Serial(self.port, self.baudrate, timeout=1)
        time.sleep(2)  # Wait for the connection to establish

    def send_data(self, data):
        if self.connection and self.connection.is_open:
            self.connection.write(data.encode('utf-8'))

    def close(self):
        if self.connection and self.connection.is_open:
            self.connection.close()
```

### 5. `gui.py`

This module creates the user interface using Tkinter.

```python
import tkinter as tk
from tkinter import ttk, messagebox
from arm_control import RobotArm
from path_optimizer import SimulatedAnnealing
from communication import SerialCommunication

class RobotArmGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Robotic Arm Control System")
        self.robot_arm = RobotArm()
        self.optimizer = SimulatedAnnealing()
        self.serial_comm = SerialCommunication(port='COM3')  # Change to your port

        self.create_widgets()

    def create_widgets(self):
        # Create input fields for coordinates
        self.x_entry = ttk.Entry(self.root)
        self.y_entry = ttk.Entry(self.root)
        self.x_entry.pack()
        self.y_entry.pack()

        # Create buttons
        ttk.Button(self.root, text="Calculate", command=self.calculate_angles).pack()
        ttk.Button(self.root, text="Optimize Path", command=self.optimize_path).pack()
        ttk.Button(self.root, text="Connect", command=self.connect_serial).pack()

    def calculate_angles(self):
        try:
            x = float(self.x_entry.get())
            y = float(self.y_entry.get())
            theta1, theta2 = self.robot_arm.inverse_kinematics(x, y)
            messagebox.showinfo("Angles", f"Theta1: {theta1:.2f}, Theta2: {theta2:.2f}")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def optimize_path(self):
        # Example path for optimization
        path = [(0, 0), (10, 10), (20, 20)]
        optimized_path = self.optimizer.optimize(path)
        messagebox.showinfo("Optimized Path", str(optimized_path))

    def connect_serial(self):
        try:
            self.serial_comm.connect()
            messagebox.showinfo("Connection", "Connected to the microcontroller.")
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))

    def run(self):
        self.root.mainloop()
```

### 6. `requirements.txt`

List the required packages.

```
pyserial
```

### Running the Project

1. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the main program:
   ```bash
   python main.py
   ```

### Conclusion

This modular project structure allows for easy maintenance and scalability. Each module has a specific responsibility, making it easier to manage and extend the functionality of the robotic arm control system. The integration of the Simulated Annealing algorithm for path optimization enhances the efficiency of the robotic arm's movements.