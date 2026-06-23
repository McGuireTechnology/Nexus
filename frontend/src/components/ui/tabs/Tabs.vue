<script setup>
import { TabsRoot, useForwardPropsEmits } from "reka-ui"
import { cn } from "@/lib/utils"

const props = defineProps({
  modelValue: {
    type: String,
    default: undefined,
  },
  defaultValue: {
    type: String,
    default: undefined,
  },
  class: {
    type: null,
    default: undefined,
  },
})

const emits = defineEmits(["update:modelValue"])
const forwarded = useForwardPropsEmits(props, emits)
</script>

<template>
  <TabsRoot v-bind="forwarded" :class="cn('flex flex-col gap-2', $props.class)">
    <slot />
  </TabsRoot>
</template>
