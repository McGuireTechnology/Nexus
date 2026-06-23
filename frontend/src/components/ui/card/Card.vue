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
  <div
    :class="
      cn(
        'bg-card text-card-foreground flex flex-col gap-6 rounded-lg border py-6 shadow-sm',
        $props.class,
      )
    "
  >
    <slot />
  </div>
</template>
