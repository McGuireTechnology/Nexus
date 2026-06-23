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
  <td :class="cn('p-4 align-middle whitespace-nowrap', $props.class)">
    <slot />
  </td>
</template>
