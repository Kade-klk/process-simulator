from pydantic import BaseModel, Field, validator
from typing import List, Optional
from enum import Enum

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
        from shared import processes
        if any(p.id == v for p in processes):
            raise ValueError('Process ID already exists')
        return v

    @validator('pid_padre')
    def validate_parent_exists(cls, v):
        from shared import processes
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
        from shared import processes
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
    throughput: float = 0.0  # Processes completed per time unit
    average_turnaround_time: float = 0.0  # Average time from arrival to completion
    average_waiting_time: float = 0.0  # Average time spent waiting in ready queue
    average_response_time: float = 0.0  # Average time from arrival to first execution
    total_processes: int = 0
    completed_processes: int = 0
    blocked_processes: int = 0
    ready_processes: int = 0
