import { onUnmounted, ref, watch, type Ref } from 'vue'

/**
 * 让关键数字从旧值滚动到新值。
 * 只用于「看一眼就知道」的分数类数字，不要滥用 —— 价格、金额必须直接显示。
 */
export function useCountUp(source: Ref<number | null>, duration = 900) {
  const display = ref(0)
  let frame = 0

  function animateTo(target: number) {
    cancelAnimationFrame(frame)
    const from = display.value
    const startedAt = performance.now()

    const step = (now: number) => {
      const t = Math.min((now - startedAt) / duration, 1)
      const eased = 1 - Math.pow(1 - t, 3)
      display.value = Math.round(from + (target - from) * eased)
      if (t < 1) frame = requestAnimationFrame(step)
    }

    frame = requestAnimationFrame(step)
  }

  watch(
    source,
    (value) => {
      if (value === null) {
        cancelAnimationFrame(frame)
        display.value = 0
        return
      }
      animateTo(value)
    },
    { immediate: true },
  )

  onUnmounted(() => cancelAnimationFrame(frame))

  return display
}
