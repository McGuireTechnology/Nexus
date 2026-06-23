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
  <div :class="cn('flex items-center px-6', $props.class)">
    <slot />
  </div>
</template>
