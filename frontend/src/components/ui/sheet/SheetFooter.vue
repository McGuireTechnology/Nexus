<script setup>
import { cn } from "@/lib/utils"

defineProps({
  class: {
    type: null,
    default: undefined,
  },
})
</script>

<template>
  <div :class="cn('mt-auto flex flex-col-reverse gap-2 sm:flex-row sm:justify-end', $props.class)">
    <slot />
  </div>
</template>
