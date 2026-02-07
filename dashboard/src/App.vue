<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import {
  assistantCommand,
  assistantCommit,
  fetchActivityToday,
  fetchDashboardToday,
  fetchReviewLast,
  generateReview,
  type AssistantAction,
  type ActivitySummary,
  type CalendarEvent,
  type TodoTask
} from "./api";

const params = new URLSearchParams(window.location.search);
const windowType = params.get("window") || "main";

const input = ref("");
const actions = ref<AssistantAction[]>([]);
const status = ref<"idle" | "loading" | "error" | "ok">("idle");
const errorMsg = ref("");
const mode = ref<"auto" | "breakdown">("auto");
let timer: number | undefined;
let lastPreviewKey = "";

const activity = ref<ActivitySummary>({ ok: false });
const events = ref<CalendarEvent[]>([]);
const completed = ref<TodoTask[]>([]);
const completedCount = ref(0);
const coffeeDistance = ref("");
const dashboardError = ref("");
const loadingDashboard = ref(true);
const reviewStatus = ref<"idle" | "loading" | "ok" | "error">("idle");
const reviewMsg = ref("");
const reviewLastAt = ref("");
const reviewLastPath = ref("");

let refreshTimer: number | undefined;
let retryTimer: number | undefined;

const today = new Date();
const todayLabel = today.toLocaleDateString("zh-CN", { year: "numeric", month: "long", day: "numeric", weekday: "long" });

const isFloating = computed(() => windowType === "floating");

const parseInput = async () => {
  if (!input.value.trim()) {
    actions.value = [];
    status.value = "idle";
    return;
  }
  try {
    const res = await assistantCommand(input.value.trim(), false, mode.value);
    if (!res.ok) throw new Error(res.error || "解析失败");
    actions.value = res.actions || [];
    status.value = "ok";
  } catch (err) {
    status.value = "error";
    errorMsg.value = err instanceof Error ? err.message : "解析失败";
  }
};

const scheduleParse = () => {
  if (!isFloating.value) return;
  status.value = "loading";
  if (timer) window.clearTimeout(timer);
  timer = window.setTimeout(() => {
    const key = `${mode.value}::${input.value.trim()}`;
    if (key === lastPreviewKey) return;
    lastPreviewKey = key;
    parseInput();
  }, 1200);
};

const onInput = () => {
  scheduleParse();
};

const execute = async () => {
  status.value = "loading";
  try {
    const res = await assistantCommit();
    if (!res.ok) throw new Error(res.error || "执行失败");
    status.value = "ok";
  } catch (err) {
    status.value = "error";
    errorMsg.value = err instanceof Error ? err.message : "执行失败";
  }
};

const formatHM = (seconds?: number) => {
  if (!seconds || Number.isNaN(seconds)) return "0h 0m";
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  return `${h}h ${m}m`;
};

const refreshDashboard = async () => {
  loadingDashboard.value = true;
  dashboardError.value = "";
  try {
    const [activityRes, dashboardRes] = await Promise.all([
      fetchActivityToday(),
      fetchDashboardToday()
    ]);
    activity.value = activityRes;
    events.value = dashboardRes.events || [];
    completed.value = dashboardRes.completed || [];
    completedCount.value = dashboardRes.completed_count || completed.value.length;
    coffeeDistance.value = dashboardRes.coffee_distance || "";
    if (!dashboardRes.ok) {
      dashboardError.value = dashboardRes.error || "加载失败";
    }
  } catch (err) {
    dashboardError.value = err instanceof Error ? err.message : "加载失败";
  } finally {
    loadingDashboard.value = false;
  }
};

const scheduleRetry = () => {
  if (retryTimer) window.clearTimeout(retryTimer);
  retryTimer = window.setTimeout(() => {
    refreshDashboard();
  }, 1500);
};

const runReview = async () => {
  reviewStatus.value = "loading";
  reviewMsg.value = "";
  try {
    const res = await generateReview();
    if (!res.ok) throw new Error(res.error || "生成失败");
    reviewStatus.value = "ok";
    reviewMsg.value = res.path || "已生成";
    loadLastReview();
  } catch (err) {
    reviewStatus.value = "error";
    reviewMsg.value = err instanceof Error ? err.message : "生成失败";
  }
};

const loadLastReview = async () => {
  try {
    const res = await fetchReviewLast();
    if (res.ok && res.last) {
      reviewLastAt.value = new Date(res.last.created_at).toLocaleString("zh-CN");
      reviewLastPath.value = res.last.path;
    }
  } catch {
    // ignore
  }
};

onMounted(() => {
  if (windowType === "main") {
    refreshDashboard();
    scheduleRetry();
    loadLastReview();
  }
});

onUnmounted(() => {
  if (retryTimer) window.clearTimeout(retryTimer);
});

