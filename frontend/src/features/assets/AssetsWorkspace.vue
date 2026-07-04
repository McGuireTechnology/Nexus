<script setup>
import { PanelRightClose, Pencil, Plus } from '@lucide/vue'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

defineProps({
  assetCardEndOfSupportLabel: { type: Function, required: true },
  assetCardEndOfSupportValue: { type: Function, required: true },
  assetDetailSplitStyle: { type: Object, default: () => ({}) },
  assetForm: { type: Object, required: true },
  assetModelById: { type: Function, required: true },
  assetModelName: { type: Function, required: true },
  assetModels: { type: Array, default: () => [] },
  assets: { type: Array, default: () => [] },
  canManageAsset: { type: Function, required: true },
  closeAddSheet: { type: Function, required: true },
  closeAssetDetail: { type: Function, required: true },
  createAsset: { type: Function, required: true },
  focusedAsset: { type: Object, default: null },
  formatDate: { type: Function, required: true },
  isAddSheetOpen: { type: Boolean, default: false },
  isDraggingAssetSplit: { type: Boolean, default: false },
  isLoading: { type: Boolean, default: false },
  openAddSheet: { type: Function, required: true },
  openAssetDetail: { type: Function, required: true },
  projectName: { type: Function, required: true },
  projects: { type: Array, default: () => [] },
  selectedAssetModelIsCountable: { type: Boolean, default: false },
  startAssetSplitDrag: { type: Function, required: true },
  startEditingAsset: { type: Function, required: true },
  submitAddSheet: { type: Function, required: true },
})
</script>

