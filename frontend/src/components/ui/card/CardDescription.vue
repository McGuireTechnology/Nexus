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
  <div :class="cn('text-muted-foreground text-sm', $props.class)">
    <slot />
  </div>
</template>
