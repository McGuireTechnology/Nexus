<script setup>
import { Toaster } from 'vue-sonner'
import 'vue-sonner/style.css'

const props = defineProps({
  position: {
    type: String,
    default: 'top-center',
  },
  richColors: {
    type: Boolean,
    default: true,
  },
  closeButton: {
    type: Boolean,
    default: true,
  },
  duration: {
    type: Number,
    default: 5000,
  },
  expand: {
    type: Boolean,
    default: false,
  },
  offset: {
    type: [String, Number],
    default: 16,
  },
})
</script>

<template>
  <Toaster
    :position="props.position"
    :rich-colors="props.richColors"
    :close-button="props.closeButton"
    :duration="props.duration"
    :expand="props.expand"
    :offset="props.offset"
    :toast-options="{
      classNames: {
        toast: 'sonner-toast',
        title: 'sonner-toast__title',
        description: 'sonner-toast__description',
        closeButton: 'sonner-toast__close',
      },
    }"
  />
</template>