<template>
  <section class="workspace workspace--wide">
    <section class="management-view" aria-label="Assets">
      <Card class="add-sheet-panel" :class="{ 'add-sheet-panel--open': isAddSheetOpen }">
        <CardHeader class="add-sheet-header">
          <CardTitle>Add asset</CardTitle>
          <CardDescription>Create a basic asset record assigned to a model.</CardDescription>
          <button class="add-sheet-close" type="button" aria-label="Close add panel" @click="closeAddSheet">
            ×
          </button>
        </CardHeader>
        <CardContent>
          <form class="management-form" @submit.prevent="submitAddSheet(createAsset)">
            <Label>
              Model
              <select
                v-model="assetForm.modelId"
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
              <Input v-model="assetForm.name" autocomplete="off" maxlength="120" required />
            </Label>

            <Label>
              Project
              <select v-model="assetForm.projectId" class="select-control">
                <option value="">No project</option>
                <option v-for="project in projects" :key="project.id" :value="project.id">
                  {{ project.name }}
                </option>
              </select>
            </Label>

            <Label v-if="!selectedAssetModelIsCountable">
              Serial number
              <Input v-model="assetForm.serialNumber" autocomplete="off" maxlength="120" required />
            </Label>

            <Label v-else>
              Quantity
              <Input v-model="assetForm.quantity" min="1" required type="number" />
            </Label>

            <Button :disabled="isLoading || assetModels.length === 0" type="submit">Add asset</Button>
          </form>
        </CardContent>
      </Card>

      <div
        class="master-detail-layout master-detail-layout--unframed"
        :class="{
          'master-detail-layout--open': focusedAsset,
          'master-detail-layout--resizing': isDraggingAssetSplit,
        }"
        :style="assetDetailSplitStyle"
      >
        <section class="master-panel master-panel--unframed" aria-label="Asset records">
          <header class="topbar master-pane-header">
            <div>
              <h1>Assets</h1>
              <p class="topbar-subtitle">{{ assets.length }} tracked record{{ assets.length === 1 ? '' : 's' }}</p>
            </div>
            <div class="topbar-actions">
              <Button type="button" @click="openAddSheet">
                <Plus class="topbar-action-icon" />
                Add
              </Button>
            </div>
          </header>

          <div v-if="assets.length === 0" class="record-empty-state">No assets yet.</div>

          <div v-else class="asset-cards-grid" role="list" aria-label="Asset records">
            <Card
              v-for="asset in assets"
              :key="asset.id"
              class="asset-record-card asset-record-card--clickable"
              :class="{ 'asset-record-card--selected': focusedAsset?.id === asset.id }"
              role="listitem"
              @click="openAssetDetail(asset)"
            >
              <CardHeader class="asset-record-card__header">
                <div class="object-record-card__title-row">
                  <CardTitle class="asset-record-card__title">{{ asset.name }}</CardTitle>
                  <button
                    v-if="canManageAsset(asset)"
                    class="object-edit-button"
                    type="button"
                    aria-label="Edit asset"
                    title="Edit"
                    @click.stop="startEditingAsset(asset)"
                  >
                    <Pencil class="object-edit-button__icon" />
                  </button>
                </div>
                <CardDescription class="asset-record-card__meta">{{ assetModelName(asset.model_id) }}</CardDescription>
                <CardDescription v-if="asset.project_id" class="asset-record-card__meta">
                  {{ projectName(asset.project_id) }}
                </CardDescription>
              </CardHeader>

              <CardContent class="asset-record-card__body">
                <dl class="asset-record-card__details">
                  <div v-if="assetModelById(asset.model_id)?.tracking_type !== 'countable'" class="asset-record-card__detail">
                    <dt>Serial number</dt>
                    <dd>{{ asset.serial_number || 'None' }}</dd>
                  </div>
                  <div v-else class="asset-record-card__detail">
                    <dt>Quantity</dt>
                    <dd>{{ asset.quantity }}</dd>
                  </div>
                  <div class="asset-record-card__detail">
                    <dt>{{ assetCardEndOfSupportLabel(asset.model_id) }}</dt>
                    <dd>{{ assetCardEndOfSupportValue(asset.model_id) }}</dd>
                  </div>
                  <div class="asset-record-card__detail">
                    <dt>Tenant ID</dt>
                    <dd>{{ asset.tenant_id }}</dd>
                  </div>
                  <div class="asset-record-card__detail">
                    <dt>Created</dt>
                    <dd>{{ formatDate(asset.created_at) }}</dd>
                  </div>
                </dl>
              </CardContent>
            </Card>
          </div>
        </section>

        <button
          v-if="focusedAsset"
          class="master-detail-resizer"
          type="button"
          aria-label="Resize asset detail split"
          title="Resize"
          @pointerdown="startAssetSplitDrag"
        ></button>

        <aside v-if="focusedAsset" class="detail-pane detail-pane--unframed" aria-label="Asset detail">
          <div class="detail-pane-header">
            <div>
              <p class="eyebrow">Asset</p>
              <h2 class="detail-pane-title">{{ focusedAsset.name }}</h2>
              <p class="detail-pane-meta">{{ assetModelName(focusedAsset.model_id) }}</p>
            </div>
            <div class="detail-pane-actions">
              <button
                v-if="canManageAsset(focusedAsset)"
                class="detail-pane-action"
                type="button"
                aria-label="Edit asset"
                title="Edit"
                @click="startEditingAsset(focusedAsset)"
              >
                <Pencil class="detail-pane-action-icon" />
              </button>
              <button class="detail-pane-close" type="button" aria-label="Close asset detail" title="Close asset detail" @click="closeAssetDetail">
                <PanelRightClose class="detail-pane-close-icon" />
              </button>
            </div>
          </div>

          <div class="detail-pane-body">
            <dl class="detail-field-list" aria-label="Asset fields">
              <div>
                <dt>Model</dt>
                <dd>{{ assetModelName(focusedAsset.model_id) }}</dd>
              </div>
              <div>
                <dt>Project</dt>
                <dd>{{ focusedAsset.project_id ? projectName(focusedAsset.project_id) : '-' }}</dd>
              </div>
              <div v-if="assetModelById(focusedAsset.model_id)?.tracking_type !== 'countable'">
                <dt>Serial number</dt>
                <dd>{{ focusedAsset.serial_number || '-' }}</dd>
              </div>
              <div v-else>
                <dt>Quantity</dt>
                <dd>{{ focusedAsset.quantity }}</dd>
              </div>
              <div>
                <dt>{{ assetCardEndOfSupportLabel(focusedAsset.model_id) }}</dt>
                <dd>{{ assetCardEndOfSupportValue(focusedAsset.model_id) }}</dd>
              </div>
              <div>
                <dt>Tenant ID</dt>
                <dd>{{ focusedAsset.tenant_id }}</dd>
              </div>
              <div>
                <dt>ID</dt>
                <dd>{{ focusedAsset.id }}</dd>
              </div>
              <div>
                <dt>Created</dt>
                <dd>{{ formatDate(focusedAsset.created_at) }}</dd>
              </div>
            </dl>
          </div>
        </aside>
      </div>
    </section>
  </section>
</template>
