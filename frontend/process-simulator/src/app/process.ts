export interface Process {
  id: number;
  name: string;
  arrival_time: number;
  burst_time: number;
  priority: number;
  remaining_time: number;
  state: 'ready' | 'running' | 'blocked' | 'finished';
  start_time?: number;
  finish_time?: number;
  blocked_reason?: string;
}

export interface SimulationStatus {
  current_time: number;
  processes: Process[];
  cpu_usage: number;
  memory_usage: number;
  is_running: boolean;
  throughput: number;
  average_turnaround_time: number;
  average_waiting_time: number;
  average_response_time: number;
  total_processes: number;
  completed_processes: number;
  blocked_processes: number;
  ready_processes: number;
}
