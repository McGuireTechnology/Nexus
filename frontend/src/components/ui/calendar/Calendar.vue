<script setup>
import { ref, computed } from 'vue'
import { format, startOfMonth, endOfMonth, startOfWeek, endOfWeek, eachDayOfInterval, isSameMonth, isToday, isEqual } from 'date-fns'
import Button from '../button/Button.vue'
import { ChevronLeft, ChevronRight } from '@lucide/vue'

const props = defineProps({
  modelValue: {
    type: Date,
    default: null,
  },
})

const emit = defineEmits(['update:modelValue'])

const currentMonth = ref(new Date())

const daysInView = computed(() => {
  const start = startOfWeek(startOfMonth(currentMonth.value))
  const end = endOfWeek(endOfMonth(currentMonth.value))
  return eachDayOfInterval({ start, end })
})

const weeks = computed(() => {
  const days = daysInView.value
  const weeks = []
  for (let i = 0; i < days.length; i += 7) {
    weeks.push(days.slice(i, i + 7))
  }
  return weeks
})

const monthYear = computed(() => format(currentMonth.value, 'MMMM yyyy'))

const previousMonth = () => {
  currentMonth.value = new Date(currentMonth.value.getFullYear(), currentMonth.value.getMonth() - 1)
}

const nextMonth = () => {
  currentMonth.value = new Date(currentMonth.value.getFullYear(), currentMonth.value.getMonth() + 1)
}

const selectDate = (date) => {
  emit('update:modelValue', date)
}

const isSelected = (date) => {
  return props.modelValue && isEqual(date, new Date(props.modelValue.getFullYear(), props.modelValue.getMonth(), props.modelValue.getDate()))
}
</script>

<template>
  <div class="p-3">
    <div class="flex items-center justify-between mb-4">
      <div class="font-semibold text-sm">{{ monthYear }}</div>
      <div class="flex gap-1">
        <Button variant="outline" size="sm" class="h-7 w-7 p-0" @click="previousMonth">
          <ChevronLeft class="h-4 w-4" />
        </Button>
        <Button variant="outline" size="sm" class="h-7 w-7 p-0" @click="nextMonth">
          <ChevronRight class="h-4 w-4" />
        </Button>
      </div>
    </div>

    <div class="mb-3">
      <div class="grid grid-cols-7 gap-1 mb-1">
        <div class="text-center text-xs font-semibold text-muted-foreground w-8 h-8">Su</div>
        <div class="text-center text-xs font-semibold text-muted-foreground w-8 h-8">Mo</div>
        <div class="text-center text-xs font-semibold text-muted-foreground w-8 h-8">Tu</div>
        <div class="text-center text-xs font-semibold text-muted-foreground w-8 h-8">We</div>
        <div class="text-center text-xs font-semibold text-muted-foreground w-8 h-8">Th</div>
        <div class="text-center text-xs font-semibold text-muted-foreground w-8 h-8">Fr</div>
        <div class="text-center text-xs font-semibold text-muted-foreground w-8 h-8">Sa</div>
      </div>

      <div v-for="(week, weekIndex) in weeks" :key="weekIndex" class="grid grid-cols-7 gap-1">
        <Button
          v-for="date in week"
          :key="date.toISOString()"
          variant="ghost"
          size="sm"
          class="h-8 w-8 p-0 font-normal text-sm"
          :class="[
            !isSameMonth(date, currentMonth) && 'text-muted-foreground opacity-50',
            isSelected(date) && 'bg-primary text-primary-foreground hover:bg-primary hover:text-primary-foreground',
            isToday(date) && !isSelected(date) && 'bg-accent text-accent-foreground',
          ]"
          @click="selectDate(date)"
        >
          {{ date.getDate() }}
        </Button>
      </div>
    </div>
  </div>
</template>
