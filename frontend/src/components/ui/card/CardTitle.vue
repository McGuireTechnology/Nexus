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
  <div :class="cn('font-semibold leading-none', $props.class)">
    <slot />
  </div>
</template>
