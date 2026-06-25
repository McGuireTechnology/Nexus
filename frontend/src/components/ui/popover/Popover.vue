<script setup>
import { ref } from 'vue'
import { PopoverRoot as PopoverPrimitive } from 'radix-vue'
import { cn } from '@/lib/utils'

defineProps({
  open: {
    type: Boolean,
    default: undefined,
  },
  defaultOpen: {
    type: Boolean,
    default: false,
  },
  contentClass: {
    type: null,
    default: undefined,
  },
})

defineEmits(['update:open'])
</script>

<template>
  <PopoverPrimitive :open="open" :default-open="defaultOpen" @update:open="$emit('update:open', $event)">
    <slot />
  </PopoverPrimitive>
</template>
