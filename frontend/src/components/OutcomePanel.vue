<script setup lang="ts">
import { computed, ref } from 'vue'

import Icon from './Icon.vue'
import type { Client } from '../api/types'

const props = defineProps<{ client: Client }>()

const blocks = [
  {
    key: 'outreach',
    icon: 'mail',
    label: '客户联系话术',
    hint: '执行「潜在客户联系」后，这里会给出邮件主题与正文',
  },
  {
    key: 'proposal',
    icon: 'file',
    label: '服务方案与报价',
    hint: '执行「方案撰写」后，这里会给出模块清单与报价总额',
  },
  {
    key: 'delivery',
    icon: 'gear',
    label: '交付任务与样例',
    hint: '执行「执行交付」后，这里会给出任务分工与交付样例',
  },
  {
    key: 'review',
    icon: 'chart',
    label: '复盘指标与建议',
    hint: '执行「数据复盘」后，这里会给出 CPL、ROAS 与下一步建议',
  },
] as const

type BlockKey = (typeof blocks)[number]['key']

const openKey = ref<BlockKey | null>(null)

function has(key: BlockKey): boolean {
  return Boolean(props.client[key])
}

function toggle(key: BlockKey): void {
  openKey.value = openKey.value === key ? null : key
}

const readyCount = computed(() => blocks.filter((block) => has(block.key)).length)

/** 第一个还没生成的环节就是「下一步该做的事」，只让它亮，其余保持安静。 */
const focusKey = computed<BlockKey | null>(
  () => blocks.find((block) => !has(block.key))?.key ?? null,
)

const reviewCells = computed(() => {
  const review = props.client.review
  if (!review) return []
  const m = review.metrics
  return [
    { label: '曝光', value: m.impressions.toLocaleString() },
    { label: '点击', value: m.clicks.toLocaleString() },
    { label: 'CTR', value: `${(m.ctr * 100).toFixed(2)}%` },
    { label: '留资', value: String(m.leads) },
    { label: '留资率', value: `${(m.lead_rate * 100).toFixed(2)}%` },
    { label: 'CPL', value: `$${m.cpl.toFixed(2)}` },
    { label: 'CAC', value: `$${m.cac.toFixed(2)}` },
    { label: 'ROAS', value: m.roas.toFixed(2) },
  ]
})
</script>

