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
  <tfoot :class="cn('bg-muted/50 border-t font-medium [&>tr]:last:border-b-0', $props.class)">
    <slot />
  </tfoot>
</template>
