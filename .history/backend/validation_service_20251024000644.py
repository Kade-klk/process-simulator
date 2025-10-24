from typing import List, Optional
from models import Process, ProcessState
from shared import processes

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
        """Ensure only one process can be running at a time"""
        running_count = sum(1 for p in processes if p.state == ProcessState.RUNNING and p.id != new_process_id)
        return running_count == 0

    @staticmethod
    def validate_arrival_time(arrival_time: int) -> bool:
        """Validate arrival time is non-negative"""
        return arrival_time >= 0

    @staticmethod
    def validate_process_creation(process_data: dict) -> List[str]:
        """Comprehensive validation for process creation"""
        errors = []

        # Required fields
        required_fields = ['id', 'name', 'arrival_time', 'burst_time', 'priority', 'memoria']
        for field in required_fields:
            if field not in process_data or process_data[field] is None:
                errors.append(f"Missing required field: {field}")

        if errors:
            return errors

        # Unique PID
        if not ValidationService.validate_unique_pid(process_data['id']):
            errors.append("Process ID already exists")

        # Parent exists
        if process_data.get('pid_padre') is not None and not ValidationService.validate_parent_exists(process_data['pid_padre']):
            errors.append("Parent process does not exist")

        # Burst time
        if not ValidationService.validate_burst_time(process_data['burst_time']):
            errors.append("Burst time must be positive")

        # Priority
        if not ValidationService.validate_priority(process_data['priority']):
            errors.append("Priority must be between 1 and 5")

        # Memory
        if not ValidationService.validate_memory(process_data['memoria']):
            errors.append("Memory must be positive")

        # Arrival time
        if not ValidationService.validate_arrival_time(process_data['arrival_time']):
            errors.append("Arrival time must be non-negative")

        return errors

    @staticmethod
    def validate_process_update(process_id: int, update_data: dict) -> List[str]:
        """Comprehensive validation for process update"""
        errors = []

        # Check if process exists
        process = next((p for p in processes if p.id == process_id), None)
        if not process:
            errors.append("Process not found")
            return errors

        # Unique PID if changing
        if 'id' in update_data and update_data['id'] != process_id:
            if not ValidationService.validate_unique_pid(update_data['id'], process_id):
                errors.append("Process ID already exists")

        # Parent exists if changing
        if 'pid_padre' in update_data and update_data['pid_padre'] is not None:
            if not ValidationService.validate_parent_exists(update_data['pid_padre']):
                errors.append("Parent process does not exist")

        # Burst time
        if 'burst_time' in update_data:
            remaining_time = update_data.get('remaining_time', process.remaining_time)
            if not ValidationService.validate_burst_time(update_data['burst_time'], remaining_time):
                errors.append("Burst time must be positive and >= remaining time")

        # Priority
        if 'priority' in update_data and not ValidationService.validate_priority(update_data['priority']):
            errors.append("Priority must be between 1 and 5")

        # Memory
        if 'memoria' in update_data and not ValidationService.validate_memory(update_data['memoria']):
            errors.append("Memory must be positive")

        # Arrival time
        if 'arrival_time' in update_data and not ValidationService.validate_arrival_time(update_data['arrival_time']):
            errors.append("Arrival time must be non-negative")

        # State transition
        if 'state' in update_data and not ValidationService.validate_state_transition(process.state, update_data['state']):
            errors.append(f"Invalid state transition from {process.state} to {update_data['state']}")

        # Single running process
        if 'state' in update_data and update_data['state'] == ProcessState.RUNNING:
            if not ValidationService.validate_single_running_process(process_id):
                errors.append("Only one process can be running at a time")

        return errors
