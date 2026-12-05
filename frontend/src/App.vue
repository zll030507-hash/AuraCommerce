<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'

import { ApiError, STAGE_ORDER, api, nextStageKey } from './api/client'
import type { Client } from './api/types'
import ClientList from './components/ClientList.vue'
import ClientProfile from './components/ClientProfile.vue'
import IcpPanel from './components/IcpPanel.vue'
import OutcomePanel from './components/OutcomePanel.vue'
import StagePipeline from './components/StagePipeline.vue'
import ToastStack from './components/ToastStack.vue'
import { useToast } from './composables/useToast'

const toast = useToast()

const clients = ref<Client[]>([])
const selected = ref<Client | null>(null)
const listLoading = ref(true)
const busy = ref(false)
const error = ref<string | null>(null)

const STAGE_ACTIONS: Record<string, (id: string) => Promise<Client>> = {
  analyzed: api.analysis,
  contacted: api.outreach,
  proposed: api.proposal,
  delivered: api.delivery,
  reviewed: api.review,
}

function describe(err: unknown): string {
  if (err instanceof ApiError) return err.message
  if (err instanceof Error) return err.message
  return String(err)
}

async function refreshList(): Promise<void> {
  clients.value = await api.listClients()
}

async function selectClient(id: string): Promise<void> {
  error.value = null
  try {
    selected.value = await api.getClient(id)
  } catch (err) {
    error.value = describe(err)
  }
}

async function bootstrap(): Promise<void> {
  listLoading.value = true
  error.value = null
  try {
    await refreshList()
    if (clients.value.length > 0) {
      await selectClient(clients.value[0].id)
    }
  } catch (err) {
    error.value = describe(err)
  } finally {
    listLoading.value = false
  }
}

function stageLabelOf(key: string): string {
  return STAGE_ORDER.find((item) => item.key === key)?.label ?? key
}

async function runNext(): Promise<void> {
  const current = selected.value
  if (!current) return

  const next = nextStageKey(current.stage)
  if (!next) return
  const action = STAGE_ACTIONS[next]
  if (!action) return

  busy.value = true
  error.value = null
  try {
    selected.value = await action(current.id)
    await refreshList()
    toast.push('success', `已完成「${stageLabelOf(next)}」`, `${current.company} 阶段已推进`)
  } catch (err) {
    const message = describe(err)
    error.value = message
    toast.push('error', '环节执行失败', message)
  } finally {
    busy.value = false
  }
}

async function runAll(): Promise<void> {
  const current = selected.value
  if (!current) return

  busy.value = true
  error.value = null
  try {
    selected.value = await api.runAll(current.id)
    await refreshList()
    toast.push('success', '一键跑完', `${current.company} 已完成全部五个环节`)
  } catch (err) {
    const message = describe(err)
    error.value = message
    toast.push('error', '一键跑完失败', message)
  } finally {
    busy.value = false
  }
}

async function resetDemo(): Promise<void> {
  const keepId = selected.value?.id
  busy.value = true
  error.value = null
  try {
    await api.reset()
    await refreshList()
    if (keepId) await selectClient(keepId)
    toast.push('info', '演示已重置', '所有客户回到初始状态')
  } catch (err) {
    const message = describe(err)
    error.value = message
    toast.push('error', '重置失败', message)
  } finally {
    busy.value = false
  }
}

function moveSelection(step: number): void {
  if (clients.value.length === 0) return
  const index = clients.value.findIndex((item) => item.id === selected.value?.id)
  const nextIndex = (index + step + clients.value.length) % clients.value.length
  void selectClient(clients.value[nextIndex].id)
}

function onKeydown(event: KeyboardEvent): void {
  if (event.altKey || event.metaKey || event.ctrlKey) return
  const target = event.target as HTMLElement | null
  if (target && ['INPUT', 'TEXTAREA', 'SELECT', 'BUTTON'].includes(target.tagName)) return

  if (event.key === 'ArrowDown' || event.key === 'ArrowRight') {
    event.preventDefault()
    moveSelection(1)
  } else if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') {
    event.preventDefault()
    moveSelection(-1)
  } else if (event.key === 'Enter' && selected.value) {
    event.preventDefault()
    void runNext()
  }
}

onMounted(() => {
  void bootstrap()
  window.addEventListener('keydown', onKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <div class="app">
    <header class="topbar">
      <div class="brand">
        <span class="mark" />
        <div class="brand-text">
          <div class="brand-line">
            <span class="app-name">AuraCommerce</span>
            <span class="pill pill--cyan">
              <span class="dot dot--cyan" />
              SCRIPT
            </span>
          </div>
          <span class="app-sub">AI 出海营销助手 · 从线索到成交的驾驶舱</span>
        </div>
      </div>

      <div class="ops">
        <span class="status">
          <span class="dot dot--live" />
          在线
        </span>

        <div class="segmented" role="group" aria-label="运行模式">
          <span class="seg seg--on">剧本</span>
          <span class="seg seg--off" title="未配置模型，自动回落到模板文案">模型</span>
        </div>

        <button class="btn" :disabled="busy || !selected" @click="runAll">一键跑完</button>
        <button class="btn btn--ghost" :disabled="busy" @click="resetDemo">重置</button>
      </div>
    </header>

    <div v-if="error" class="banner">{{ error }}</div>

    <main class="workspace">
      <ClientList
        :clients="clients"
        :selected-id="selected ? selected.id : ''"
        :loading="listLoading"
        @select="selectClient"
      />

      <section class="center">
        <template v-if="selected">
          <ClientProfile :client="selected" />
          <IcpPanel :icp="selected.icp" />
          <StagePipeline :stage="selected.stage" :busy="busy" :error="null" @run="runNext" />
        </template>
        <div v-else class="card empty">请从左侧选择一个客户。</div>
      </section>

      <OutcomePanel v-if="selected" :client="selected" />
      <aside v-else class="outcome card empty">选择客户后显示环节产出。</aside>
    </main>

    <ToastStack />
  </div>
</template>

<style scoped>
.app {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.topbar {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
  height: var(--topbar-h);
  padding: 0 20px;
  border-bottom: 1px solid var(--border);
  background: linear-gradient(180deg, rgba(30, 41, 66, 0.86), rgba(13, 20, 36, 0.72));
  backdrop-filter: blur(16px) saturate(1.2);
}

.topbar::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 122, 69, 0.55) 22%,
    rgba(34, 211, 238, 0.4) 58%,
    rgba(167, 139, 250, 0.35) 82%,
    transparent
  );
  pointer-events: none;
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  min-width: 0;
}

.mark {
  position: relative;
  width: 11px;
  height: 11px;
  border-radius: 3px;
  background: linear-gradient(150deg, var(--accent-bright), var(--accent));
  box-shadow:
    0 0 16px rgba(255, 122, 69, 0.75),
    0 0 0 3px rgba(255, 122, 69, 0.12);
}

.mark::after {
  content: '';
  position: absolute;
  inset: -4px;
  border-radius: 6px;
  border: 1px solid rgba(255, 122, 69, 0.6);
  animation: ringPulse 2.8s ease-out infinite;
}

@keyframes ringPulse {
  0% {
    transform: scale(0.75);
    opacity: 0.9;
  }
  70%,
  100% {
    transform: scale(1.7);
    opacity: 0;
  }
}

.brand-text {
  min-width: 0;
}

.brand-line {
  display: flex;
  align-items: center;
  gap: 9px;
}

.app-name {
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 0.01em;
}

.app-sub {
  display: block;
  margin-top: 1px;
  font-size: 10.5px;
  color: var(--text-dim);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ops {
  display: flex;
  align-items: center;
  gap: 10px;
}

.status {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 0 11px;
  height: 28px;
  border-radius: 999px;
  font-size: 11.5px;
  color: var(--success);
  background: var(--success-soft);
  border: 1px solid var(--success-line);
}

.segmented {
  display: inline-flex;
  padding: 2px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--border);
}

.seg {
  height: 24px;
  padding: 0 11px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  font-size: 11.5px;
}

.seg--on {
  color: #180a04;
  background: linear-gradient(180deg, var(--accent-bright), var(--accent));
  font-weight: 600;
}

.seg--off {
  color: var(--text-dim);
  cursor: not-allowed;
}

.banner {
  flex-shrink: 0;
  padding: 9px 20px;
  font-size: 12px;
  color: var(--danger);
  background: var(--danger-soft);
  border-bottom: 1px solid rgba(248, 113, 113, 0.22);
}

.workspace {
  flex: 1;
  min-height: 0;
  display: grid;
  grid-template-columns: var(--rail-left) minmax(0, 1fr) var(--rail-right);
  gap: 15px;
  padding: 15px 20px 20px;
}

.center {
  display: flex;
  flex-direction: column;
  gap: 15px;
  min-height: 0;
  overflow-y: auto;
  padding-right: 2px;
}

.outcome {
  display: flex;
  flex-direction: column;
  min-height: 0;
}

@media (max-width: 1280px) {
  .workspace {
    grid-template-columns: 280px minmax(0, 1fr);
  }

  .outcome {
    display: none;
  }
}

@media (max-width: 900px) {
  .workspace {
    grid-template-columns: minmax(0, 1fr);
  }

  .app-sub,
  .segmented {
    display: none;
  }
}
</style>
