<script setup>
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetFooter,
  SheetHeader,
  SheetTitle,
} from '@/components/ui/sheet'

defineProps({
  assetEditForm: {
    type: Object,
    required: true,
  },
  assetModels: {
    type: Array,
    required: true,
  },
  isLoading: {
    type: Boolean,
    required: true,
  },
  open: {
    type: Boolean,
    required: true,
  },
  projects: {
    type: Array,
    default: () => [],
  },
  selectedAssetEditModelIsCountable: {
    type: Function,
    required: true,
  },
})

defineEmits(['cancel', 'save', 'update:open'])
</script>

<template>
  <Sheet :open="open" @update:open="$emit('update:open', $event)">
    <SheetContent class="object-editor-sheet sm:max-w-md">
      <SheetHeader>
        <SheetTitle>Edit asset</SheetTitle>
        <SheetDescription>{{ assetEditForm.name || 'Update this asset record.' }}</SheetDescription>
      </SheetHeader>

      <form class="object-editor-form" @submit.prevent="$emit('save')">
        <Label>
          Model
          <select
            v-model="assetEditForm.modelId"
            class="select-control"
            required
            :disabled="assetModels.length === 0"
          >
            <option value="" disabled>Select a model</option>
            <option v-for="assetModel in assetModels" :key="assetModel.id" :value="assetModel.id">
              {{ assetModel.name }} ({{ assetModel.tracking_type }})
            </option>
          </select>
        </Label>

        <Label>
          Name
          <Input v-model="assetEditForm.name" autocomplete="off" maxlength="120" required />
        </Label>

        <Label>
          Project
          <select v-model="assetEditForm.projectId" class="select-control">
            <option value="">No project</option>
            <option v-for="project in projects" :key="project.id" :value="project.id">
              {{ project.name }}
            </option>
          </select>
        </Label>

        <Label v-if="!selectedAssetEditModelIsCountable()">
          Serial number
          <Input v-model="assetEditForm.serialNumber" autocomplete="off" maxlength="120" required />
        </Label>

        <Label v-else>
          Quantity
          <Input v-model="assetEditForm.quantity" min="1" required type="number" />
        </Label>

        <SheetFooter>
          <Button type="button" variant="outline" :disabled="isLoading" @click="$emit('cancel')">
            Cancel
          </Button>
          <Button type="submit" :disabled="isLoading || !assetEditForm.name.trim() || !assetEditForm.modelId">
            Save changes
          </Button>
        </SheetFooter>
      </form>
    </SheetContent>
  </Sheet>
</template>