<template>
  <aside class="outcome card">
    <header class="card-head">
      <div>
        <span class="xlabel">Outcomes</span>
        <span class="xtitle">环节产出</span>
      </div>
      <span class="pill" :class="readyCount > 0 ? 'pill--cyan' : 'pill--idle'">
        <span class="dot" :class="readyCount > 0 ? 'dot--cyan' : 'dot--idle'" />
        {{ readyCount }} / 4
      </span>
    </header>

    <div class="card-body">
      <div class="blocks">
        <article
          v-for="block in blocks"
          :key="block.key"
          class="block"
          :class="{ 'block--open': openKey === block.key }"
        >
          <header
            class="block-head"
            :class="{ 'block-head--clickable': has(block.key) }"
            @click="has(block.key) ? toggle(block.key) : undefined"
          >
            <span class="block-icon" :class="{ 'block-icon--on': has(block.key) }">
              <Icon :name="block.icon" :size="14" />
            </span>
            <span class="block-title">{{ block.label }}</span>
            <span class="pill" :class="has(block.key) ? 'pill--success' : 'pill--idle'">
              <span class="dot" :class="has(block.key) ? 'dot--live' : 'dot--idle'" />
              {{ has(block.key) ? '已生成' : '待生成' }}
            </span>
            <span
              v-if="has(block.key)"
              class="chevron"
              :class="{ 'chevron--up': openKey === block.key }"
            >
              ⌄
            </span>
          </header>

          <!-- 未生成：视觉锚点 -->
          <div
            v-if="!has(block.key)"
            class="anchor pending"
            :class="{ 'anchor--focus': block.key === focusKey }"
          >
            <span class="pending-text">{{ block.hint }}</span>
          </div>

          <!-- 已生成：摘要 -->
          <div v-else class="summary">
            <template v-if="block.key === 'outreach' && client.outreach">
              <p class="subject">{{ client.outreach.primary.subject || '（无主题）' }}</p>
              <p class="body-text">{{ client.outreach.primary.body }}</p>
            </template>

            <template v-else-if="block.key === 'proposal' && client.proposal">
              <div class="metric">
                <span class="metric-value num">
                  {{ client.proposal.pricing.currency }}
                  {{ client.proposal.pricing.total.toLocaleString() }}
                </span>
                <span class="metric-label">
                  {{ client.proposal.modules.length }} 个模块 ·
                  {{ client.proposal.timeline_weeks }} 周
                </span>
              </div>
            </template>

            <template v-else-if="block.key === 'delivery' && client.delivery">
              <div class="metric">
                <span class="metric-value num">{{ client.delivery.tasks.length }}</span>
                <span class="metric-label">
                  个交付任务 · {{ client.delivery.samples.length }} 份样例
                </span>
              </div>
            </template>

            <template v-else-if="block.key === 'review' && client.review">
              <div class="metric-row">
                <div class="metric">
                  <span class="metric-value num">
                    ${{ client.review.metrics.cpl.toFixed(2) }}
                  </span>
                  <span class="metric-label">CPL</span>
                </div>
                <div class="metric">
                  <span class="metric-value num">
                    {{ client.review.metrics.roas.toFixed(2) }}
                  </span>
                  <span class="metric-label">ROAS</span>
                </div>
              </div>
            </template>
          </div>

          <!-- 已生成：详情（点击展开） -->
          <div v-if="has(block.key)" class="detail">
            <div class="detail-inner">
              <!-- 联系话术 -->
              <template v-if="block.key === 'outreach' && client.outreach">
                <section class="sect">
                  <span class="xlabel">Email</span>
                  <p class="mail-subject">{{ client.outreach.primary.subject }}</p>
                  <p class="mail-body">{{ client.outreach.primary.body }}</p>
                  <p v-if="client.outreach.primary.hook" class="hook">
                    切入点：{{ client.outreach.primary.hook }}
                  </p>
                </section>

                <section class="sect">
                  <span class="xlabel">LinkedIn</span>
                  <p class="mail-body">{{ client.outreach.short.body }}</p>
                </section>

                <section class="sect">
                  <span class="xlabel">Follow up</span>
                  <ol class="followups">
                    <li v-for="step in client.outreach.followups" :key="step.day">
                      <span class="fu-day num">D{{ step.day }}</span>
                      <span class="fu-body">
                        <span class="fu-goal">{{ step.goal }}</span>
                        <span class="fu-text">{{ step.body }}</span>
                      </span>
                    </li>
                  </ol>
                </section>

                <p class="basis">依据：{{ client.outreach.basis_note }}</p>
              </template>

              <!-- 方案与报价 -->
              <template v-else-if="block.key === 'proposal' && client.proposal">
                <section class="sect">
                  <span class="xlabel">Summary</span>
                  <p class="prop-summary">{{ client.proposal.summary }}</p>
                </section>

                <section class="sect">
                  <span class="xlabel">Modules</span>
                  <div class="modules">
                    <div
                      v-for="mod in client.proposal.modules"
                      :key="mod.name"
                      class="module"
                    >
                      <div class="module-head">
                        <span class="module-name">{{ mod.name }}</span>
                        <span class="pill pill--violet">{{ mod.duration_weeks }} 周</span>
                      </div>
                      <p class="module-pain">痛点：{{ mod.pain }}</p>
                      <p class="module-scope">范围：{{ mod.scope }}</p>
                    </div>
                  </div>
                </section>

                <section class="sect">
                  <span class="xlabel">Pricing</span>
                  <div class="quote">
                    <div
                      v-for="line in client.proposal.pricing.lines"
                      :key="line.label"
                      class="quote-line"
                    >
                      <span class="quote-label">{{ line.label }}</span>
                      <span class="quote-calc num">
                        {{ line.qty }} × {{ line.unit_price.toLocaleString() }}
                      </span>
                      <span class="quote-amount num">{{ line.amount.toLocaleString() }}</span>
                    </div>
                    <div class="quote-total">
                      <span>合计</span>
                      <span class="num">
                        {{ client.proposal.pricing.currency }}
                        {{ client.proposal.pricing.total.toLocaleString() }}
                      </span>
                    </div>
                  </div>
                </section>
              </template>

              <!-- 交付任务与样例 -->
              <template v-else-if="block.key === 'delivery' && client.delivery">
                <section class="sect">
                  <span class="xlabel">Tasks</span>
                  <div class="tasks">
                    <div v-for="task in client.delivery.tasks" :key="task.id" class="task">
                      <span class="task-id num">{{ task.id }}</span>
                      <span class="task-body">
                        <span class="task-title">{{ task.title }}</span>
                        <span class="task-meta">
                          {{ task.phase }} · {{ task.owner }} · D{{ task.due_day }}
                        </span>
                        <span class="task-accept">验收：{{ task.acceptance }}</span>
                      </span>
                    </div>
                  </div>
                </section>

                <section class="sect">
                  <span class="xlabel">Samples</span>
                  <details
                    v-for="sample in client.delivery.samples"
                    :key="sample.title"
                    class="sample"
                  >
                    <summary>
                      <span class="sample-title">{{ sample.title }}</span>
                      <span class="pill pill--idle">{{ sample.kind }}</span>
                    </summary>
                    <pre class="sample-body">{{ sample.content }}</pre>
                  </details>
                </section>
              </template>

              <!-- 复盘 -->
              <template v-else-if="block.key === 'review' && client.review">
                <section class="sect">
                  <span class="xlabel">Metrics</span>
                  <div class="cells">
                    <div v-for="cell in reviewCells" :key="cell.label" class="cell">
                      <span class="cell-value num">{{ cell.value }}</span>
                      <span class="cell-label">{{ cell.label }}</span>
                    </div>
                  </div>
                </section>

                <section class="sect">
                  <span class="xlabel">Findings</span>
                  <ul class="list">
                    <li v-for="(item, i) in client.review.findings" :key="i">{{ item }}</li>
                  </ul>
                </section>

                <section class="sect">
                  <span class="xlabel">Next Round</span>
                  <ul class="list list--accent">
                    <li v-for="(item, i) in client.review.next_actions" :key="i">{{ item }}</li>
                  </ul>
                </section>
              </template>
            </div>
          </div>
        </article>
      </div>
    </div>
  </aside>
