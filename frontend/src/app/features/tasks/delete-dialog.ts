import { Component, inject } from "@angular/core";
import { MatDialogModule, MAT_DIALOG_DATA } from "@angular/material/dialog";
import { MatButtonModule } from "@angular/material/button";
@Component({
  imports: [MatDialogModule, MatButtonModule],
  template: ` <h2 mat-dialog-title>¿Eliminar esta tarea?</h2>
    <mat-dialog-content
      ><strong>{{ title }}</strong>
      <p>Esta acción no se puede deshacer.</p></mat-dialog-content
    >
    <mat-dialog-actions
      ><button mat-button mat-dialog-close>Cancelar</button
      ><button mat-flat-button class="danger" [mat-dialog-close]="true">
        Eliminar
      </button></mat-dialog-actions
    >`,
})
export class DeleteDialog {
  title = inject<string>(MAT_DIALOG_DATA);
}
