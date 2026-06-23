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
  <caption :class="cn('text-muted-foreground mt-4 text-sm', $props.class)">
    <slot />
  </caption>
</template>
