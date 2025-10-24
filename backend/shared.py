from typing import List
from models import Process

# In-memory storage
processes: List[Process] = []
simulation_time: int = 0
is_simulating: bool = False
is_paused: bool = False
time_quantum: int = 2  # For Round Robin
current_algorithm: str = "fifo"
