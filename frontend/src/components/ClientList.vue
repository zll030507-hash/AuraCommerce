<script setup lang="ts">
import type { Client } from '../api/types'

defineProps<{
  clients: Client[]
  selectedId: string
  loading: boolean
}>()

const emit = defineEmits<{ (e: 'select', id: string): void }>()

const STAGE_META: Record<string, { label: string; pill: string; dot: string }> = {
  discovered: { label: '已发现', pill: 'pill--idle', dot: 'dot--idle' },
  analyzed: { label: '已分析', pill: 'pill--blue', dot: 'dot--cyan' },
  contacted: { label: '已触达', pill: 'pill--cyan', dot: 'dot--cyan' },
  proposed: { label: '已出方案', pill: 'pill--violet', dot: 'dot--violet' },
  delivered: { label: '已交付', pill: 'pill--warn', dot: 'dot--accent' },
  reviewed: { label: '已复盘', pill: 'pill--success', dot: 'dot--live' },
}

function metaOf(stage: string) {
  return STAGE_META[stage] ?? STAGE_META.discovered
}

function gradeOf(client: Client): string {
  return client.icp ? client.icp.grade.toLowerCase() : 'c'
}

function scoreOf(client: Client): number {
  return client.icp ? client.icp.score : 0
}
</script>

<template>
  <aside class="rail card">
    <header class="rail-head">
      <div>
        <span class="xlabel">Live Leads</span>
        <span class="xtitle">客户队列</span>
        <span class="rail-hint">按 ICP 分数降序</span>
      </div>
      <span class="pill pill--cyan">
        <span class="dot dot--live" />
        {{ clients.length }}
      </span>
    </header>

    <div v-if="loading" class="skeletons">
      <div v-for="n in 5" :key="n" class="skeleton" />
    </div>
    <div v-else-if="clients.length === 0" class="empty">
      还没有客户数据。<br />请确认后端已在 8000 端口启动。
    </div>

    <ul v-else class="list">
      <li v-for="(client, index) in clients" :key="client.id">
        <button
          class="item reveal"
          :class="[
            `item--${gradeOf(client)}`,
            {
              'item--active': client.id === selectedId,
              'card--live': client.id === selectedId,
            },
          ]"
          :style="{ animationDelay: `${index * 40}ms` }"
          @click="emit('select', client.id)"
        >
          <div class="row">
            <span class="hud-index">{{ String(index + 1).padStart(2, '0') }}</span>
            <span class="badge-grade" :class="`badge-grade--${gradeOf(client).toUpperCase()}`">
              {{ client.icp ? client.icp.grade : '—' }}
            </span>
            <span class="name">{{ client.company }}</span>
            <span class="score num" :class="`score--${gradeOf(client)}`">
              {{ client.icp ? client.icp.score : '—' }}
            </span>
          </div>

          <p class="meta">{{ client.industry }} · {{ client.hq }}</p>

          <div class="tags">
            <span
              v-if="index === 0 && client.icp"
              class="pill pill--accent priority"
            >
              优先跟进
            </span>
            <span class="pill" :class="metaOf(client.stage).pill">
              <span class="dot" :class="metaOf(client.stage).dot" />
              {{ metaOf(client.stage).label }}
            </span>
            <span class="pill pill--idle domain">{{ client.domain }}</span>
          </div>

          <span class="slider slider--thin">
            <span
              class="slider-fill"
              :class="`slider-fill--grade-${gradeOf(client)}`"
              :style="{ width: `${scoreOf(client)}%` }"
            />
          </span>
        </button>
      </li>
    </ul>

    <footer v-if="!loading && clients.length > 0" class="hint-keys">
      <kbd>↑</kbd>
      <kbd>↓</kbd>
      <span>切换客户</span>
      <span class="sep">·</span>
      <kbd>Enter</kbd>
      <span>执行下一步</span>
    </footer>
  </aside>
</template>

<style scoped>
.rail {
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

.rail-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 15px 18px;
  border-bottom: 1px solid var(--border);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.05), transparent);
}

.rail-hint {
  display: block;
  margin-top: 3px;
  font-size: 10px;
  color: var(--text-dim);
  opacity: 0.8;
}

.priority {
  font-weight: 600;
  box-shadow: 0 0 12px rgba(255, 122, 69, 0.28);
}

.list {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 10px;
}

