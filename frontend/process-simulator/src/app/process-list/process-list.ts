import { Component, OnInit, OnDestroy } from '@angular/core';
import { Subscription, interval } from 'rxjs';
import { Process } from '../process';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-process-list',
  standalone: false,
  templateUrl: './process-list.html',
  styleUrl: './process-list.css',
})
export class ProcessList implements OnInit, OnDestroy {
  processes: Process[] = [];
  selectedProcess: Process | null = null;
  private subscription: Subscription = new Subscription();

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadProcesses();
    // Poll for updates every 2 seconds
    this.subscription = interval(2000).subscribe(() => {
      this.loadProcesses();
    });
  }

  ngOnDestroy() {
    this.subscription.unsubscribe();
  }

  loadProcesses() {
    this.apiService.getProcesses().subscribe({
      next: (processes) => {
        this.processes = processes;
      },
      error: (error) => {
        console.error('Error loading processes:', error);
      }
    });
  }

  deleteProcess(id: number) {
    this.apiService.deleteProcess(id).subscribe({
      next: () => {
        this.loadProcesses();
      },
      error: (error) => {
        console.error('Error deleting process:', error);
      }
    });
  }

  getProcessesByState(state: string): Process[] {
    return this.processes.filter(p => p.state === state);
  }

  getRunningProcesses(): Process[] {
    return this.processes.filter(p => p.state === 'running');
  }

  getReadyProcesses(): Process[] {
    return this.processes.filter(p => p.state === 'ready');
  }

  getBlockedProcesses(): Process[] {
    return this.processes.filter(p => p.state === 'blocked');
  }

  getStateColor(state: string): string {
    switch (state) {
      case 'ready': return '#3b82f6'; // Azul
      case 'running': return '#22c55e'; // Verde
      case 'blocked': return '#ef4444'; // Rojo
      case 'finished': return '#6b7280'; // Gris
      default: return '#000000';
    }
  }

  refreshProcesses() {
    this.loadProcesses();
  }

  exportProcesses() {
    // TODO: Implement export functionality
    console.log('Exporting processes...');
  }

  getProcessClass(process: Process): string {
    return `process-${process.state}`;
  }

  showProcessDetails(process: Process) {
    this.selectedProcess = process;
  }

  closeModal() {
    this.selectedProcess = null;
  }

  getStatusClass(state: string): string {
    return `state-${state}`;
  }

  getStatusText(state: string): string {
    switch (state) {
      case 'ready': return 'Listo';
      case 'running': return 'Ejecutándose';
      case 'blocked': return 'Bloqueado';
      case 'finished': return 'Finalizado';
      default: return state;
    }
  }

  calculateWaitingTime(process: Process): number {
    if (process.start_time !== null && process.start_time !== undefined) {
      return process.start_time - process.arrival_time;
    }
    return 0;
  }

  calculateTurnaroundTime(process: Process): number {
    if (process.finish_time !== null && process.finish_time !== undefined) {
      return process.finish_time - process.arrival_time;
    }
    return 0;
  }

  editProcess(process: Process) {
    // TODO: Implement edit functionality
    console.log('Editing process:', process);
  }
}
