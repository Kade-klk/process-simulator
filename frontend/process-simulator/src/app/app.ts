import { Component, signal } from '@angular/core';

@Component({
  selector: 'app-root',
  templateUrl: './app.html',
  standalone: false,
  styleUrl: './app.css'
})
export class App {
  protected readonly title = signal('process-simulator');
  activeTab: string = 'system';
  controlTab: string = 'basic';
  currentAlgorithm: string = 'FIFO';
  activeProcessesCount: number = 0;

  // New properties for metrics
  isSimulationRunning: boolean = false;
  cpuUsage: number = 0;
  memoryUsage: number = 0;
  totalProcesses: number = 0;
  currentTime: number = 0;
  activeProcesses: number = 0;

  getCurrentAlgorithm(): string {
    return this.currentAlgorithm;
  }

  getActiveProcessesCount(): number {
    return this.activeProcessesCount;
  }

  setActiveTab(tab: string) {
    this.activeTab = tab;
  }

  setControlTab(tab: string) {
    this.controlTab = tab;
  }
}