.item {
  position: relative;
  display: block;
  width: 100%;
  padding: 12px 13px 14px 14px;
  border-radius: var(--radius-sm);
  text-align: left;
  border: 1px solid transparent;
  background-color: transparent;
  transition:
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease),
    transform var(--dur-fast) var(--ease),
    box-shadow var(--dur-fast) var(--ease);
}

/* 静息态就带一层等级色，整列不再单调 */
.item--a {
  background-image: linear-gradient(100deg, rgba(52, 211, 153, 0.09), transparent 64%);
}

.item--b {
  background-image: linear-gradient(100deg, rgba(255, 122, 69, 0.1), transparent 64%);
}

.item--c {
  background-image: linear-gradient(100deg, rgba(96, 165, 250, 0.09), transparent 64%);
}

.item + .item {
  margin-top: 6px;
}

.item:hover {
  background-color: var(--surface-2);
  transform: translateY(-1px);
}

.item--a:hover {
  border-color: rgba(52, 211, 153, 0.34);
}

.item--b:hover {
  border-color: rgba(255, 122, 69, 0.34);
}

.item--c:hover {
  border-color: rgba(96, 165, 250, 0.34);
}

.item--active {
  background-color: var(--surface-2);
  box-shadow: 0 10px 26px rgba(3, 7, 18, 0.34);
}

.item--active.item--a {
  border-color: rgba(52, 211, 153, 0.5);
}

.item--active.item--b {
  border-color: rgba(255, 122, 69, 0.52);
}

.item--active.item--c {
  border-color: rgba(96, 165, 250, 0.5);
}

.item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 12px;
  bottom: 12px;
  width: 2px;
  border-radius: 2px;
  opacity: 0.32;
  transition:
    opacity var(--dur) var(--ease),
    top var(--dur) var(--ease),
    bottom var(--dur) var(--ease);
}

.item--a::before {
  background: var(--success);
}

.item--b::before {
  background: var(--accent);
}

.item--c::before {
  background: var(--blue);
}

.item--active::before {
  opacity: 1;
  top: 9px;
  bottom: 9px;
}

.item--active.item--a::before {
  box-shadow: 0 0 12px rgba(52, 211, 153, 0.9);
}

.item--active.item--b::before {
  box-shadow: 0 0 12px rgba(255, 122, 69, 0.9);
}

.item--active.item--c::before {
  box-shadow: 0 0 12px rgba(96, 165, 250, 0.9);
}

.row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.name {
  flex: 1;
  min-width: 0;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.score {
  flex-shrink: 0;
  font-size: 22px;
  font-weight: 600;
  line-height: 1;
}

.score--a {
  background: linear-gradient(160deg, #6ee7b7, #22d3ee);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 0 10px rgba(52, 211, 153, 0.45));
}

.score--b {
  background: linear-gradient(160deg, #ffc48f, #ff7a45);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 0 10px rgba(255, 122, 69, 0.45));
}

.score--c {
  background: linear-gradient(160deg, #93c5fd, #a78bfa);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 0 10px rgba(96, 165, 250, 0.4));
}

.meta {
  margin-top: 6px;
  font-size: 11px;
  color: var(--text-dim);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.tags {
  display: flex;
  align-items: center;
  gap: 5px;
  margin: 8px 0 10px;
  overflow: hidden;
}

.domain {
  max-width: 130px;
  overflow: hidden;
  text-overflow: ellipsis;
  font-family: var(--font-mono);
  font-size: 10.5px;
}

.skeletons {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 10px;
}

.skeleton {
  height: 82px;
  border-radius: var(--radius-sm);
  background: linear-gradient(
    90deg,
    rgba(255, 255, 255, 0.035) 25%,
    rgba(255, 255, 255, 0.085) 37%,
    rgba(255, 255, 255, 0.035) 63%
  );
  background-size: 400% 100%;
  animation: shimmer 1.5s ease infinite;
}

@keyframes shimmer {
  from {
    background-position: 100% 50%;
  }
  to {
    background-position: 0 50%;
  }
}

.hint-keys {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 9px 14px;
  border-top: 1px solid var(--border);
  font-size: 10.5px;
  color: var(--text-dim);
}

.sep {
  opacity: 0.5;
}

.hint-keys kbd {
  display: inline-grid;
  place-items: center;
  min-width: 18px;
  height: 17px;
  padding: 0 4px;
  border-radius: 4px;
  background: rgba(255, 255, 255, 0.07);
  border: 1px solid var(--border-strong);
  font-family: var(--font-mono);
  font-size: 9.5px;
  color: var(--text-muted);
}
</style>
