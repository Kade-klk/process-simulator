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
