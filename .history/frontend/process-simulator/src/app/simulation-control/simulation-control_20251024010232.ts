import { Component, OnInit, OnDestroy, Input } from '@angular/core';
import { Subscription, interval } from 'rxjs';
import { SimulationStatus, Process } from '../process';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-simulation-control',
  standalone: false,
  templateUrl: './simulation-control.html',
  styleUrl: './simulation-control.css',
})
export class SimulationControl implements OnInit, OnDestroy {
  @Input() controlTab: string = 'basic';
  simulationStatus: SimulationStatus | null = null;
  selectedAlgorithm: string = 'fifo';
  timeQuantum: number = 2;
  preemptionEnabled: boolean = true;
  blockingEnabled: boolean = true;
  private subscription: Subscription = new Subscription();

  // Process management properties
  processes: Process[] = [];
  showProcessForm: boolean = false;
  editingProcess: Process | null = null;
  newProcess: Partial<Process> = {
    name: '',
    arrival_time: 0,
    burst_time: 1,
    priority: 1
  };

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadSimulationStatus();
    this.loadProcesses();
    // Poll for status updates every 1 second
    this.subscription = interval(1000).subscribe(() => {
      this.loadSimulationStatus();
    });
  }

  ngOnDestroy() {
    this.subscription.unsubscribe();
  }

  loadSimulationStatus() {
    this.apiService.getSimulationStatus().subscribe({
      next: (status) => {
        this.simulationStatus = status;
      },
      error: (error) => {
        console.error('Error loading simulation status:', error);
      }
    });
  }

  startSimulation() {
    this.apiService.startSimulation(this.selectedAlgorithm).subscribe({
      next: () => {
        console.log('Simulation started');
      },
      error: (error) => {
        console.error('Error starting simulation:', error);
      }
    });
  }

  stopSimulation() {
    this.apiService.stopSimulation().subscribe({
      next: () => {
        console.log('Simulation stopped');
      },
      error: (error) => {
        console.error('Error stopping simulation:', error);
      }
    });
  }

  pauseSimulation() {
    this.apiService.pauseSimulation().subscribe({
      next: () => {
        console.log('Simulation paused');
      },
      error: (error) => {
        console.error('Error pausing simulation:', error);
      }
    });
  }

  resumeSimulation() {
    this.apiService.resumeSimulation().subscribe({
      next: () => {
        console.log('Simulation resumed');
      },
      error: (error) => {
        console.error('Error resuming simulation:', error);
      }
    });
  }

  resetSimulation() {
    this.apiService.resetSimulation().subscribe({
      next: () => {
        console.log('Simulation reset');
      },
      error: (error) => {
        console.error('Error resetting simulation:', error);
      }
    });
  }

  stepSimulation() {
    this.apiService.stepSimulation().subscribe({
      next: () => {
        console.log('Simulation stepped');
      },
      error: (error) => {
        console.error('Error stepping simulation:', error);
      }
    });
  }

  applyAdvancedSettings() {
    // Aquí se podrían enviar configuraciones avanzadas al backend
    console.log('Advanced settings applied:', {
      timeQuantum: this.timeQuantum,
      preemptionEnabled: this.preemptionEnabled,
      blockingEnabled: this.blockingEnabled
    });
  }

  // Process management methods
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

  showCreateProcessForm() {
    this.editingProcess = null;
    this.newProcess = {
      name: '',
      arrival_time: 0,
      burst_time: 1,
      priority: 1
    };
    this.showProcessForm = true;
  }

  editProcess(process: Process) {
    this.editingProcess = process;
    this.newProcess = { ...process };
    this.showProcessForm = true;
  }

  saveProcess() {
    if (this.editingProcess) {
      // Update existing process
      this.apiService.updateProcess(this.editingProcess.id, this.newProcess as Process).subscribe({
        next: (updatedProcess) => {
          const index = this.processes.findIndex(p => p.id === updatedProcess.id);
          if (index !== -1) {
            this.processes[index] = updatedProcess;
          }
          this.showProcessForm = false;
          this.editingProcess = null;
        },
        error: (error) => {
          console.error('Error updating process:', error);
        }
      });
    } else {
      // Create new process
      this.apiService.createProcess(this.newProcess as Process).subscribe({
        next: (createdProcess) => {
          this.processes.push(createdProcess);
          this.showProcessForm = false;
        },
        error: (error) => {
          console.error('Error creating process:', error);
        }
      });
    }
  }

  deleteProcess(process: Process) {
    if (confirm(`¿Estás seguro de que quieres eliminar el proceso "${process.name}"?`)) {
      this.apiService.deleteProcess(process.id).subscribe({
        next: () => {
          this.processes = this.processes.filter(p => p.id !== process.id);
        },
        error: (error) => {
          console.error('Error deleting process:', error);
        }
      });
    }
  }

  cancelProcessForm() {
    this.showProcessForm = false;
    this.editingProcess = null;
  }
}
