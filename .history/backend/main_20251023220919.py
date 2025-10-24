from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from enum import Enum
import asyncio
import time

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

