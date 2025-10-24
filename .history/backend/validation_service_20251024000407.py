from typing import List, Optional
from .main import Process, ProcessState, processes

class ValidationService:
    @staticmethod
    def validate_unique_pid(pid: int, exclude_pid: Optional[int] = None) -> bool:
        """Check if PID is unique among existing processes"""
        for p in processes:
            if p.id == pid and p.id != exclude_pid:
                return False
        return True

    @staticmethod
    def validate_parent_exists(parent_pid: Optional[int]) -> bool:
        """Check if parent process exists"""
        if parent_pid is None:
            return True
        return any(p.id == parent_pid for p in processes)

    @staticmethod
    def validate_burst_time(burst_time: int, remaining_time: Optional[int] = None) -> bool:
        """Validate burst time is positive and >= remaining time if provided"""
        if burst_time <= 0:
            return False
        if remaining_time is not None and burst_time < remaining_time:
            return False
        return True

    @staticmethod
    def validate_priority(priority: int) -> bool:
        """Validate priority is between 1 and 5"""
        return 1 <= priority <= 5

    @staticmethod
    def validate_memory(memory: int) -> bool:
        """Validate memory is positive"""
        return memory > 0

    @staticmethod
    def validate_state_transition(current_state: ProcessState, new_state: ProcessState) -> bool:
        """Validate if state transition is allowed"""
        allowed_transitions = {
            ProcessState.READY: [ProcessState.RUNNING, ProcessState.BLOCKED, ProcessState.SUSPENDIDO],
            ProcessState.RUNNING: [ProcessState.READY, ProcessState.BLOCKED, ProcessState.FINISHED, ProcessState.SUSPENDIDO],
            ProcessState.BLOCKED: [ProcessState.READY, ProcessState.SUSPENDIDO],
            ProcessState.FINISHED: [],  # Terminal state
            ProcessState.SUSPENDIDO: [ProcessState.READY, ProcessState.BLOCKED]
        }
        return new_state in allowed_transitions.get(current_state, [])

    @staticmethod
    def validate_single_running_process(new_process_id: Optional[int] = None) -> bool:
