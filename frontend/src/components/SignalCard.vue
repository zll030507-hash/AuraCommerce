<script setup lang="ts">
import { ref } from 'vue'

import { DIMENSION_LABELS } from '../api/client'
import type { IcpSignal } from '../api/types'

const props = defineProps<{ signal: IcpSignal }>()

const open = ref(false)

const MODE_TEXT: Record<string, string> = {
  floor: '地板约束 —— 证据充分，该维度至少取到此分',
  cap: '天花板约束 —— 证据不足，该维度最高只能到此分',
}

function toggle(): void {
  open.value = !open.value
}
</script>

<template>
  <article
    class="signal"
    :class="[`signal--${signal.dimension}`, { 'signal--open': open }]"
    role="button"
    tabindex="0"
    :aria-expanded="open"
    @click="toggle"
    @keydown.enter.prevent="toggle"
    @keydown.space.prevent="toggle"
  >
    <div class="signal-top">
      <span class="signal-dot" />
      <span class="signal-dim">{{ DIMENSION_LABELS[signal.dimension] }}</span>
      <span class="signal-code num">{{ signal.code }}</span>
      <span class="signal-target num" :class="`signal-target--${signal.mode}`">
        {{ signal.mode === 'floor' ? '↑' : '↓' }}{{ signal.target }}
      </span>
      <span class="signal-chevron" :class="{ 'signal-chevron--up': open }">⌄</span>
    </div>

    <p class="signal-label">{{ signal.label }}</p>
    <p class="signal-evidence">{{ signal.evidence }}</p>

    <div class="signal-detail">
      <div class="signal-detail-inner">
        <dl>
          <div>
            <dt>Signal ID</dt>
            <dd class="num">{{ signal.code }}</dd>
          </div>
          <div>
            <dt>Dimension</dt>
            <dd>{{ DIMENSION_LABELS[signal.dimension] }}</dd>
          </div>
          <div>
            <dt>Constraint</dt>
            <dd>{{ MODE_TEXT[props.signal.mode] ?? props.signal.mode }}</dd>
          </div>
          <div>
            <dt>Target</dt>
            <dd class="num">{{ signal.target }} / 100</dd>
          </div>
          <div>
            <dt>Evidence</dt>
            <dd>{{ signal.evidence }}</dd>
          </div>
        </dl>
      </div>
    </div>
  </article>
</template>

<style scoped>
.signal {
  position: relative;
  display: grid;
  grid-template-columns: 1fr auto auto;
  gap: 8px;
  padding: 11px 13px;
  border-radius: var(--radius-sm);
  background: rgba(255, 255, 255, 0.025);
  border: 1px solid var(--border);
  cursor: pointer;
  transition:
    background-color var(--dur) var(--ease),
    border-color var(--dur) var(--ease),
    box-shadow var(--dur) var(--ease);
}

.signal::before {
  content: '';
  position: absolute;
  inset: 10px 0 10px auto;
  width: 2px;
  border-radius: 2px;
  box-shadow: 0 0 10px var(--sig);
  pointer-events: none;
}

.signal:hover {
  background-color: rgba(255, 255, 255, 0.055);
  border-color: var(--sig-line);
}

.signal:focus-visible {
  outline: none;
  border-color: var(--sig-line);
  box-shadow: 0 0 0 2px var(--sig-soft);
}

.signal--open {
  background-color: rgba(255, 255, 255, 0.06);
  border-color: var(--sig-line);
}

.signal--overseas_maturity {
  --sig: var(--cyan);
  --sig-line: var(--cyan-line);
  --sig-soft: var(--cyan-soft);
}

.signal--product_maturity {
  --sig: var(--violet);
  --sig-line: var(--violet-line);
  --sig-soft: var(--violet-soft);
}

.signal--marketing_gap {
  --sig: var(--accent);
  --sig-line: var(--accent-line);
  --sig-soft: var(--accent-soft);
}

.signal--buying_power {
  --sig: var(--success);
  --sig-line: var(--success-line);
  --sig-soft: var(--success-soft);
}

.signal-top {
  grid-column: 1 / -1;
  display: flex;
  align-items: center;
  gap: 9px;
}

.signal-dot {
  flex-shrink: 0;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--sig);
  box-shadow: 0 0 12px var(--sig);
}

.signal-dim {
  flex: 1;
  min-width: 0;
  font-size: 11px;
  font-weight: 500;
  color: var(--text-dim);
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

.signal-code {
  flex-shrink: 0;
  padding: 1px 7px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
}

.signal-target {
  flex-shrink: 0;
  font-size: 15px;
  font-weight: 600;
  color: var(--sig);
}

.signal-target--cap {
  color: var(--warn);
}

.signal-chevron {
  flex-shrink: 0;
  font-size: 12px;
  line-height: 1;
  color: var(--text-dim);
  transition: transform var(--dur) var(--ease);
}

.signal-chevron--up {
  transform: rotate(180deg);
}

.signal-label {
  grid-column: 1 / -1;
  margin-top: 6px;
  font-size: 12.5px;
  color: var(--text);
  line-height: 1.65;
}

.signal-evidence {
  grid-column: 1 / -1;
  margin-top: 4px;
  padding-left: 10px;
  border-left: 1px solid var(--border-strong);
  font-size: 11.5px;
  line-height: 1.75;
  color: var(--text-dim);
  opacity: 0.88;
}

/* 展开：用 grid-template-rows 0fr → 1fr，过渡顺滑且不需要写死高度 */
.signal-detail {
  grid-column: 1 / -1;
  display: grid;
  grid-template-rows: 0fr;
  transition: grid-template-rows var(--dur) var(--ease);
}

.signal--open .signal-detail {
  grid-template-rows: 1fr;
}

.signal-detail-inner {
  overflow: hidden;
}

.signal-detail dl {
  display: grid;
  gap: 7px;
  margin-top: 11px;
  padding-top: 11px;
  border-top: 1px dashed var(--border-strong);
}

.signal-detail dl > div {
  display: grid;
  grid-template-columns: 82px 1fr;
  gap: 10px;
  align-items: baseline;
}

.signal-detail dt {
  font-family: var(--font-mono);
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--text-dim);
}

.signal-detail dd {
  font-size: 11.5px;
  line-height: 1.7;
  color: var(--text-muted);
}

@media (max-width: 720px) {
  .signal-top {
    flex-wrap: wrap;
  }

  .signal-detail dl > div {
    grid-template-columns: 1fr;
    gap: 2px;
  }
}
</style>
