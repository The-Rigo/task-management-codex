import { Component, output } from "@angular/core";
@Component({
  selector: "task-filters",
  template: ` <div class="filters">
    <div class="tabs">
      @for (item of options; track item[0]) {
        <button
          type="button"
          [attr.aria-pressed]="status === item[0]"
          (click)="status = item[0]; apply()"
        >
          {{ item[1] }}
        </button>
      }
    </div>
    <select
      aria-label="Filtrar por prioridad"
      #level
      (change)="priority = level.value; apply()"
      [value]="priority"
    >
      <option value="">Todas las prioridades</option>
      <option value="low">Baja</option>
      <option value="medium">Media</option>
      <option value="high">Alta</option>
    </select>
  </div>`,
})
export class Filters {
  changed = output<Record<string, string>>();
  status = "";
  priority = "";
  options = [
    ["", "Todas"],
    ["pending", "Pendientes"],
    ["completed", "Completadas"],
  ];
  clear() {
    this.status = this.priority = "";
    this.apply();
  }
  apply() {
    const filters: Record<string, string> = {};
    if (this.status) filters["status"] = this.status;
    if (this.priority) filters["priority"] = this.priority;
    this.changed.emit(filters);
  }
}
