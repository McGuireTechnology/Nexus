<script setup>
import { computed } from "vue"
import { X } from "@lucide/vue"
import { DialogContent, DialogPortal } from "reka-ui"
import { cn } from "@/lib/utils"
import SheetClose from "./SheetClose.vue"
import SheetOverlay from "./SheetOverlay.vue"

const props = defineProps({
  class: {
    type: null,
    default: undefined,
  },
  side: {
    type: String,
    default: "right",
  },
})

const sideClasses = computed(() => {
  const sides = {
    top: "inset-x-0 top-0 border-b data-[state=closed]:slide-out-to-top data-[state=open]:slide-in-from-top",
    bottom: "inset-x-0 bottom-0 border-t data-[state=closed]:slide-out-to-bottom data-[state=open]:slide-in-from-bottom",
    left: "inset-y-0 left-0 h-full w-3/4 border-r data-[state=closed]:slide-out-to-left data-[state=open]:slide-in-from-left sm:max-w-sm",
    right: "inset-y-0 right-0 h-full w-3/4 border-l data-[state=closed]:slide-out-to-right data-[state=open]:slide-in-from-right sm:max-w-sm",
  }

  return sides[props.side] || sides.right
})
</script>

<template>
  <DialogPortal>
    <slot name="overlay">
      <SheetOverlay />
    </slot>
    <DialogContent
      :class="
        cn(
          'bg-background data-[state=open]:animate-in data-[state=closed]:animate-out fixed z-50 flex flex-col gap-4 p-6 shadow-lg transition ease-in-out data-[state=closed]:duration-300 data-[state=open]:duration-500',
          sideClasses,
          props.class,
        )
      "
    >
      <slot />
      <SheetClose class="ring-offset-background focus:ring-ring data-[state=open]:bg-secondary absolute top-4 right-4 rounded-xs opacity-70 transition-opacity hover:opacity-100 focus:ring-2 focus:ring-offset-2 focus:outline-hidden disabled:pointer-events-none">
        <X class="size-4" />
        <span class="sr-only">Close</span>
      </SheetClose>
    </DialogContent>
  </DialogPortal>
</template>
