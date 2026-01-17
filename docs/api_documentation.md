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

    def forward_kinematics(self, theta1, theta2):
        """Calculate the end effector position based on joint angles."""
        theta1_rad = math.radians(theta1)
        theta2_rad = math.radians(theta2)
        x = self.L1 * math.cos(theta1_rad) + self.L2 * math.cos(theta1_rad + theta2_rad)
        y = self.L1 * math.sin(theta1_rad) + self.L2 * math.sin(theta1_rad + theta2_rad)
        return x, y
```

### 3. `path_optimizer.py`

This module implements the Simulated Annealing algorithm for path optimization.

```python
import random
import math

class SimulatedAnnealing:
    def __init__(self, initial_temp, cooling_rate):
        self.initial_temp = initial_temp
        self.cooling_rate = cooling_rate

    def optimize(self, initial_solution, objective_function):
        current_solution = initial_solution
        current_cost = objective_function(current_solution)
        temperature = self.initial_temp

        while temperature > 1:
            new_solution = self.get_neighbor(current_solution)
            new_cost = objective_function(new_solution)

            if self.acceptance_probability(current_cost, new_cost, temperature) > random.random():
                current_solution = new_solution
                current_cost = new_cost

            temperature *= self.cooling_rate

        return current_solution

    def get_neighbor(self, solution):
        """Generate a neighboring solution."""
        # Implement logic to generate a neighboring solution
        return solution  # Placeholder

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

    def disconnect(self):
        if self.connection and self.connection.is_open:
            self.connection.close()

    def send_data(self, data):
        if self.connection and self.connection.is_open:
            self.connection.write(data.encode('utf-8'))
            self.connection.flush()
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
        self.serial_comm = SerialCommunication(port='COM3')  # Adjust port as necessary
        self.optimizer = SimulatedAnnealing(initial_temp=1000, cooling_rate=0.95)

        self.create_widgets()

    def create_widgets(self):
        # Create input fields for coordinates
        self.x_entry = ttk.Entry(self.root)
        self.y_entry = ttk.Entry(self.root)
        self.x_entry.pack()
        self.y_entry.pack()

        # Create buttons for manual and automatic input
        ttk.Button(self.root, text="Calculate", command=self.calculate).pack()
        ttk.Button(self.root, text="Optimize Path", command=self.optimize_path).pack()

    def calculate(self):
        try:
            x = float(self.x_entry.get())
            y = float(self.y_entry.get())
            theta1, theta2 = self.robot_arm.inverse_kinematics(x, y)
            messagebox.showinfo("Result", f"Theta1: {theta1}, Theta2: {theta2}")
            self.serial_comm.send_data(f"{theta1},{theta2}")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def optimize_path(self):
        # Implement path optimization logic
        pass

    def run(self):
        self.root.mainloop()
```

### 6. `requirements.txt`

List the required packages for the project.

```
pyserial
```

### Instructions to Run the Project

1. **Install Dependencies**: Make sure you have Python installed. Then, install the required packages using:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**: Execute the main script:
   ```bash
   python main.py
   ```

### Additional Features to Consider

- **Path Optimization**: Implement the logic for generating neighboring solutions in the `get_neighbor` method of the `SimulatedAnnealing` class.
- **Error Handling**: Improve error handling in the GUI and communication modules.
- **User Input Validation**: Ensure that user inputs are validated before processing.
- **Graphical Representation**: Consider adding a graphical representation of the robotic arm and its movements.

This modular approach allows for easy maintenance and scalability of the robotic arm control system. Each module can be developed and tested independently, making it easier to manage the overall project.