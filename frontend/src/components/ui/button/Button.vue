<script setup>
import { computed } from "vue"
import { cn } from "@/lib/utils"
import { buttonVariants } from "."

const props = defineProps({
  variant: {
    type: String,
    default: "default",
  },
  size: {
    type: String,
    default: "default",
  },
  class: {
    type: null,
    default: undefined,
  },
  type: {
    type: String,
    default: "button",
  },
})

const classes = computed(() => cn(buttonVariants({ variant: props.variant, size: props.size }), props.class))
</script>

<template>
  <button :type="type" :class="classes">
    <slot />
  </button>
</template>
