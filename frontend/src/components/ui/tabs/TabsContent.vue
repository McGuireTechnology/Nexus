<script setup>
import { TabsContent } from "reka-ui"
import { cn } from "@/lib/utils"

defineProps({
  value: {
    type: String,
    required: true,
  },
  class: {
    type: null,
    default: undefined,
  },
})
</script>

<template>
  <TabsContent :value="value" :class="cn('flex-1 outline-none', $props.class)">
    <slot />
  </TabsContent>
</template>
