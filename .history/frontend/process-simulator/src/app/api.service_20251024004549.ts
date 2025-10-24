import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Process, SimulationStatus } from './process';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private baseUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) { }

  getProcesses(): Observable<Process[]> {
    return this.http.get<Process[]>(`${this.baseUrl}/processes`);
  }

  createProcess(process: Process): Observable<Process> {
    return this.http.post<Process>(`${this.baseUrl}/processes`, process);
  }

  updateProcess(id: number, process: Process): Observable<Process> {
    return this.http.put<Process>(`${this.baseUrl}/processes/${id}`, process);
  }

  deleteProcess(id: number): Observable<any> {
    return this.http.delete(`${this.baseUrl}/processes/${id}`);
  }

  startSimulation(algorithm: string = 'fifo'): Observable<any> {
    return this.http.post(`${this.baseUrl}/simulation/start`, { algorithm });
  }

  pauseSimulation(): Observable<any> {
    return this.http.post(`${this.baseUrl}/simulation/pause`, {});
  }

  resumeSimulation(): Observable<any> {
    return this.http.post(`${this.baseUrl}/simulation/resume`, {});
  }

  resetSimulation(): Observable<any> {
    return this.http.post(`${this.baseUrl}/simulation/reset`, {});
  }

  stepSimulation(): Observable<any> {
    return this.http.post(`${this.baseUrl}/simulation/step`, {});
  }

  stopSimulation(): Observable<any> {
    return this.http.post(`${this.baseUrl}/simulation/stop`, {});
  }

  getSimulationStatus(): Observable<SimulationStatus> {
    return this.http.get<SimulationStatus>(`${this.baseUrl}/simulation/status`);
  }
}
