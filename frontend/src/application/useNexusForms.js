import { reactive } from 'vue'

export function useNexusForms() {
  const signInForm = reactive({
    identifier: '',
    password: '',
  })
  
  const signUpForm = reactive({
    username: '',
    email: '',
    password: '',
  })
  
  const tenantForm = reactive({
    name: '',
  })
  
  const assetForm = reactive({
    modelId: '',
    projectId: '',
    name: '',
    serialNumber: '',
    quantity: 1,
  })
  
  const assetEditForm = reactive({
    id: '',
    modelId: '',
    projectId: '',
    name: '',
    serialNumber: '',
    quantity: 1,
  })
  
  const assetModelForm = reactive({
    name: '',
    trackingType: 'serialized',
    assetTypeId: '',
    manufacturerId: '',
    endOfSupport: '',
  })
  
  const assetModelEditForm = reactive({
    id: '',
    name: '',
    trackingType: 'serialized',
    assetTypeId: '',
    manufacturerId: '',
    endOfSupport: '',
  })
  
  const assetManufacturerForm = reactive({
    name: '',
  })
  
  const assetTypeForm = reactive({
    name: '',
    endOfSupportLabel: '',
  })
  
  const projectForm = reactive({
    name: '',
    description: '',
  })
  
  const assetAssignmentForm = reactive({
    assetId: '',
    ownerType: 'location',
    personId: '',
    locationId: '',
    startDate: new Date().toISOString().slice(0, 10),
    endDate: '',
  })
  
  const assetCirculationForm = reactive({
    assetId: '',
    circulationType: 'moved_to_location',
    personId: '',
    locationId: '',
    occurredAt: '',
    notes: '',
  })
  
  const assetRepairForm = reactive({
    assetId: '',
    title: '',
    description: '',
    locationId: '',
    priority: 'normal',
    status: 'open',
    reportedAt: '',
    resolvedAt: '',
  })
  
  const issueForm = reactive({
    projectId: '',
    issueType: 'service_request',
    title: '',
    description: '',
    priority: 'normal',
    status: 'open',
    openedAt: '',
    closedAt: '',
  })
  
  const identityForm = reactive({
    personId: '',
    lastName: '',
    firstName: '',
    middleName: '',
  })
  
  const locationTypeForm = reactive({
    name: '',
  })
  
  const locationForm = reactive({
    parentId: '',
    name: '',
    typeId: '',
  })
  
  const schoolForm = reactive({
    name: '',
    key: '',
  })
  
  const schoolYearForm = reactive({
    name: '',
    key: '',
    start: '',
    end: '',
  })
  
  const schoolCalendarForm = reactive({
    schoolId: '',
    calendarId: '',
    name: '',
    key: '',
  })
  
  const schoolEnrollmentForm = reactive({
    personId: '',
    calendarId: '',
  })
  
  const schoolEmploymentForm = reactive({
    personId: '',
    startDate: '',
    endDate: '',
  })
  
  const schoolEmploymentAssignmentForm = reactive({
    personId: '',
    schoolId: '',
    startDate: '',
    endDate: '',
  })
  
  const userGroupForm = reactive({
    name: '',
  })
  
  const userEditForm = reactive({
    id: '',
    username: '',
    email: '',
    personId: '',
    password: '',
  })
  
  
  return {
    signInForm,
    signUpForm,
    tenantForm,
    assetForm,
    assetEditForm,
    assetModelForm,
    assetModelEditForm,
    assetManufacturerForm,
    assetTypeForm,
    projectForm,
    assetAssignmentForm,
    assetCirculationForm,
    assetRepairForm,
    issueForm,
    identityForm,
    locationTypeForm,
    locationForm,
    schoolForm,
    schoolYearForm,
    schoolCalendarForm,
    schoolEnrollmentForm,
    schoolEmploymentForm,
    schoolEmploymentAssignmentForm,
    userGroupForm,
    userEditForm,
  }
}
