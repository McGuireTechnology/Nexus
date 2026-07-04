<script setup>
import { PanelRightClose, Pencil, Plus } from '@lucide/vue'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { DatePicker } from '@/components/ui/date-picker'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

defineProps({
  assetManufacturers: { type: Array, default: () => [] },
  assetModelDetailSplitStyle: { type: Object, default: () => ({}) },
  assetModelEndOfSupportLabel: { type: Function, required: true },
  assetModelEndOfSupportValue: { type: Function, required: true },
  assetModelForm: { type: Object, required: true },
  assetModels: { type: Array, default: () => [] },
  assetManufacturerName: { type: Function, required: true },
  assetTypes: { type: Array, default: () => [] },
  assetTypeName: { type: Function, required: true },
  canManageAssetModel: { type: Function, required: true },
  closeAddSheet: { type: Function, required: true },
  closeAssetModelDetail: { type: Function, required: true },
  createAssetModel: { type: Function, required: true },
  focusedAssetModel: { type: Object, default: null },
  focusedAssetModelAssets: { type: Array, default: () => [] },
  formatFieldName: { type: Function, required: true },
  isAddSheetOpen: { type: Boolean, default: false },
  isDraggingAssetModelSplit: { type: Boolean, default: false },
  isLoading: { type: Boolean, default: false },
  openAddSheet: { type: Function, required: true },
  openAssetModelDetail: { type: Function, required: true },
  openAssetModelRelatedAssetDetail: { type: Function, required: true },
  startAssetModelSplitDrag: { type: Function, required: true },
  startEditingAssetModel: { type: Function, required: true },
  submitAddSheet: { type: Function, required: true },
})
</script>

