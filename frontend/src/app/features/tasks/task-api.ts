import { inject, Injectable } from "@angular/core";
import { HttpClient } from "@angular/common/http";
export type Priority = "low" | "medium" | "high";
export type Status = "pending" | "completed";
export interface Draft {
  title: string;
  description: string | null;
  priority: Priority;
  due_date: string | null;
}
export interface Task extends Draft {
  id: string;
  status: Status;
  created_at: string;
}
export interface Page {
  items: Task[];
  total: number;
  page: number;
  page_size: number;
}
export const labels = { low: "Baja", medium: "Media", high: "Alta" };
@Injectable({ providedIn: "root" })
export class TaskApi {
  private http = inject(HttpClient);
  private url = "/api/v1/tasks";
  list(params: Record<string, string | number>) {
    return this.http.get<{ data: Page }>(this.url, { params });
  }
  get(id: string) {
    return this.http.get<{ data: Task }>(this.url + "/" + id);
  }
  create(body: Draft) {
    return this.http.post<{ data: Task }>(this.url, body);
  }
  patch(id: string, changes: Partial<Draft & { status: Status }>) {
    return this.http.patch<{ data: Task }>(this.url + "/" + id, changes);
  }
  remove(id: string) {
    return this.http.delete<void>(this.url + "/" + id);
  }
}
