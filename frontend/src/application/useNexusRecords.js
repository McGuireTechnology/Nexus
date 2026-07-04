import { ref } from 'vue'

export function useNexusRecords() {
  const tenants = ref([])
  const tenantScopeOptions = ref([])
  const selectedTenantFilter = ref('')
  const selectedProjectFilter = ref('')
  const selectedSchoolFilter = ref('')
  const selectedSchoolYearFilter = ref('')
  const selectedSchoolCalendarFilter = ref('')
  const users = ref([])
  const userGroups = ref([])
  const projects = ref([])
  const issues = ref([])
  const configurationItems = ref([])
  const contacts = ref([])
  const issueTypes = ref([])
  const issueStatuses = ref([])
  const issuePriorities = ref([])
  const issueWorkflows = ref([])
  const issueWorkflowStatuses = ref([])
  const issueWorkflowTransitions = ref([])
  const issueLinkTypes = ref([])
  const issueFields = ref([])
  const issueScreens = ref([])
  const issueScreenFields = ref([])
  const schoolGradeLevels = ref([])
  const employmentAssignmentTypes = ref([])
  const currentUserSessions = ref([])
  const currentUserPreferences = ref(null)
  const currentUserGroups = ref([])
  const assets = ref([])
  const assetModels = ref([])
  const assetManufacturers = ref([])
  const assetAssignments = ref([])
  const assetTypes = ref([])
  const assetCirculations = ref([])
  const assetRepairs = ref([])
  const persons = ref([])
  const identities = ref([])
  const schools = ref([])
  const schoolYears = ref([])
  const schoolCalendars = ref([])
  const schoolEnrollments = ref([])
  const schoolEmployments = ref([])
  const schoolEmploymentAssignments = ref([])
  const locationTypes = ref([])
  const locations = ref([])
  
  return {
    tenants,
    tenantScopeOptions,
    selectedTenantFilter,
    selectedProjectFilter,
    selectedSchoolFilter,
    selectedSchoolYearFilter,
    selectedSchoolCalendarFilter,
    users,
    userGroups,
    projects,
    issues,
    configurationItems,
    contacts,
    issueTypes,
    issueStatuses,
    issuePriorities,
    issueWorkflows,
    issueWorkflowStatuses,
    issueWorkflowTransitions,
    issueLinkTypes,
    issueFields,
    issueScreens,
    issueScreenFields,
    schoolGradeLevels,
    employmentAssignmentTypes,
    currentUserSessions,
    currentUserPreferences,
    currentUserGroups,
    assets,
    assetModels,
    assetManufacturers,
    assetAssignments,
    assetTypes,
    assetCirculations,
    assetRepairs,
    persons,
    identities,
    schools,
    schoolYears,
    schoolCalendars,
    schoolEnrollments,
    schoolEmployments,
    schoolEmploymentAssignments,
    locationTypes,
    locations,
  }
}
