import { ComponentFixture, TestBed } from '@angular/core/testing';

import { SimulationControl } from './simulation-control';

describe('SimulationControl', () => {
  let component: SimulationControl;
  let fixture: ComponentFixture<SimulationControl>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [SimulationControl]
    })
    .compileComponents();

    fixture = TestBed.createComponent(SimulationControl);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
