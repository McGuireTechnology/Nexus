<script setup>
import { DialogDescription } from "reka-ui"
import { cn } from "@/lib/utils"

defineProps({
  class: {
    type: null,
    default: undefined,
  },
})
</script>

<template>
  <DialogDescription :class="cn('text-muted-foreground text-sm', $props.class)">
    <slot />
  </DialogDescription>
</template>
