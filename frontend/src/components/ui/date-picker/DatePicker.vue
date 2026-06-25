<script setup>
import { ref, computed } from 'vue'
import { format, parse, isValid } from 'date-fns'
import { Popover, PopoverTrigger, PopoverContent } from '../popover'
import { Calendar } from '../calendar'
import Input from '../input/Input.vue'
import Button from '../button/Button.vue'
import { Calendar as CalendarIcon, X } from '@lucide/vue'
import { cn } from '@/lib/utils'

const props = defineProps({
  modelValue: {
    type: [Date, String],
    default: null,
  },
  class: {
    type: null,
    default: undefined,
  },
  placeholder: {
    type: String,
    default: 'YYYY-MM-DD',
  },
})

const emit = defineEmits(['update:modelValue'])

const open = ref(false)
const inputValue = ref('')

const dateValue = computed({
  get() {
    if (!props.modelValue) return null
    if (typeof props.modelValue === 'string') {
      return new Date(props.modelValue)
    }
    return props.modelValue
  },
  set(value) {
    if (value) {
      const dateString = format(value, 'yyyy-MM-dd')
      emit('update:modelValue', dateString)
      inputValue.value = dateString
    } else {
      emit('update:modelValue', null)
      inputValue.value = ''
    }
    open.value = false
  },
})

const displayValue = computed(() => {
  if (!dateValue.value) return ''
  return format(dateValue.value, 'MMM d, yyyy')
})

const handleInputChange = (value) => {
  inputValue.value = value
  
  if (!value) {
    emit('update:modelValue', null)
    return
  }

  // Try to parse the date
  const parsed = parse(value, 'yyyy-MM-dd', new Date())
  if (isValid(parsed)) {
    const dateString = format(parsed, 'yyyy-MM-dd')
    emit('update:modelValue', dateString)
  }
}

const clearDate = () => {
  emit('update:modelValue', null)
  inputValue.value = ''
}

// Initialize input value when component mounts or modelValue changes
const updateInputValue = () => {
  if (props.modelValue) {
    inputValue.value = typeof props.modelValue === 'string' ? props.modelValue : format(props.modelValue, 'yyyy-MM-dd')
  } else {
    inputValue.value = ''
  }
}

// Call on mount and when modelValue changes
updateInputValue()
</script>

<template>
  <Popover v-model:open="open">
    <div class="flex items-center gap-2">
      <Input
        :model-value="inputValue"
        :placeholder="placeholder"
        @update:model-value="handleInputChange"
        class="flex-1"
      />
      <PopoverTrigger as-child>
        <Button
          variant="outline"
          size="sm"
          class="h-9 w-9 p-0"
          type="button"
        >
          <CalendarIcon class="h-4 w-4" />
        </Button>
      </PopoverTrigger>
      <Button
        v-if="dateValue"
        variant="outline"
        size="sm"
        class="h-9 w-9 p-0"
        @click="clearDate"
        type="button"
      >
        <X class="h-4 w-4" />
      </Button>
    </div>
    <PopoverContent class="w-auto p-0 mt-2">
      <Calendar :model-value="dateValue" @update:model-value="dateValue = $event" />
    </PopoverContent>
  </Popover>
</template>
