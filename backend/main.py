from fastapi import FastAPI, HTTPException
from typing import List, Optional
import asyncio
import time
import random
from pydantic import BaseModel
from models import Process, ProcessCreate, ProcessUpdate, ProcessState, SimulationStatus
from validation_service import ValidationService
from shared import processes, simulation_time, is_simulating, time_quantum, current_algorithm, is_paused
from collections import deque

class StartSimulationRequest(BaseModel):
    algorithm: str = "fifo"

app = FastAPI(title="Process Simulator API", version="1.0.0")

@app.get("/")
async def root():
    return {"message": "Process Simulator API"}

@app.post("/processes", response_model=Process)
async def create_process(process: ProcessCreate):
    # Use ValidationService for comprehensive validation
    validation_errors = ValidationService.validate_process_creation(process.dict())
    if validation_errors:
        raise HTTPException(status_code=400, detail="; ".join(validation_errors))

    new_process = Process(**process.dict())
    new_process.remaining_time = new_process.burst_time
    processes.append(new_process)
    return new_process

@app.get("/processes", response_model=List[Process])
async def get_processes():
    return processes

@app.put("/processes/{process_id}", response_model=Process)
async def update_process(process_id: int, updated_process: Process):
    # Use ValidationService for comprehensive validation
    validation_errors = ValidationService.validate_process_update(process_id, updated_process.dict())
    if validation_errors:
        raise HTTPException(status_code=400, detail="; ".join(validation_errors))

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
async def start_simulation(request: StartSimulationRequest):
    global is_simulating, current_algorithm
    if is_simulating:
        raise HTTPException(status_code=400, detail="Simulation already running")

    # Validate algorithm
    valid_algorithms = ["fifo", "round_robin", "priority", "multilevel"]
    if request.algorithm not in valid_algorithms:
        raise HTTPException(status_code=400, detail=f"Invalid algorithm. Valid options: {', '.join(valid_algorithms)}")

    # Check if there are processes to simulate
    if not processes:
        raise HTTPException(status_code=400, detail="No processes available for simulation")

    current_algorithm = request.algorithm
    is_simulating = True
    # Start simulation in background
    asyncio.create_task(run_simulation())
    return {"message": "Simulation started"}

@app.post("/simulation/stop")
async def stop_simulation():
    global is_simulating, is_paused
    is_simulating = False
    is_paused = False
    return {"message": "Simulation stopped"}

@app.post("/simulation/pause")
async def pause_simulation():
    global is_paused
    if not is_simulating:
        raise HTTPException(status_code=400, detail="Simulation not running")
    is_paused = True
    return {"message": "Simulation paused"}

@app.post("/simulation/resume")
async def resume_simulation():
    global is_paused
    if not is_simulating:
        raise HTTPException(status_code=400, detail="Simulation not running")
    is_paused = False
    return {"message": "Simulation resumed"}

@app.post("/simulation/reset")
async def reset_simulation():
    global is_simulating, is_paused, simulation_time
    is_simulating = False
    is_paused = False
    simulation_time = 0
    reset_processes()
    return {"message": "Simulation reset"}

@app.post("/simulation/step")
async def step_simulation():
    global simulation_time
    if not is_simulating:
        raise HTTPException(status_code=400, detail="Simulation not running")
    if not is_paused:
        raise HTTPException(status_code=400, detail="Simulation must be paused to step")
    simulation_time += 1
    update_processes()
    return {"message": "Simulation stepped"}

