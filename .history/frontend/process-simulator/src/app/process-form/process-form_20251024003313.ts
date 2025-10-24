import { Component } from '@angular/core';
import { Process } from '../process';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-process-form',
  standalone: false,
  templateUrl: './process-form.html',
  styleUrl: './process-form.css',
})
export class ProcessForm {
  process: Process = {
    id: 0,
    name: '',
    arrival_time: 0,
    burst_time: 10,
    priority: 1,
    remaining_time: 0,
    state: 'ready'
  };

  constructor(private apiService: ApiService) {}

  onSubmit() {
    this.process.remaining_time = this.process.burst_time;
    this.apiService.createProcess(this.process).subscribe({
      next: (createdProcess) => {
        console.log('Process created:', createdProcess);
        this.resetForm();
      },
      error: (error) => {
        console.error('Error creating process:', error);
      }
    });
  }

  resetForm() {
    this.process = {
      id: 0,
      name: '',
      arrival_time: 0,
      burst_time: 10,
      priority: 1,
      remaining_time: 0,
      state: 'ready'
    };
  }
}
