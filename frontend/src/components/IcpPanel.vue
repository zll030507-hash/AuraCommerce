<script setup lang="ts">
import { computed } from 'vue'

import { DIMENSION_LABELS } from '../api/client'
import type { Icp, IcpDimensionKey } from '../api/types'
import { useCountUp } from '../composables/useCountUp'
import SignalCard from './SignalCard.vue'

const props = defineProps<{ icp: Icp | null }>()

const dimensions: IcpDimensionKey[] = [
  'overseas_maturity',
  'product_maturity',
  'marketing_gap',
  'buying_power',
]

const DIM_FILL: Record<IcpDimensionKey, string> = {
  overseas_maturity: 'slider-fill--cyan',
  product_maturity: 'slider-fill--violet',
  marketing_gap: '',
  buying_power: 'slider-fill--success',
}

const GRADE_TEXT: Record<string, string> = {
  A: '优先攻',
  B: '值得跟',
  C: '低优先',
}

function valueOf(key: IcpDimensionKey): number {
  return props.icp ? props.icp.breakdown[key] : 0
}

const animatedScore = useCountUp(computed(() => (props.icp ? props.icp.score : null)))
</script>

<template>
  <section class="panel card reveal" :class="{ 'card--live': !!icp }">
    <header class="card-head">
      <div>
        <span class="xlabel">ICP Score</span>
        <span class="xtitle">理想客户画像评分</span>
      </div>
      <span v-if="icp" class="badge-grade" :class="`badge-grade--${icp.grade}`">
        {{ icp.grade }}
      </span>
      <span v-else class="pill pill--idle">
        <span class="dot dot--idle" />
        未分析
      </span>
    </header>

    <div v-if="!icp" class="empty">
      该客户尚未评估。<br />
      执行「潜在客户分析」后，这里会显示四维评分与判断依据。
    </div>

    <template v-else>
      <div class="body">
        <div class="score-block">
          <div class="score num" :class="`score--${icp.grade}`">
            <span class="score-halo" :style="{ '--p': `${animatedScore * 3.6}deg` }" />
            <span class="score-text">{{ animatedScore }}</span>
          </div>
          <div class="score-sub">/ 100</div>
          <div class="score-grade">{{ GRADE_TEXT[icp.grade] ?? '—' }}</div>
        </div>

        <div class="dims">
          <div v-for="key in dimensions" :key="key" class="dim">
            <span class="dim-label">{{ DIMENSION_LABELS[key] }}</span>
            <span class="slider slider--thin">
              <span
                class="slider-fill"
                :class="DIM_FILL[key]"
                :style="{ width: `${valueOf(key)}%` }"
              />
            </span>
            <span class="dim-value num">{{ valueOf(key) }}</span>
          </div>
        </div>
      </div>

      <div class="verdict">
        <p class="verdict-text">{{ icp.verdict }}</p>

        <details class="reasons" open>
          <summary>
            <span class="xlabel">Signal Evidence</span>
            <span class="reasons-title">判断依据</span>
            <span class="pill pill--idle">{{ icp.signals.length }} 条信号</span>
            <span class="reasons-hint">点击任一信号查看详情</span>
          </summary>

          <div class="signals">
            <SignalCard
              v-for="signal in icp.signals"
              :key="signal.code"
              :signal="signal"
            />
          </div>
        </details>
      </div>
    </template>
  </section>
</template>

<style scoped>
.panel {
  display: flex;
  flex-direction: column;
}

.body {
  display: grid;
  grid-template-columns: 150px 1fr;
  gap: 24px;
  padding: 20px 22px 6px;
  align-items: center;
}

.score-block {
  padding-right: 22px;
  border-right: 1px solid var(--border);
  text-align: center;
}

.score {
  position: relative;
  display: inline-block;
  font-size: 64px;
  font-weight: 600;
  line-height: 0.98;
  letter-spacing: -0.04em;
}

.score-text {
  position: relative;
  z-index: 1;
}

.score-halo {
  position: absolute;
  inset: 6px -8px;
  border-radius: 50%;
  background: conic-gradient(from 210deg, var(--halo-color) var(--p), transparent 0);
  filter: blur(18px);
  opacity: 0.5;
  pointer-events: none;
}

.score--A {
  --halo-color: rgba(52, 211, 153, 0.85);
}

.score--A .score-text {
  background: linear-gradient(160deg, #d1fae5 4%, #34d399 42%, #22d3ee 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 0 24px rgba(52, 211, 153, 0.45));
}

.score--B {
  --halo-color: rgba(255, 122, 69, 0.85);
}

.score--B .score-text {
  background: linear-gradient(160deg, #ffe0c7 4%, #ff9a6b 40%, #f97316 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 0 24px rgba(255, 122, 69, 0.45));
}

.score--C {
  --halo-color: rgba(96, 165, 250, 0.7);
}

.score--C .score-text {
  background: linear-gradient(160deg, #dbeafe 4%, #93c5fd 44%, #a78bfa 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 0 20px rgba(96, 165, 250, 0.35));
}

.score-sub {
  margin-top: 4px;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-dim);
}

.score-grade {
  display: inline-block;
  margin-top: 9px;
  padding: 2px 9px;
  border-radius: 999px;
  font-size: 11px;
  color: var(--text-muted);
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid var(--border);
}

.dims {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.dim {
  display: grid;
  grid-template-columns: 92px 1fr 38px;
  align-items: center;
  gap: 12px;
}

.dim-label {
  font-size: 12px;
  color: var(--text-muted);
}

.dims .slider {
  height: 7px;
}

.dim-value {
  font-size: 15px;
  font-weight: 600;
  text-align: right;
  color: var(--text);
}

.verdict {
  margin-top: 16px;
  padding: 16px 22px 20px;
  border-top: 1px solid var(--border);
}

.verdict-text {
  font-size: 12.5px;
  line-height: 1.8;
  color: var(--text);
}

.reasons {
  margin-top: 14px;
}

.reasons summary {
  display: flex;
  align-items: center;
  gap: 9px;
  cursor: pointer;
  user-select: none;
  list-style: none;
}

.reasons summary::-webkit-details-marker {
  display: none;
}

.reasons-title {
  font-size: 11.5px;
  color: var(--text-muted);
}

.reasons-hint {
  flex: 1;
  text-align: right;
  font-size: 10.5px;
  color: var(--text-dim);
  opacity: 0.7;
}

.signals {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin-top: 10px;
}

@media (max-width: 720px) {
  .body {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .score-block {
    padding: 0 0 14px;
    border-right: none;
    border-bottom: 1px solid var(--border);
    text-align: left;
  }

  .reasons-hint {
    display: none;
  }
}
</style>
