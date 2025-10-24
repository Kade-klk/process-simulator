from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from enum import Enum
import asyncio
import time
import random

app = FastAPI(title="Process Simulator API", version="1.0.0")

class ProcessState(str, Enum):
    READY = "ready"
    RUNNING = "running"
    BLOCKED = "blocked"
    FINISHED = "finished"

class Process(BaseModel):
    id: int
    name: str
    arrival_time: int
    burst_time: int
    priority: int = 1
    remaining_time: int = 0
    state: ProcessState = ProcessState.READY
    start_time: Optional[int] = None
    finish_time: Optional[int] = None
    blocked_reason: Optional[str] = None

class SimulationStatus(BaseModel):
    current_time: int
    processes: List[Process]
    cpu_usage: float
    memory_usage: float
    is_running: bool

# In-memory storage
processes: List[Process] = []
simulation_time: int = 0
is_simulating: bool = False
time_quantum: int = 2  # For Round Robin
current_algorithm: str = "fifo"

@app.get("/")
async def root():
    return {"message": "Process Simulator API"}

@app.post("/processes", response_model=Process)
async def create_process(process: Process):
    if any(p.id == process.id for p in processes):
        raise HTTPException(status_code=400, detail="Process ID already exists")
    process.remaining_time = process.burst_time
    processes.append(process)
    return process

@app.get("/processes", response_model=List[Process])
async def get_processes():
    return processes

@app.put("/processes/{process_id}", response_model=Process)
async def update_process(process_id: int, updated_process: Process):
    for i, p in enumerate(processes):
        if p.id == process_id:
            processes[i] = updated_process
            return updated_process
    raise HTTPException(status_code=404, detail="Process not found")

@app.delete("/processes/{process_id}")
async def delete_process(process_id: int):
    for i, p in enumerate(processes):
        if p.id == process_id:
            del processes[i]
            return {"message": "Process deleted"}
    raise HTTPException(status_code=404, detail="Process not found")

@app.post("/simulation/start")
async def start_simulation(algorithm: str = "fifo"):
    global is_simulating, current_algorithm
    if is_simulating:
        raise HTTPException(status_code=400, detail="Simulation already running")
    current_algorithm = algorithm
    is_simulating = True
    # Start simulation in background
    asyncio.create_task(run_simulation())
    return {"message": "Simulation started"}

@app.post("/simulation/stop")
async def stop_simulation():
    global is_simulating
    is_simulating = False
    return {"message": "Simulation stopped"}

@app.get("/simulation/status", response_model=SimulationStatus)
async def get_simulation_status():
    running_processes = sum(1 for p in processes if p.state == ProcessState.RUNNING)
    cpu_usage = (running_processes / 1.0) * 100 if processes else 0  # Assuming single CPU
    memory_usage = sum(p.burst_time for p in processes if p.state != ProcessState.FINISHED) / 100 * 100  # Mock memory usage
    return SimulationStatus(
        current_time=simulation_time,
        processes=processes,
        cpu_usage=cpu_usage,
        memory_usage=memory_usage,
        is_running=is_simulating
    )

async def run_simulation():
    global simulation_time, is_simulating
    while is_simulating and processes:
        await asyncio.sleep(1)  # Simulate 1 time unit per second
        simulation_time += 1
        update_processes()

def update_processes():
    global processes
    if current_algorithm == "fifo":
        fifo_scheduler()
    elif current_algorithm == "round_robin":
        round_robin_scheduler()
    elif current_algorithm == "priority":
        priority_scheduler()
    # Simulate process blocking/unblocking for cooperative behavior
    simulate_process_cooperation()

def simulate_process_cooperation():
    """Simulate cooperative process behavior with blocking and synchronization"""
    # Randomly block a running process (represents I/O operations, resource waiting, etc.)
    running_processes = [p for p in processes if p.state == ProcessState.RUNNING]
    if running_processes and random.random() < 0.08:  # 8% chance to block
        process_to_block = random.choice(running_processes)
        process_to_block.state = ProcessState.BLOCKED
        process_to_block.blocked_reason = random.choice([
            "Esperando I/O", "Esperando recurso", "Sincronización", "Señal del padre"
        ])
        print(f"Process {process_to_block.id} blocked: {process_to_block.blocked_reason}")

    # Randomly unblock a blocked process (represents resource availability, signal received, etc.)
    running = next((p for p in processes if p.state == ProcessState.RUNNING), None)
    if running:
        running.remaining_time -= 1
        if running.remaining_time <= 0:
            running.state = ProcessState.FINISHED
            running.finish_time = simulation_time
        elif simulation_time % time_quantum == 0:
            running.state = ProcessState.READY
    # Select next process
    ready_processes = [p for p in processes if p.arrival_time <= simulation_time and p.state == ProcessState.READY]
    if ready_processes and not running:
        next_process = ready_processes[0]
        next_process.state = ProcessState.RUNNING
        if not next_process.start_time:
            next_process.start_time = simulation_time

def priority_scheduler():
    # Priority-based scheduling (lower number = higher priority)
    ready_processes = [p for p in processes if p.arrival_time <= simulation_time and p.state == ProcessState.READY]
    if ready_processes:
        highest_priority = min(ready_processes, key=lambda p: p.priority)
        highest_priority.state = ProcessState.RUNNING
        if not highest_priority.start_time:
            highest_priority.start_time = simulation_time
    # Update running process
    for p in processes:
        if p.state == ProcessState.RUNNING:
            p.remaining_time -= 1
            if p.remaining_time <= 0:
                p.state = ProcessState.FINISHED
                p.finish_time = simulation_time
