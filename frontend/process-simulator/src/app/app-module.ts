import { NgModule, provideBrowserGlobalErrorListeners } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { HttpClientModule } from '@angular/common/http';
import { FormsModule } from '@angular/forms';

import { AppRoutingModule } from './app-routing-module';
import { App } from './app';
import { ProcessList } from './process-list/process-list';
import { ProcessForm } from './process-form/process-form';
import { SimulationControl } from './simulation-control/simulation-control';
import { Charts } from './charts/charts';

@NgModule({
  declarations: [
    App,
    ProcessList,
    ProcessForm,
    SimulationControl,
    Charts
  ],
  imports: [
    BrowserModule,
    AppRoutingModule,
    HttpClientModule,
    FormsModule
  ],
  providers: [
    provideBrowserGlobalErrorListeners()
  ],
  bootstrap: [App]
})
export class AppModule { }
