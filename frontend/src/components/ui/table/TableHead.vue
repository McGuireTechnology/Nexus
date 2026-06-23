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
  <th :class="cn('text-foreground h-10 px-4 text-left align-middle font-medium whitespace-nowrap', $props.class)">
    <slot />
  </th>
</template>
