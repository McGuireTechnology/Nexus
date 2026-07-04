<script setup>
import AssetEditorSheet from '@/features/assets/AssetEditorSheet.vue'
import AssetModelEditorSheet from '@/features/assets/AssetModelEditorSheet.vue'

const { app } = defineProps({
  app: {
    type: Object,
    required: true,
  },
})

const {
  assetEditForm,
  assetManufacturers,
  assetModelEditForm,
  assetModels,
  assetTypeEndOfSupportLabel,
  assetTypes,
  closeAssetEditSheet,
  closeEditSheet,
  handleEditSheetOpenChange,
  isAssetEditSheetOpen,
  isEditSheetOpen,
  isLoading,
  projects,
  selectedAssetEditModelIsCountable,
  updateAsset,
  updateAssetModel,
} = app
</script>

<template>
  <AssetModelEditorSheet
    :asset-manufacturers="assetManufacturers"
    :asset-model-edit-form="assetModelEditForm"
    :asset-types="assetTypes"
    :asset-type-end-of-support-label="assetTypeEndOfSupportLabel"
    :is-loading="isLoading"
    :open="isEditSheetOpen"
    @cancel="closeEditSheet"
    @save="updateAssetModel"
    @update:open="handleEditSheetOpenChange"
  />

  <AssetEditorSheet
    :asset-edit-form="assetEditForm"
    :asset-models="assetModels"
    :is-loading="isLoading"
    :open="isAssetEditSheetOpen"
    :projects="projects"
    :selected-asset-edit-model-is-countable="selectedAssetEditModelIsCountable"
    @cancel="closeAssetEditSheet"
    @save="updateAsset"
    @update:open="(open) => (open ? (isAssetEditSheetOpen = true) : closeAssetEditSheet())"
  />
</template>
