<script setup lang="ts">
import { STAGE_ORDER, stageIndex } from '../api/client'
import type { Client } from '../api/types'

const props = defineProps<{ client: Client }>()

const STAGE_TONE: Record<string, { pill: string; dot: string }> = {
  discovered: { pill: 'pill--idle', dot: 'dot--idle' },
  analyzed: { pill: 'pill--info', dot: 'dot--cyan' },
  contacted: { pill: 'pill--cyan', dot: 'dot--cyan' },
  proposed: { pill: 'pill--violet', dot: 'dot--violet' },
  delivered: { pill: 'pill--warn', dot: 'dot--accent' },
  reviewed: { pill: 'pill--success', dot: 'dot--live' },
}

function tone() {
  return STAGE_TONE[props.client.stage] ?? STAGE_TONE.discovered
}

function stageLabel(): string {
  return STAGE_ORDER[stageIndex(props.client.stage)]?.label ?? props.client.stage
}
</script>

<template>
  <section class="profile card reveal">
    <div class="glow" />

    <div class="top">
      <div class="identity">
        <span class="xlabel">Client Profile</span>
        <h1 class="name">{{ client.company }}</h1>
        <p class="one-liner">{{ client.one_liner }}</p>
      </div>

      <div class="side">
        <span class="pill" :class="tone().pill">
          <span class="dot" :class="tone().dot" />
          {{ stageLabel() }}
        </span>
        <a
          class="domain"
          :href="`https://${client.domain}`"
          target="_blank"
          rel="noreferrer"
        >
          {{ client.domain }}
          <span class="arrow">↗</span>
        </a>
      </div>
    </div>

    <dl class="facts">
      <div class="fact">
        <dt class="xlabel">Industry</dt>
        <dd>{{ client.industry }}</dd>
      </div>
      <div class="fact">
        <dt class="xlabel">Headquarter</dt>
        <dd>{{ client.hq }}</dd>
      </div>
      <div class="fact">
        <dt class="xlabel">Client ID</dt>
        <dd class="num">{{ client.id }}</dd>
      </div>
    </dl>
  </section>
</template>

<style scoped>
.profile {
  position: relative;
  padding: 22px 24px;
  overflow: hidden;
}

.glow {
  position: absolute;
  top: -70px;
  right: -40px;
  width: 220px;
  height: 180px;
  background: radial-gradient(circle, rgba(255, 122, 69, 0.16), transparent 66%);
  pointer-events: none;
}

.top {
  position: relative;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 22px;
}

.identity {
  min-width: 0;
}

.name {
  margin-top: 5px;
  font-size: 28px;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.22;
}

.one-liner {
  margin-top: 8px;
  max-width: 62ch;
  font-size: 12.5px;
  color: var(--text-muted);
  line-height: 1.75;
}

.side {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 9px;
  flex-shrink: 0;
}

.domain {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-family: var(--font-mono);
  font-size: 11.5px;
  color: var(--text-dim);
  text-decoration: none;
  transition: color var(--dur-fast) var(--ease);
}

.domain:hover {
  color: var(--accent-bright);
}

.arrow {
  font-size: 10px;
}

.facts {
  position: relative;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.fact dd {
  margin-top: 4px;
  font-size: 13px;
  color: var(--text);
}

@media (max-width: 860px) {
  .facts {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .top {
    flex-direction: column;
  }

  .side {
    align-items: flex-start;
  }
}
</style>