watch(mode, () => {
  scheduleParse();
});
</script>

<template>
  <main v-if="windowType === 'main'" class="dashboard">
    <header class="dash-header">
      <div>
        <div class="dash-title">Dashboard</div>
        <div class="dash-date">{{ todayLabel }}</div>
        <div class="dash-hint">⌘⇧/ 呼出助手</div>
      </div>
      <div class="dash-actions">
        <button class="ghost" @click="refreshDashboard" :disabled="loadingDashboard">刷新数据</button>
        <button class="primary" @click="runReview" :disabled="reviewStatus === 'loading'">生成今日复盘</button>
      </div>
    </header>

    <section class="kpi-grid">
      <div class="kpi">
        <div class="kpi-label">总使用时长</div>
        <div class="kpi-value">{{ formatHM(activity.total_seconds) }}</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">深度工作</div>
        <div class="kpi-value">{{ formatHM(activity.deep_work_seconds) }}</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">今日已完成量</div>
        <div class="kpi-value">{{ completedCount }}</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">当前距咖啡馆</div>
        <div class="kpi-value">{{ coffeeDistance || "--" }} km</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">单次专注</div>
        <div class="kpi-value">{{ formatHM(activity.longest_not_afk_seconds) }}</div>
      </div>
    </section>

    <section class="content-grid">
      <div class="card">
        <div class="card-title">Activity 分类</div>
        <div v-if="activity.ok" class="list">
          <div v-for="app in activity.top_apps || []" :key="app[0]" class="list-row">
            <span>{{ app[0] }}</span>
            <span>{{ formatHM(app[1]) }}</span>
          </div>
          <div v-if="!(activity.top_apps || []).length" class="muted">暂无数据</div>
        </div>
        <div v-else class="muted">{{ activity.error || "ActivityWatch 未连接" }}</div>
      </div>

      <div class="card">
        <div class="card-title">今日事件</div>
        <div class="list">
          <div v-for="evt in events" :key="evt.title + evt.start" class="list-row">
            <span>{{ evt.title }}</span>
            <span class="muted">{{ evt.start.split(" ").slice(1).join(" ") }}</span>
          </div>
          <div v-if="!events.length" class="muted">暂无事件</div>
        </div>
      </div>

      <div class="card">
        <div class="card-title">今日已完成</div>
        <div class="list">
          <div v-for="task in completed" :key="task.title + task.list" class="list-row">
            <span>{{ task.title }}</span>
            <span class="muted">{{ task.list }}</span>
          </div>
          <div v-if="!completed.length" class="muted">暂无完成项</div>
        </div>
      </div>

      <div class="card">
        <div class="card-title">复盘状态</div>
        <div class="muted" v-if="reviewLastAt">上次生成：{{ reviewLastAt }}</div>
        <div class="muted" v-if="reviewLastPath">路径：{{ reviewLastPath }}</div>
        <div class="muted" v-if="reviewStatus === 'idle'">尚未生成</div>
        <div class="muted" v-if="reviewStatus === 'loading'">生成中...</div>
        <div class="muted" v-if="reviewStatus === 'ok'">已写入：{{ reviewMsg }}</div>
        <div class="muted error" v-if="reviewStatus === 'error'">{{ reviewMsg }}</div>
      </div>
    </section>

    <div v-if="dashboardError" class="error">{{ dashboardError }}</div>
  </main>

  <main v-else-if="windowType === 'floating'" class="floating">
    <div class="floating-header" data-tauri-drag-region>Sparkie Assistant</div>
    <div class="floating-body">
      <p class="hint">输入任务 / 日程 / 调整指令</p>
      <div class="mode-picker">
        <button
          class="mode-btn"
          :class="{ active: mode === 'auto' }"
          @click="mode = 'auto'"
        >
          解析
        </button>
        <button
          class="mode-btn"
          :class="{ active: mode === 'breakdown' }"
          @click="mode = 'breakdown'"
        >
          拆解
        </button>
      </div>
      <textarea
        class="input"
        placeholder="例如：明天 10:00 安排 1:1 会议"
        v-model="input"
        @input="onInput"
      ></textarea>

      <div class="result" v-if="actions.length">
        <div class="result-title">预览 Actions</div>
        <div v-for="(action, idx) in actions" :key="idx" class="result-block">
          <div class="result-line">类型：{{ action.type }}</div>
          <pre class="payload">{{ action.payload }}</pre>
        </div>
      </div>

      <div class="status" v-if="status === 'loading'">处理中...</div>
      <div class="status error" v-if="status === 'error'">{{ errorMsg }}</div>

      <button class="btn" @click="execute">确认执行</button>
    </div>
  </main>

  <main v-else class="mini">
    ⌘⇧/ 呼出助手 · 已开启悬浮窗
  </main>
</template>