</template>

<style scoped>
.outcome {
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow-y: auto;
}

.blocks {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.block {
  padding-bottom: 15px;
  border-bottom: 1px solid var(--border);
}

.block:last-child {
  padding-bottom: 0;
  border-bottom: none;
}

.block-head {
  display: flex;
  align-items: center;
  gap: 9px;
}

.block-head--clickable {
  cursor: pointer;
}

.block-head--clickable:hover .block-title {
  color: var(--accent-bright);
}

.block-icon {
  display: grid;
  place-items: center;
  width: 25px;
  height: 25px;
  border-radius: 6px;
  color: var(--text-dim);
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--border);
  transition:
    color var(--dur) var(--ease),
    background var(--dur) var(--ease),
    border-color var(--dur) var(--ease);
}

.block-icon--on {
  color: var(--accent-bright);
  background: var(--accent-soft);
  border-color: var(--accent-line);
  box-shadow: 0 0 14px rgba(255, 122, 69, 0.22);
}

.block-title {
  flex: 1;
  min-width: 0;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--text);
  transition: color var(--dur-fast) var(--ease);
}

.chevron {
  flex-shrink: 0;
  font-size: 12px;
  line-height: 1;
  color: var(--text-dim);
  transition: transform var(--dur) var(--ease);
}

.chevron--up {
  transform: rotate(180deg);
}

.pending {
  margin-top: 11px;
  padding: 12px 13px;
}

.anchor--focus {
  border-style: solid;
  border-color: rgba(255, 122, 69, 0.55);
  background: linear-gradient(135deg, rgba(255, 122, 69, 0.2), rgba(255, 122, 69, 0.05));
  animation: breathe 3.4s ease-in-out infinite;
}

.anchor--focus .pending-text {
  color: var(--accent-bright);
  opacity: 1;
  font-weight: 500;
}

.pending-text {
  font-size: 11.5px;
  line-height: 1.65;
  color: var(--accent-bright);
  opacity: 0.82;
}

.summary {
  margin-top: 11px;
}

.subject {
  font-size: 12px;
  font-weight: 500;
  color: var(--text);
}

.body-text {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-top: 6px;
  font-size: 11.5px;
  line-height: 1.75;
  color: var(--text-muted);
}

.block--open .body-text {
  -webkit-line-clamp: unset;
  display: none;
}

.metric {
  display: flex;
  align-items: baseline;
  gap: 9px;
}

.metric-row {
  display: flex;
  gap: 26px;
}

.metric-value {
  font-size: 26px;
  font-weight: 600;
  line-height: 1.1;
  color: var(--text);
}

.metric-label {
  font-size: 11px;
  color: var(--text-dim);
}

/* 详情展开 */
.detail {
  display: grid;
  grid-template-rows: 0fr;
  transition: grid-template-rows var(--dur) var(--ease);
}

