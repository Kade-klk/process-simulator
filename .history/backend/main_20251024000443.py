from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from enum import Enum
import asyncio
import time
import random
from validation_service import ValidationService

# In-memory storage
processes: List['Process'] = []
simulation_time: int = 0
is_simulating: bool = False
time_quantum: int = 2  # For Round Robin
current_algorithm: str = "fifo"

app = FastAPI(title="Process Simulator API", version="1.0.0")

class ProcessState(str, Enum):
    READY = "ready"
    RUNNING = "running"
    BLOCKED = "blocked"
    FINISHED = "finished"
    SUSPENDIDO = "suspendido"

class ProcessCreate(BaseModel):
    id: int = Field(..., gt=0, description="Unique process ID")
    name: str = Field(..., min_length=1, max_length=50, description="Process name")
    arrival_time: int = Field(..., ge=0, description="Arrival time in time units")
    burst_time: int = Field(..., gt=0, description="Total burst time")
    priority: int = Field(1, ge=1, le=5, description="Priority level (1-5)")
    memoria: int = Field(..., gt=0, description="Memory requirement in MB")
    pid_padre: Optional[int] = Field(None, ge=0, description="Parent process ID")
    interactividad: bool = Field(False, description="Interactive process flag")

    @validator('id')
    def validate_unique_id(cls, v):
        if any(p.id == v for p in processes):
            raise ValueError('Process ID already exists')
        return v

    @validator('pid_padre')
    def validate_parent_exists(cls, v):
        if v is not None and not any(p.id == v for p in processes):
            raise ValueError('Parent process does not exist')
        return v

class ProcessUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    arrival_time: Optional[int] = Field(None, ge=0)
    burst_time: Optional[int] = Field(None, gt=0)
    priority: Optional[int] = Field(None, ge=1, le=5)
    memoria: Optional[int] = Field(None, gt=0)
    pid_padre: Optional[int] = Field(None, ge=0)
    interactividad: Optional[bool] = None
    state: Optional[ProcessState] = None

    @validator('burst_time')
    def validate_burst_time(cls, v, values):
        if v is not None and values.get('remaining_time') is not None:
            if v < values['remaining_time']:
                raise ValueError('Burst time cannot be less than remaining time')
        return v

    @validator('pid_padre')
    def validate_parent_exists(cls, v):
        if v is not None and not any(p.id == v for p in processes):
            raise ValueError('Parent process does not exist')
        return v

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
    memoria: int
    pid_padre: Optional[int] = None
    interactividad: bool = False

class SimulationStatus(BaseModel):
    current_time: int
    processes: List[Process]
    cpu_usage: float
    memory_usage: float
    is_running: bool

@app.get("/")
async def root():
    return {"message": "Process Simulator API"}

@app.post("/processes", response_model=Process)
async def create_process(process: ProcessCreate):
    if any(p.id == process.id for p in processes):
        raise HTTPException(status_code=400, detail="Process ID already exists")
    new_process = Process(**process.dict())
    new_process.remaining_time = new_process.burst_time
    processes.append(new_process)
    return new_process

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
    while is_simulating:
        await asyncio.sleep(1)  # Simulate 1 time unit per second
        simulation_time += 1
        update_processes()

        # Check if all processes are finished, if so, reset them to repeat the simulation
        if all(p.state == ProcessState.FINISHED for p in processes):
            reset_processes()
            simulation_time = 0  # Reset simulation time for new cycle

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
    blocked_processes = [p for p in processes if p.state == ProcessState.BLOCKED]
    if blocked_processes and random.random() < 0.12:  # 12% chance to unblock
        process_to_unblock = random.choice(blocked_processes)
        process_to_unblock.state = ProcessState.READY
        process_to_unblock.blocked_reason = None
        print(f"Process {process_to_unblock.id} unblocked and ready")

