<script setup lang="ts">
withDefaults(defineProps<{ name: 'mail' | 'file' | 'gear' | 'chart' | 'spark'; size?: number }>(), {
  size: 14,
})
</script>

<template>
  <svg
    class="icon"
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.7"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <template v-if="name === 'mail'">
      <rect x="2.5" y="5" width="19" height="14" rx="2.5" />
      <path d="m3.5 7.5 8.5 5.5 8.5-5.5" />
    </template>
    <template v-else-if="name === 'file'">
      <path d="M6 2.5h7.5L19 8v13.5H6z" />
      <path d="M13.5 2.5V8H19" />
      <path d="M9 12.5h6M9 16h4" />
    </template>
    <template v-else-if="name === 'gear'">
      <circle cx="12" cy="12" r="3.2" />
      <path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.2 5.2l2.1 2.1M16.7 16.7l2.1 2.1M18.8 5.2l-2.1 2.1M7.3 16.7l-2.1 2.1" />
    </template>
    <template v-else-if="name === 'chart'">
      <path d="M4 20V10M9.5 20V4.5M15 20v-7M20.5 20V7.5" />
      <path d="M2.5 20h19" />
    </template>
    <template v-else>
      <path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18" />
    </template>
  </svg>
</template>

<style scoped>
.icon {
  flex-shrink: 0;
  display: block;
}
</style>
