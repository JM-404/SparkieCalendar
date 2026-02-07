export type AssistantAction = {
  type: string;
  payload: Record<string, unknown>;
};

export type AssistantResponse = {
  ok: boolean;
  actions?: AssistantAction[];
  execute?: { ok: boolean; results?: unknown; error?: string };
  error?: string;
};

export type ActivitySummary = {
  ok: boolean;
  total_seconds?: number;
  deep_work_seconds?: number;
  meeting_seconds?: number;
  entertainment_seconds?: number;
  top_apps?: [string, number][];
  longest_not_afk_seconds?: number;
  longest_not_afk_start?: string | null;
  longest_not_afk_end?: string | null;
  longest_not_afk_error?: string;
  error?: string;
};

export type CalendarEvent = {
  title: string;
  calendar: string;
  start: string;
  end: string;
};

export type TodoTask = {
  title: string;
  list: string;
  completed_at?: string | null;
};

export type DashboardResponse = {
  ok: boolean;
  events: CalendarEvent[];
  completed: TodoTask[];
  completed_count?: number;
  coffee_distance?: string;
  error?: string;
};

export type ReviewLastResponse = {
  ok: boolean;
  last?: { created_at: string; date: string; path: string };
  error?: string;
};

const API_BASE = "http://127.0.0.1:3078";

export async function assistantCommand(
  text: string,
  execute = false,
  mode?: "auto" | "event" | "todo" | "breakdown"
): Promise<AssistantResponse> {
  const res = await fetch(`${API_BASE}/assistant/command`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, execute, mode })
  });
  return res.json();
}

export async function assistantCommit(): Promise<{ ok: boolean; results?: unknown; error?: string }> {
  const res = await fetch(`${API_BASE}/assistant/commit`, {
    method: "POST",
    headers: { "Content-Type": "application/json" }
  });
  return res.json();
}

export async function fetchActivityToday(): Promise<ActivitySummary> {
  const res = await fetch(`${API_BASE}/activity/today`);
  return res.json();
}

export async function fetchDashboardToday(): Promise<DashboardResponse> {
  const res = await fetch(`${API_BASE}/dashboard/today`);
  return res.json();
}


export async function generateReview(date?: string): Promise<{ ok: boolean; path?: string; error?: string }>
{
  const res = await fetch(`${API_BASE}/review/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ date })
  });
  return res.json();
}

export async function fetchReviewLast(): Promise<ReviewLastResponse> {
  const res = await fetch(`${API_BASE}/review/last`);
  return res.json();
}