.block--open .detail {
  grid-template-rows: 1fr;
}

.detail-inner {
  overflow: hidden;
}

.sect {
  margin-top: 12px;
}

.sect + .sect {
  padding-top: 12px;
  border-top: 1px dashed var(--border);
}

.mail-subject {
  margin-top: 5px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text);
}

.mail-body {
  margin-top: 6px;
  font-size: 11.5px;
  line-height: 1.8;
  color: var(--text-muted);
  white-space: pre-line;
}

.hook {
  margin-top: 6px;
  font-size: 11px;
  color: var(--accent-bright);
  opacity: 0.9;
}

.followups {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 6px;
}

.followups li {
  display: flex;
  gap: 9px;
}

.fu-day {
  flex-shrink: 0;
  font-size: 10.5px;
  color: var(--cyan);
  padding-top: 1px;
}

.fu-body {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.fu-goal {
  font-size: 11.5px;
  color: var(--text);
}

.fu-text {
  font-size: 11px;
  line-height: 1.7;
  color: var(--text-dim);
}

.basis {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px dashed var(--border);
  font-size: 11px;
  line-height: 1.7;
  color: var(--text-dim);
}

.prop-summary {
  margin-top: 5px;
  font-size: 11.5px;
  line-height: 1.8;
  color: var(--text-muted);
}

.modules {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 6px;
}

.module {
  padding: 9px 10px;
  border-radius: var(--radius-sm);
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--border);
}

.module-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.module-name {
  font-size: 12px;
  font-weight: 600;
  color: var(--text);
}

.module-pain,
.module-scope {
  margin-top: 4px;
  font-size: 10.5px;
  line-height: 1.65;
  color: var(--text-dim);
}

.quote {
  margin-top: 6px;
}

.quote-line {
  display: grid;
  grid-template-columns: 1fr auto auto;
  gap: 10px;
  align-items: baseline;
  padding: 5px 0;
  font-size: 11px;
  color: var(--text-muted);
}

.quote-line + .quote-line {
  border-top: 1px solid var(--border);
}

.quote-label {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
}

.quote-calc {
  font-size: 10.5px;
  color: var(--text-dim);
}

.quote-amount {
  font-size: 11.5px;
  color: var(--text);
}

.quote-total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-top: 7px;
  padding-top: 8px;
  border-top: 1px solid var(--border-strong);
  font-size: 12px;
  color: var(--text);
}

.quote-total .num {
  font-size: 16px;
  font-weight: 600;
  color: var(--accent-bright);
}

.tasks {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin-top: 6px;
}

.task {
  display: flex;
  gap: 9px;
}

.task-id {
  flex-shrink: 0;
  padding-top: 1px;
  font-size: 10px;
  color: var(--cyan);
}

.task-body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.task-title {
  font-size: 11.5px;
  font-weight: 500;
  color: var(--text);
  line-height: 1.55;
}

.task-meta {
  font-size: 10px;
  color: var(--text-dim);
}

.task-accept {
  font-size: 10px;
  color: var(--text-dim);
  opacity: 0.85;
}

.sample {
  margin-top: 6px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: rgba(255, 255, 255, 0.025);
}

.sample summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  cursor: pointer;
  list-style: none;
}

.sample summary::-webkit-details-marker {
  display: none;
}

.sample-title {
  font-size: 11.5px;
  color: var(--text);
}

.sample-body {
  max-height: 260px;
  overflow: auto;
  margin: 0 10px 10px;
  padding: 9px 10px;
  border-radius: 5px;
  background: rgba(0, 0, 0, 0.28);
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 10.5px;
  line-height: 1.7;
  color: var(--text-muted);
  white-space: pre-wrap;
  word-break: break-word;
}

.cells {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 7px;
  margin-top: 6px;
}

.cell {
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--border);
}

.cell-value {
  display: block;
  font-size: 16px;
  font-weight: 600;
  color: var(--text);
  line-height: 1.2;
}

.cell-label {
  display: block;
  margin-top: 2px;
  font-size: 10px;
  color: var(--text-dim);
}

.list {
  display: flex;
  flex-direction: column;
  gap: 5px;
  margin-top: 6px;
  padding-left: 11px;
  border-left: 1px solid var(--border-strong);
}

.list--accent {
  border-left-color: var(--accent-line);
}

.list li {
  font-size: 11px;
  line-height: 1.75;
  color: var(--text-muted);
}

.list--accent li {
  color: var(--accent-bright);
  opacity: 0.92;
}
</style>
