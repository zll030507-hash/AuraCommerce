import { ref } from 'vue'

export type ToastTone = 'success' | 'error' | 'info'

export interface ToastItem {
  id: number
  tone: ToastTone
  title: string
  detail?: string
}

const items = ref<ToastItem[]>([])
let seq = 0

function dismiss(id: number): void {
  items.value = items.value.filter((item) => item.id !== id)
}

function push(tone: ToastTone, title: string, detail?: string): number {
  const id = ++seq
  items.value = [...items.value, { id, tone, title, detail }]
  window.setTimeout(() => dismiss(id), 3800)
  return id
}

export function useToast() {
  return { items, push, dismiss }
}
