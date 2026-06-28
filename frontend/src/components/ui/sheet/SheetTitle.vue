<script setup>
import { DialogTitle } from "reka-ui"
import { cn } from "@/lib/utils"

defineProps({
  class: {
    type: null,
    default: undefined,
  },
})
</script>

<template>
  <DialogTitle :class="cn('text-foreground font-semibold', $props.class)">
    <slot />
  </DialogTitle>
</template>
