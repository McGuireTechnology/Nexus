<script setup>
import { Button } from '@/components/ui/button'
import { DatePicker } from '@/components/ui/date-picker'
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
  assetManufacturers: {
    type: Array,
    required: true,
  },
  assetModelEditForm: {
    type: Object,
    required: true,
  },
  assetTypes: {
    type: Array,
    required: true,
  },
  assetTypeEndOfSupportLabel: {
    type: Function,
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
})

defineEmits(['cancel', 'save', 'update:open'])
</script>

<template>
  <Sheet :open="open" @update:open="$emit('update:open', $event)">
    <SheetContent class="object-editor-sheet sm:max-w-md">
      <SheetHeader>
        <SheetTitle>Edit asset model</SheetTitle>
        <SheetDescription>{{ assetModelEditForm.name || 'Update this model record.' }}</SheetDescription>
      </SheetHeader>

      <form class="object-editor-form" @submit.prevent="$emit('save')">
        <Label>
          Asset type
          <select
            v-model="assetModelEditForm.assetTypeId"
            class="select-control"
            required
            :disabled="assetTypes.length === 0"
          >
            <option value="" disabled>Select an asset type</option>
            <option v-for="assetType in assetTypes" :key="assetType.id" :value="assetType.id">
              {{ assetType.name }}
            </option>
          </select>
        </Label>

        <Label>
          Manufacturer
          <select
            v-model="assetModelEditForm.manufacturerId"
            class="select-control"
            required
            :disabled="assetManufacturers.length === 0"
          >
            <option value="" disabled>Select a manufacturer</option>
            <option v-for="manufacturer in assetManufacturers" :key="manufacturer.id" :value="manufacturer.id">
              {{ manufacturer.name }}
            </option>
          </select>
        </Label>

        <Label>
          Name
          <Input v-model="assetModelEditForm.name" autocomplete="off" maxlength="120" required />
        </Label>

        <Label>
          Tracking
          <select v-model="assetModelEditForm.trackingType" class="select-control" required>
            <option value="serialized">Serialized</option>
            <option value="countable">Countable</option>
          </select>
        </Label>

        <Label class="flex flex-col gap-2">
          {{
            assetModelEditForm.assetTypeId
              ? assetTypeEndOfSupportLabel(assetModelEditForm.assetTypeId) || 'End of support'
              : 'End of support'
          }}
          <DatePicker v-model="assetModelEditForm.endOfSupport" placeholder="Pick a date" />
        </Label>

        <SheetFooter>
          <Button type="button" variant="outline" :disabled="isLoading" @click="$emit('cancel')">
            Cancel
          </Button>
          <Button
            type="submit"
            :disabled="
              isLoading ||
              !assetModelEditForm.name.trim() ||
              !assetModelEditForm.assetTypeId ||
              !assetModelEditForm.manufacturerId
            "
          >
            Save changes
          </Button>
        </SheetFooter>
      </form>
    </SheetContent>
  </Sheet>
</template>
