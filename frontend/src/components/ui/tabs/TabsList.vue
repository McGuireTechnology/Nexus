<script setup>
import { TabsList } from "reka-ui"
import { cn } from "@/lib/utils"

defineProps({
  class: {
    type: null,
    default: undefined,
  },
})
</script>

<template>
  <TabsList
    :class="
      cn(
        'bg-muted text-muted-foreground inline-flex h-9 w-fit items-center justify-center rounded-lg p-[3px]',
        $props.class,
      )
    "
  >
    <slot />
  </TabsList>
</template>