@app.get("/simulation/status", response_model=SimulationStatus)
async def get_simulation_status():
    running_processes = sum(1 for p in processes if p.state == ProcessState.RUNNING)
    cpu_usage = (running_processes / 1.0) * 100 if processes else 0  # Assuming single CPU
    memory_usage = sum(p.burst_time for p in processes if p.state != ProcessState.FINISHED) / 100 * 100  # Mock memory usage

    # Calculate comprehensive metrics
    completed_processes = [p for p in processes if p.state == ProcessState.FINISHED]
    total_processes_count = len(processes)
    completed_count = len(completed_processes)
    blocked_count = sum(1 for p in processes if p.state == ProcessState.BLOCKED)
    ready_count = sum(1 for p in processes if p.state == ProcessState.READY)

    # Throughput: processes completed per time unit (if simulation is running)
    throughput = completed_count / max(simulation_time, 1) if simulation_time > 0 else 0.0

    # Average turnaround time: time from arrival to completion
    if completed_processes:
        total_turnaround = sum(p.finish_time - p.arrival_time for p in completed_processes if p.finish_time)
        average_turnaround_time = total_turnaround / len(completed_processes)
    else:
        average_turnaround_time = 0.0

    # Average waiting time: time spent in ready queue
    if completed_processes:
        total_waiting = sum((p.finish_time - p.arrival_time - p.burst_time) for p in completed_processes if p.finish_time)
        average_waiting_time = max(0, total_waiting / len(completed_processes))
    else:
        average_waiting_time = 0.0

    # Average response time: time from arrival to first execution
    if completed_processes:
        total_response = sum(p.start_time - p.arrival_time for p in completed_processes if p.start_time)
        average_response_time = total_response / len(completed_processes)
    else:
        average_response_time = 0.0

    return SimulationStatus(
        current_time=simulation_time,
        processes=processes,
        cpu_usage=cpu_usage,
        memory_usage=memory_usage,
        is_running=is_simulating,
        throughput=throughput,
        average_turnaround_time=average_turnaround_time,
        average_waiting_time=average_waiting_time,
        average_response_time=average_response_time,
        total_processes=total_processes_count,
        completed_processes=completed_count,
        blocked_processes=blocked_count,
        ready_processes=ready_count
    )

async def run_simulation():
    global simulation_time, is_simulating, is_paused
    while is_simulating:
        if not is_paused:
            await asyncio.sleep(1)  # Simulate 1 time unit per second
            simulation_time += 1
            update_processes()

            # Check if all processes are finished, if so, reset them to repeat the simulation
            if all(p.state == ProcessState.FINISHED for p in processes):
                reset_processes()
                simulation_time = 0  # Reset simulation time for new cycle
        else:
            await asyncio.sleep(0.1)  # Check pause status more frequently

def update_processes():
    global processes
    if current_algorithm == "fifo":
        fifo_scheduler()
    elif current_algorithm == "round_robin":
        round_robin_scheduler()
    elif current_algorithm == "priority":
        priority_scheduler()
    elif current_algorithm == "multilevel":
        multilevel_scheduler()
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

    # Reset multilevel scheduler queues
    if hasattr(multilevel_scheduler, 'queues'):
        multilevel_scheduler.queues = [deque() for _ in range(3)]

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

def multilevel_scheduler():
    """Multilevel Feedback Queue scheduling with aging and preemption"""
    # Define queue levels with different time quantums
    # Queue 0: Highest priority, RR with quantum 2
    # Queue 1: Medium priority, RR with quantum 4
    # Queue 2: Lowest priority, FCFS

    # Initialize queues if not already done
    if not hasattr(multilevel_scheduler, 'queues'):
        multilevel_scheduler.queues = [deque() for _ in range(3)]
        multilevel_scheduler.time_quantums = [2, 4, float('inf')]  # Last queue is FCFS

    queues = multilevel_scheduler.queues
    time_quantums = multilevel_scheduler.time_quantums

    # Add newly arrived processes to highest priority queue
    for p in processes:
        if p.arrival_time <= simulation_time and p.state == ProcessState.READY and not any(p in q for q in queues):
            queues[0].append(p)

    running = next((p for p in processes if p.state == ProcessState.RUNNING), None)

    if running:
        # Check if current process should be demoted or finished
        current_queue_level = next((i for i, q in enumerate(queues) if running in q), -1)
        if current_queue_level >= 0:
            running.remaining_time -= 1
            if running.remaining_time <= 0:
                running.state = ProcessState.FINISHED
                running.finish_time = simulation_time
                queues[current_queue_level].remove(running)
            elif simulation_time % time_quantums[current_queue_level] == 0 and current_queue_level < 2:
                # Time quantum expired, demote to lower queue
                running.state = ProcessState.READY
                queues[current_queue_level].remove(running)
                queues[current_queue_level + 1].append(running)
        else:
            # Process not in any queue, finish it
            running.remaining_time -= 1
            if running.remaining_time <= 0:
                running.state = ProcessState.FINISHED
                running.finish_time = simulation_time

    # Select next process from highest priority non-empty queue
    if not running or running.state != ProcessState.RUNNING:
        for level in range(3):
            if queues[level]:
                next_process = queues[level].popleft()
                next_process.state = ProcessState.RUNNING
                if not next_process.start_time:
                    next_process.start_time = simulation_time
                break
