<script setup lang="ts">
import { useToast } from '../composables/useToast'

const { items, dismiss } = useToast()

const DOT_CLASS: Record<string, string> = {
  success: 'dot--live',
  error: 'dot--accent',
  info: 'dot--cyan',
}
</script>

<template>
  <div class="toasts" aria-live="polite">
    <TransitionGroup name="toast">
      <button
        v-for="item in items"
        :key="item.id"
        class="toast"
        :class="`toast--${item.tone}`"
        @click="dismiss(item.id)"
      >
        <span class="dot" :class="DOT_CLASS[item.tone]" />
        <span class="toast-text">
          <span class="toast-title">{{ item.title }}</span>
          <span v-if="item.detail" class="toast-detail">{{ item.detail }}</span>
        </span>
      </button>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toasts {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 50;
  display: flex;
  flex-direction: column;
  gap: 8px;
  pointer-events: none;
}

.toast {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  max-width: 340px;
  padding: 11px 14px;
  border-radius: var(--radius);
  text-align: left;
  background: rgba(30, 41, 66, 0.9);
  border: 1px solid var(--border-strong);
  box-shadow: var(--shadow-pop);
  backdrop-filter: blur(16px) saturate(1.2);
  pointer-events: auto;
  transition: transform var(--dur-fast) var(--ease);
}

.toast:hover {
  transform: translateY(-1px);
}

.toast--success {
  border-color: var(--success-line);
}

.toast--error {
  border-color: rgba(248, 113, 113, 0.5);
}

.toast--info {
  border-color: var(--cyan-line);
}

.dot {
  margin-top: 5px;
}

.toast-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.toast-title {
  font-size: 12.5px;
  font-weight: 500;
  color: var(--text);
  line-height: 1.5;
}

.toast-detail {
  font-size: 11.5px;
  color: var(--text-muted);
  line-height: 1.6;
  word-break: break-word;
}

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity var(--dur) var(--ease),
    transform var(--dur) var(--ease);
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateX(18px);
}

.toast-move {
  transition: transform var(--dur) var(--ease);
}
</style>
