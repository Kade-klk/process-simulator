import { Component, OnInit, OnDestroy, ViewChild, ElementRef } from '@angular/core';
import { Subscription, interval } from 'rxjs';
import { Chart, ChartConfiguration, ChartType } from 'chart.js/auto';
import { SimulationStatus } from '../process';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-charts',
  standalone: false,
  templateUrl: './charts.html',
  styleUrl: './charts.css',
})
export class Charts implements OnInit, OnDestroy {
  @ViewChild('cpuChart', { static: true }) cpuChartRef!: ElementRef;
  @ViewChild('memoryChart', { static: true }) memoryChartRef!: ElementRef;

  private cpuChart: Chart | null = null;
  private memoryChart: Chart | null = null;
  private subscription: Subscription = new Subscription();

  cpuData: number[] = [];
  memoryData: number[] = [];
  timeLabels: string[] = [];

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.initializeCharts();
    this.loadSimulationStatus();
    // Poll for status updates every 1 second
    this.subscription = interval(1000).subscribe(() => {
      this.loadSimulationStatus();
    });
  }

  ngOnDestroy() {
    this.subscription.unsubscribe();
    if (this.cpuChart) {
      this.cpuChart.destroy();
    }
    if (this.memoryChart) {
      this.memoryChart.destroy();
    }
  }

  initializeCharts() {
    const cpuConfig: ChartConfiguration = {
      type: 'line',
      data: {
        labels: this.timeLabels,
        datasets: [{
          label: 'CPU Usage (%)',
          data: this.cpuData,
          borderColor: 'rgb(75, 192, 192)',
          tension: 0.1
        }]
      },
      options: {
        responsive: true,
        scales: {
          y: {
            beginAtZero: true,
            max: 100
          }
        }
      }
    };

    const memoryConfig: ChartConfiguration = {
      type: 'line',
      data: {
        labels: this.timeLabels,
        datasets: [{
          label: 'Memory Usage (%)',
          data: this.memoryData,
          borderColor: 'rgb(255, 99, 132)',
          tension: 0.1
        }]
      },
      options: {
        responsive: true,
        scales: {
          y: {
            beginAtZero: true,
            max: 100
          }
        }
      }
    };

    this.cpuChart = new Chart(this.cpuChartRef.nativeElement, cpuConfig);
    this.memoryChart = new Chart(this.memoryChartRef.nativeElement, memoryConfig);
  }

  loadSimulationStatus() {
    this.apiService.getSimulationStatus().subscribe({
      next: (status) => {
        this.updateCharts(status);
      },
      error: (error) => {
        console.error('Error loading simulation status:', error);
      }
    });
  }

  updateCharts(status: SimulationStatus) {
    this.cpuData.push(status.cpu_usage);
    this.memoryData.push(status.memory_usage);
    this.timeLabels.push(status.current_time.toString());

    // Keep only last 20 data points
    if (this.cpuData.length > 20) {
      this.cpuData.shift();
      this.memoryData.shift();
      this.timeLabels.shift();
    }

    if (this.cpuChart) {
      this.cpuChart.update();
    }
    if (this.memoryChart) {
      this.memoryChart.update();
    }
  }
}