def fifo_scheduler():
    # First-Come, First-Served scheduling with cooperative behavior
    # Only start a new process if none is running
    running = next((p for p in processes if p.state == ProcessState.RUNNING), None)
    if not running:
        # Find the earliest arrived ready process
        ready_processes = [p for p in processes if p.arrival_time <= simulation_time and p.state == ProcessState.READY]
        if ready_processes:
            # Sort by arrival time, then by ID for tie-breaking
            next_process = min(ready_processes, key=lambda p: (p.arrival_time, p.id))
            next_process.state = ProcessState.RUNNING
            if not next_process.start_time:
                next_process.start_time = simulation_time

    # Update running process
    for p in processes:
        if p.state == ProcessState.RUNNING:
            p.remaining_time -= 1
            if p.remaining_time <= 0:
                p.state = ProcessState.FINISHED
                p.finish_time = simulation_time

# Sample processes for demonstration
def initialize_sample_processes():
    global processes
    if not processes:  # Only add if empty
        sample_processes = [
            Process(id=1, name="Proceso A", arrival_time=0, burst_time=5, priority=1, memoria=128, pid_padre=None, interactividad=False),
            Process(id=2, name="Proceso B", arrival_time=1, burst_time=3, priority=2, memoria=256, pid_padre=1, interactividad=True),
            Process(id=3, name="Proceso C", arrival_time=2, burst_time=8, priority=1, memoria=512, pid_padre=None, interactividad=False),
            Process(id=4, name="Proceso D", arrival_time=3, burst_time=2, priority=3, memoria=128, pid_padre=1, interactividad=True),
            Process(id=5, name="Proceso E", arrival_time=4, burst_time=6, priority=2, memoria=256, pid_padre=None, interactividad=False),
        ]
        for proc in sample_processes:
            proc.remaining_time = proc.burst_time
            processes.append(proc)

# Initialize sample processes on startup
initialize_sample_processes()

def reset_processes():
    """Reset all processes to their initial state for repeating the simulation"""
    global processes
    for p in processes:
        p.state = ProcessState.READY
        p.remaining_time = p.burst_time
        p.start_time = None
        p.finish_time = None
        p.blocked_reason = None

def round_robin_scheduler():
    # Round Robin with cooperative preemption
    running = next((p for p in processes if p.state == ProcessState.RUNNING), None)
    if running:
        running.remaining_time -= 1
        if running.remaining_time <= 0:
            running.state = ProcessState.FINISHED
            running.finish_time = simulation_time
        elif simulation_time % time_quantum == 0:
            # Time quantum expired, preempt process
            running.state = ProcessState.READY

    # Select next process if CPU is free
    if not running or running.state != ProcessState.RUNNING:
        ready_processes = [p for p in processes if p.arrival_time <= simulation_time and p.state == ProcessState.READY]
        if ready_processes:
            # FCFS order for ready queue
            next_process = min(ready_processes, key=lambda p: (p.arrival_time, p.id))
            next_process.state = ProcessState.RUNNING
            if not next_process.start_time:
                next_process.start_time = simulation_time

def priority_scheduler():
    # Priority-based scheduling with preemption and cooperation
    ready_processes = [p for p in processes if p.arrival_time <= simulation_time and p.state == ProcessState.READY]
    running = next((p for p in processes if p.state == ProcessState.RUNNING), None)

    if ready_processes:
        # Find highest priority ready process (lower number = higher priority)
        highest_priority_ready = min(ready_processes, key=lambda p: (p.priority, p.arrival_time, p.id))

        if running:
            # Check if we should preempt current running process
            if highest_priority_ready.priority < running.priority or \
               (highest_priority_ready.priority == running.priority and highest_priority_ready.arrival_time < running.arrival_time):
                # Preempt current process
                running.state = ProcessState.READY
                highest_priority_ready.state = ProcessState.RUNNING
                if not highest_priority_ready.start_time:
                    highest_priority_ready.start_time = simulation_time
        else:
            # No process running, start the highest priority ready process
            highest_priority_ready.state = ProcessState.RUNNING
            if not highest_priority_ready.start_time:
                highest_priority_ready.start_time = simulation_time

    # Update running process
    for p in processes:
        if p.state == ProcessState.RUNNING:
            p.remaining_time -= 1
            if p.remaining_time <= 0:
                p.state = ProcessState.FINISHED
                p.finish_time = simulation_time
