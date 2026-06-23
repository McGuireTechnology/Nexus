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
  <div :class="cn('grid auto-rows-min grid-rows-[auto_auto] items-start gap-1.5 px-6', $props.class)">
    <slot />
  </div>
</template>
