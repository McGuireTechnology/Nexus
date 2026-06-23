<script setup>
import { Label } from "reka-ui"
import { cn } from "@/lib/utils"

defineProps({
  class: {
    type: null,
    default: undefined,
  },
})
</script>

<template>
  <Label
    :class="
      cn(
        'flex flex-col gap-2 text-sm leading-none font-medium select-none group-data-[disabled=true]:pointer-events-none group-data-[disabled=true]:opacity-50 peer-disabled:cursor-not-allowed peer-disabled:opacity-50',
        $props.class,
      )
    "
  >
    <slot />
  </Label>
</template>
