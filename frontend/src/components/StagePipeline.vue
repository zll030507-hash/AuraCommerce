<script setup lang="ts">
import { STAGE_ORDER, nextStageKey, stageIndex } from '../api/client'

const props = defineProps<{
  stage: string
  busy: boolean
  error: string | null
}>()

const emit = defineEmits<{ (e: 'run'): void }>()

const steps = STAGE_ORDER.slice(1)

function stateOf(index: number): 'done' | 'current' | 'todo' {
  const current = stageIndex(props.stage)
  if (current >= index + 1) return 'done'
  if (current === index) return 'current'
  return 'todo'
}

function labelOfNext(): string {
  const next = nextStageKey(props.stage)
  if (!next) return '全部环节已完成'
  return STAGE_ORDER.find((item) => item.key === next)?.label ?? next
}

const progress = () => (stageIndex(props.stage) / (STAGE_ORDER.length - 1)) * 100
</script>

<template>
  <section class="pipeline card reveal" :class="{ 'card--live': !!nextStageKey(stage) }">
    <header class="card-head">
      <div>
        <span class="xlabel">Pipeline</span>
        <span class="xtitle">五环节流水线</span>
      </div>
      <span class="progress-text num">{{ Math.round(progress()) }}<small>%</small></span>
    </header>

    <div class="track">
      <div class="track-rail" />
      <div class="track-fill" :style="{ width: `${progress()}%` }" />
      <ol class="steps">
        <li
          v-for="(step, index) in steps"
          :key="step.key"
          class="step"
          :class="`step--${stateOf(index)}`"
        >
          <span class="node">
            <span v-if="stateOf(index) === 'done'" class="tick">✓</span>
            <span v-else class="num">{{ index + 1 }}</span>
          </span>
          <span class="step-label">{{ step.short }}</span>
        </li>
      </ol>
    </div>

    <div class="action">
      <div class="hint">
        <span class="xlabel">Next Action</span>
        <span class="hint-text">
          {{ nextStageKey(stage) ? `待执行：${labelOfNext()}` : '已完成全部五个环节' }}
        </span>
      </div>
      <button class="btn btn--accent" :disabled="busy || !nextStageKey(stage)" @click="emit('run')">
        {{ busy ? '执行中…' : nextStageKey(stage) ? `执行「${labelOfNext()}」` : '已完成' }}
      </button>
    </div>

    <p v-if="error" class="error">{{ error }}</p>
  </section>
</template>

<style scoped>
.pipeline {
  display: flex;
  flex-direction: column;
}

.progress-text {
  font-size: 20px;
  font-weight: 600;
  color: var(--accent-bright);
  text-shadow: 0 0 18px rgba(255, 122, 69, 0.5);
}

.progress-text small {
  font-size: 11px;
  opacity: 0.7;
  margin-left: 1px;
}

.track {
  position: relative;
  margin: 26px 22px 8px;
}

.track-rail {
  position: absolute;
  top: 13px;
  left: 0;
  right: 0;
  height: 3px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
}

.track-fill {
  position: absolute;
  top: 13px;
  left: 0;
  height: 3px;
  border-radius: 999px;
  background: linear-gradient(90deg, rgba(255, 122, 69, 0.95), rgba(255, 122, 69, 0.35));
  box-shadow: 0 0 14px rgba(255, 122, 69, 0.5);
  transition: width var(--dur) var(--ease);
  z-index: 1;
}

.steps {
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: repeat(5, 1fr);
}

.step {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 9px;
}

.node {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  font-family: var(--font-mono);
  font-size: 11px;
  background: var(--surface-2);
  border: 1px solid var(--border-strong);
  color: var(--text-dim);
  transition:
    background var(--dur) var(--ease),
    border-color var(--dur) var(--ease),
    color var(--dur) var(--ease),
    box-shadow var(--dur) var(--ease);
}

.step--done .node {
  background: var(--success-soft);
  border-color: var(--success-line);
  color: var(--success);
  box-shadow: 0 0 14px rgba(52, 211, 153, 0.3);
}

.step--current .node {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent-bright);
  box-shadow:
    0 0 0 4px rgba(255, 122, 69, 0.12),
    0 0 18px rgba(255, 122, 69, 0.45);
}

.step-label {
  font-size: 11.5px;
  color: var(--text-dim);
}

.step--done .step-label {
  color: var(--text-muted);
}

.step--current .step-label {
  color: var(--text);
  font-weight: 600;
}

.action {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-top: 18px;
  padding: 16px 22px 20px;
  border-top: 1px solid var(--border);
}

.hint-text {
  display: block;
  margin-top: 3px;
  font-size: 12px;
  color: var(--text-muted);
}

.error {
  margin: 0 22px 18px;
  padding: 9px 12px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  color: var(--danger);
  background: var(--danger-soft);
  border: 1px solid rgba(248, 113, 113, 0.3);
}

@media (max-width: 720px) {
  .action {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