<template>
  <section class="workspace workspace--wide">
    <section class="management-view" aria-label="Asset models">
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add asset model</CardTitle>
          <CardDescription>Create a reusable model for assets.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form management-form--compact" @submit.prevent="submitAddSheet(createAssetModel)">
            <Label>
              Asset type
              <select
                v-model="assetModelForm.assetTypeId"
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
                v-model="assetModelForm.manufacturerId"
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
              <Input v-model="assetModelForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Label>
              Tracking
              <select v-model="assetModelForm.trackingType" class="select-control" required>
                <option value="serialized">Serialized</option>
                <option value="countable">Countable</option>
              </select>
            </Label>

            <Label class="flex flex-col gap-2">
              End of support
              <DatePicker v-model="assetModelForm.endOfSupport" placeholder="Pick a date" />
            </Label>

            <Button :disabled="isLoading || assetTypes.length === 0 || assetManufacturers.length === 0" type="submit">
              Add model
            </Button>
          </form>
        </CardContent>
      </Card>

      <div
        class="master-detail-layout master-detail-layout--unframed"
        :class="{
          'master-detail-layout--open': focusedAssetModel,
          'master-detail-layout--resizing': isDraggingAssetModelSplit,
        }"
        :style="assetModelDetailSplitStyle"
      >
        <section class="master-panel master-panel--unframed" aria-label="Asset model records">
          <header class="topbar master-pane-header">
            <div>
              <h1>Asset Models</h1>
              <p class="topbar-subtitle">{{ assetModels.length }} tracked record{{ assetModels.length === 1 ? '' : 's' }}</p>
            </div>
            <div class="topbar-actions">
              <Button type="button" @click="openAddSheet">
                <Plus class="topbar-action-icon" />
                Add
              </Button>
            </div>
          </header>

          <div v-if="assetModels.length === 0" class="record-empty-state">No asset models yet.</div>
          <div v-else class="object-cards-grid">
            <Card
              v-for="assetModel in assetModels"
              :key="assetModel.id"
              class="object-record-card object-record-card--clickable"
              :class="{ 'object-record-card--selected': focusedAssetModel?.id === assetModel.id }"
              @click="openAssetModelDetail(assetModel)"
            >
              <CardHeader class="object-record-card__header">
                <div class="object-record-card__title-row">
                  <h3 class="object-record-card__title">{{ assetModel.name }}</h3>
                  <button
                    v-if="canManageAssetModel(assetModel)"
                    class="object-edit-button"
                    type="button"
                    aria-label="Edit asset model"
                    title="Edit"
                    @click.stop="startEditingAssetModel(assetModel)"
                  >
                    <Pencil class="object-edit-button__icon" />
                  </button>
                </div>
                <p class="object-record-card__meta">{{ assetManufacturerName(assetModel.manufacturer_id) }}</p>
              </CardHeader>
              <CardContent class="object-record-card__body">
                <dl class="object-record-card__details">
                  <div class="object-record-card__detail">
                    <dt>Type</dt>
                    <dd>{{ assetTypeName(assetModel.asset_type_id) }}</dd>
                  </div>
                  <div class="object-record-card__detail">
                    <dt>Tracking</dt>
                    <dd>{{ formatFieldName(assetModel.tracking_type) }}</dd>
                  </div>
                  <div class="object-record-card__detail">
                    <dt>{{ assetModelEndOfSupportLabel(assetModel) }}</dt>
                    <dd>{{ assetModelEndOfSupportValue(assetModel) }}</dd>
                  </div>
                  <div class="object-record-card__detail">
                    <dt>Tenant ID</dt>
                    <dd>{{ assetModel.tenant_id }}</dd>
                  </div>
                </dl>
              </CardContent>
            </Card>
          </div>
        </section>

        <button
          v-if="focusedAssetModel"
          class="master-detail-resizer"
          type="button"
          aria-label="Resize asset model detail split"
          title="Resize"
          @pointerdown="startAssetModelSplitDrag"
        ></button>

        <aside v-if="focusedAssetModel" class="detail-pane detail-pane--unframed" aria-label="Asset model detail">
          <div class="detail-pane-header">
            <div>
              <p class="eyebrow">Asset model</p>
              <h2 class="detail-pane-title">{{ focusedAssetModel.name }}</h2>
              <p class="detail-pane-meta">{{ formatFieldName(focusedAssetModel.tracking_type) }}</p>
            </div>
            <div class="detail-pane-actions">
              <button
                v-if="canManageAssetModel(focusedAssetModel)"
                class="detail-pane-action"
                type="button"
                aria-label="Edit asset model"
                title="Edit"
                @click="startEditingAssetModel(focusedAssetModel)"
              >
                <Pencil class="detail-pane-action-icon" />
              </button>
              <button class="detail-pane-close" type="button" aria-label="Close detail" title="Close detail" @click="closeAssetModelDetail">
                <PanelRightClose class="detail-pane-close-icon" />
              </button>
            </div>
          </div>

          <div class="detail-pane-body">
            <dl class="detail-field-list" aria-label="Asset model fields">
              <div>
                <dt>Type</dt>
                <dd>{{ assetTypeName(focusedAssetModel.asset_type_id) }}</dd>
              </div>
              <div>
                <dt>Manufacturer</dt>
                <dd>{{ assetManufacturerName(focusedAssetModel.manufacturer_id) }}</dd>
              </div>
              <div>
                <dt>{{ assetModelEndOfSupportLabel(focusedAssetModel) }}</dt>
                <dd>{{ assetModelEndOfSupportValue(focusedAssetModel) }}</dd>
              </div>
              <div>
                <dt>ID</dt>
                <dd>{{ focusedAssetModel.id }}</dd>
              </div>
            </dl>

            <section>
              <h3 class="detail-pane-section-title">Assets</h3>
              <p class="detail-pane-section-count">{{ focusedAssetModelAssets.length }} asset{{ focusedAssetModelAssets.length === 1 ? '' : 's' }}</p>
              <div v-if="focusedAssetModelAssets.length === 0" class="record-empty-state">
                No assets reference this model.
              </div>
              <Table v-else>
                <TableHeader>
                  <TableRow>
                    <TableHead>Name</TableHead>
                    <TableHead>Serial</TableHead>
                    <TableHead>Qty</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  <TableRow
                    v-for="asset in focusedAssetModelAssets"
                    :key="asset.id"
                    class="detail-pane-row"
                    @click="openAssetModelRelatedAssetDetail(asset)"
                  >
                    <TableCell>{{ asset.name }}</TableCell>
                    <TableCell>{{ asset.serial_number || '-' }}</TableCell>
                    <TableCell>{{ asset.quantity }}</TableCell>
                  </TableRow>
                </TableBody>
              </Table>
            </section>
          </div>
        </aside>
      </div>
    </section>
  </section>
</template>
