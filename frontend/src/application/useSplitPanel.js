import { computed, ref } from 'vue'

function clampSplitPercent(nextPercent, containerWidth) {
  const minPaneWidth = 320
  const minPercent = Math.max(25, Math.min(45, (minPaneWidth / containerWidth) * 100))
  const maxPercent = Math.min(75, 100 - minPercent)
  return Math.min(maxPercent, Math.max(minPercent, nextPercent))
}

export function useSplitPanel({ isEnabled = () => true, isMobile = () => false } = {}) {
  const split = ref(50)
  const isDragging = ref(false)

  const style = computed(() => ({
    '--master-detail-master-size': `${split.value}%`,
  }))

  function startDrag(event) {
    if (!isEnabled() || isMobile()) return

    const layoutElement = event.currentTarget.closest('.master-detail-layout')
    if (!layoutElement) return

    event.preventDefault()
    isDragging.value = true
    event.currentTarget.setPointerCapture?.(event.pointerId)

    const updateSplit = (pointerEvent) => {
      const rect = layoutElement.getBoundingClientRect()
      if (rect.width <= 0) return

      const nextPercent = ((pointerEvent.clientX - rect.left) / rect.width) * 100
      split.value = clampSplitPercent(nextPercent, rect.width)
    }

    updateSplit(event)

    const stopDragging = () => {
      isDragging.value = false
      window.removeEventListener('pointermove', updateSplit)
      window.removeEventListener('pointerup', stopDragging)
      window.removeEventListener('pointercancel', stopDragging)
    }

    window.addEventListener('pointermove', updateSplit)
    window.addEventListener('pointerup', stopDragging)
    window.addEventListener('pointercancel', stopDragging)
  }

  return {
    split,
    style,
    isDragging,
    startDrag,
  }
}
