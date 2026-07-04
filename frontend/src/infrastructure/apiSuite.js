function joinPath(basePath, id, suffix = '') {
  const encodedId = id === undefined || id === null ? '' : `/${encodeURIComponent(id)}`
  return `${basePath}${encodedId}${suffix}`
}

function jsonOptions(method, body, headers) {
  return {
    method,
    headers: {
      ...headers,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
  }
}

function createResource(send, basePath, { updateMethod = 'PATCH' } = {}) {
  return {
    list: (options) => send('GET', basePath, options),
    create: (body, options) => send('POST', basePath, { ...options, body }),
    read: (id, options) => send('GET', joinPath(basePath, id), options),
    update: (id, body, options) => send(updateMethod, joinPath(basePath, id), { ...options, body }),
    delete: (id, options) => send('DELETE', joinPath(basePath, id), options),
    action: (id, action, options) => send('POST', joinPath(basePath, id, `/${action}`), options),
  }
}

function createListCreateResource(send, basePath) {
  return {
    list: (options) => send('GET', basePath, options),
    create: (body, options) => send('POST', basePath, { ...options, body }),
  }
}

function createReadUpdateDeleteResource(send, basePath) {
  return {
    list: (options) => send('GET', basePath, options),
    read: (id, options) => send('GET', joinPath(basePath, id), options),
    update: (id, body, options) => send('PATCH', joinPath(basePath, id), { ...options, body }),
    delete: (id, options) => send('DELETE', joinPath(basePath, id), options),
  }
}

function createLifecycleResource(send, basePath, options) {
  const resource = createResource(send, basePath, options)
  return {
    ...resource,
    archive: (id, options) => resource.action(id, 'archive', options),
    restore: (id, options) => resource.action(id, 'restore', options),
  }
}

function createIssueCatalogResource(send, basePath, idSegment) {
  return {
    list: (options) => send('GET', basePath, options),
    create: (body, options) => send('POST', basePath, { ...options, body }),
    read: (id, options) => send('GET', `${basePath}/${encodeURIComponent(id)}`, options),
    update: (id, body, options) => send('PATCH', `${basePath}/${encodeURIComponent(id)}`, { ...options, body }),
    delete: (id, options) => send('DELETE', `${basePath}/${encodeURIComponent(id)}`, options),
    idSegment,
  }
}

export function createApiSuite(request, { authHeaders, scopedAuthHeaders }) {
  function headersFor({ scoped = true, includeTenantFilter = true } = {}) {
    return scoped
      ? scopedAuthHeaders({ includeTenantFilter })
      : authHeaders()
  }

  async function send(method, path, { body, scoped = true, includeTenantFilter = true, headers } = {}) {
    const requestHeaders = headers || headersFor({ scoped, includeTenantFilter })
    const options = body === undefined
      ? { method, headers: requestHeaders }
      : jsonOptions(method, body, requestHeaders)

    return request(path, options)
  }

  const assets = createLifecycleResource(send, '/assets')
  const assignments = createResource(send, '/assignments')
  const configurationItems = createLifecycleResource(send, '/configuration-items')
  const groups = createLifecycleResource(send, '/groups')
  const issues = createLifecycleResource(send, '/issues')
  const persons = createLifecycleResource(send, '/persons')
  const projects = createLifecycleResource(send, '/projects')
  const schools = createLifecycleResource(send, '/schools')
  const schoolYears = createLifecycleResource(send, '/school-years')
  const tenants = createLifecycleResource(send, '/tenants')
  const users = createResource(send, '/users')
  const systemResources = {
    tenants: {
      ...tenants,
      groups: (tenantId, options) => send('GET', `/tenants/${encodeURIComponent(tenantId)}/groups`, options),
    },
    users: {
      ...users,
      deactivate: (userId, options) => users.action(userId, 'deactivate', options),
      restore: (userId, options) => users.action(userId, 'restore', options),
      groups: (userId, options) => send('GET', `/users/${encodeURIComponent(userId)}/groups`, options),
      addGroup: (userId, body, options) => send('POST', `/users/${encodeURIComponent(userId)}/groups`, { ...options, body }),
      removeGroup: (userId, groupId, options) => send('DELETE', `/users/${encodeURIComponent(userId)}/groups/${encodeURIComponent(groupId)}`, options),
    },
    groups: {
      ...groups,
      memberships: (groupId, options) => send('GET', `/groups/${encodeURIComponent(groupId)}/memberships`, options),
      addMembership: (groupId, body, options) => send('POST', `/groups/${encodeURIComponent(groupId)}/memberships`, { ...options, body }),
      removeMembership: (groupId, membershipId, options) => send(
        'DELETE',
        `/groups/${encodeURIComponent(groupId)}/memberships/${encodeURIComponent(membershipId)}`,
        options,
      ),
    },
  }

  return {
    send,
    system: {
      root: () => send('GET', '/', { scoped: false }),
      health: () => send('GET', '/health', { scoped: false }),
      ...systemResources,
    },
    me: {
      read: () => send('GET', '/me', { includeTenantFilter: false }),
      signin: (formData) => request('/me/signin', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
      }),
      signup: (body) => send('POST', '/me/signup', { body, scoped: false }),
      signout: () => send('POST', '/me/signout', { includeTenantFilter: false }),
      tenants: () => send('GET', '/me/tenants', { includeTenantFilter: false }),
      currentTenant: () => send('GET', '/me/current-tenant', { includeTenantFilter: false }),
      setCurrentTenant: (body) => send('POST', '/me/current-tenant', { body, includeTenantFilter: false }),
      projects: () => send('GET', '/me/projects'),
      currentProject: () => send('GET', '/me/current-project'),
      setCurrentProject: (body) => send('POST', '/me/current-project', { body }),
      schools: () => send('GET', '/me/schools'),
      currentSchool: () => send('GET', '/me/current-school'),
      setCurrentSchool: (body) => send('POST', '/me/current-school', { body }),
      schoolYears: () => send('GET', '/me/school-years'),
      currentSchoolYear: () => send('GET', '/me/current-school-year'),
      setCurrentSchoolYear: (body) => send('POST', '/me/current-school-year', { body }),
      schoolCalendars: () => send('GET', '/me/school-calendars'),
      currentSchoolCalendar: () => send('GET', '/me/current-school-calendar'),
      setCurrentSchoolCalendar: (body) => send('POST', '/me/current-school-calendar', { body }),
      issues: () => send('GET', '/me/issues'),
      groups: () => send('GET', '/me/groups'),
      sessions: () => send('GET', '/me/sessions', { includeTenantFilter: false }),
      deleteSession: (sessionId) => send('DELETE', `/me/sessions/${encodeURIComponent(sessionId)}`, { includeTenantFilter: false }),
      preferences: () => send('GET', '/me/preferences', { includeTenantFilter: false }),
      updatePreferences: (body) => send('PATCH', '/me/preferences', { body, includeTenantFilter: false }),
    },
    tenants: systemResources.tenants,
    users: systemResources.users,
    groups: systemResources.groups,
    assets: {
      ...assets,
      retire: (assetId, options) => assets.action(assetId, 'retire', options),
      dispose: (assetId, options) => assets.action(assetId, 'dispose', options),
      markLost: (assetId, options) => assets.action(assetId, 'mark-lost', options),
      markStolen: (assetId, options) => assets.action(assetId, 'mark-stolen', options),
      assignments: (assetId, options) => send('GET', `/assets/${encodeURIComponent(assetId)}/assignments`, options),
      createAssignment: (assetId, body, options) => send('POST', `/assets/${encodeURIComponent(assetId)}/assignments`, { ...options, body }),
    },
    assetManufacturers: {
      ...createListCreateResource(send, '/asset-manufacturers'),
      update: (manufacturerId, body, options) => send('PUT', `/asset-manufacturers/${encodeURIComponent(manufacturerId)}`, { ...options, body }),
      delete: (manufacturerId, options) => send('DELETE', `/asset-manufacturers/${encodeURIComponent(manufacturerId)}`, options),
    },
    assetTypes: createListCreateResource(send, '/asset-types'),
    assetModels: {
      ...createListCreateResource(send, '/asset-models'),
      update: (modelId, body, options) => send('PUT', `/asset-models/${encodeURIComponent(modelId)}`, { ...options, body }),
    },
    assetAssignments: createListCreateResource(send, '/asset-assignments'),
    assignments: {
      ...assignments,
      close: (assignmentId, options) => assignments.action(assignmentId, 'close', options),
    },
    assetCirculations: createListCreateResource(send, '/asset-circulations'),
    assetRepairs: createListCreateResource(send, '/asset-repairs'),
    configurationItems: {
      ...configurationItems,
      relationships: (ciId, options) => send('GET', `/configuration-items/${encodeURIComponent(ciId)}/relationships`, options),
      createRelationship: (ciId, body, options) => send('POST', `/configuration-items/${encodeURIComponent(ciId)}/relationships`, { ...options, body }),
      deleteRelationship: (relationshipId, options) => send('DELETE', `/relationships/${encodeURIComponent(relationshipId)}`, options),
    },
    persons: {
      ...persons,
      currentIdentity: (personId, options) => send('GET', `/persons/${encodeURIComponent(personId)}/current-identity`, options),
      setCurrentIdentity: (personId, body, options) => send('POST', `/persons/${encodeURIComponent(personId)}/current-identity`, { ...options, body }),
      identities: (personId, options) => send('GET', `/persons/${encodeURIComponent(personId)}/identities`, options),
      createIdentity: (personId, body, options) => send('POST', `/persons/${encodeURIComponent(personId)}/identities`, { ...options, body }),
      contacts: (personId, options) => send('GET', `/persons/${encodeURIComponent(personId)}/contacts`, options),
      createContact: (personId, body, options) => send('POST', `/persons/${encodeURIComponent(personId)}/contacts`, { ...options, body }),
      orderContacts: (personId, body, options) => send('PUT', `/persons/${encodeURIComponent(personId)}/contacts/order`, { ...options, body }),
      schoolEnrollments: (personId, options) => send('GET', `/persons/${encodeURIComponent(personId)}/school-enrollments`, options),
      schoolEmployments: (personId, options) => send('GET', `/persons/${encodeURIComponent(personId)}/school-employments`, options),
      schoolEmploymentAssignments: (personId, options) => send('GET', `/persons/${encodeURIComponent(personId)}/school-employment-assignments`, options),
    },
    identities: {
      list: (options) => send('GET', '/identities', options),
      read: (identityId, options) => send('GET', `/identities/${encodeURIComponent(identityId)}`, options),
      update: (identityId, body, options) => send('PATCH', `/identities/${encodeURIComponent(identityId)}`, { ...options, body }),
      person: (personId, identityId) => ({
        read: (options) => send('GET', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}`, options),
        update: (body, options) => send('PATCH', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}`, { ...options, body }),
        delete: (options) => send('DELETE', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}`, options),
        activate: (options) => send('POST', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}/activate`, options),
        deactivate: (options) => send('POST', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}/deactivate`, options),
        archive: (options) => send('POST', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}/archive`, options),
        restore: (options) => send('POST', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}/restore`, options),
        contacts: (options) => send('GET', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}/contacts`, options),
        createContact: (body, options) => send('POST', `/persons/${encodeURIComponent(personId)}/identities/${encodeURIComponent(identityId)}/contacts`, { ...options, body }),
      }),
    },
    contacts: createReadUpdateDeleteResource(send, '/contacts'),
    projects: {
      ...projects,
      issues: (projectId, options) => send('GET', `/projects/${encodeURIComponent(projectId)}/issues`, options),
      createIssue: (projectId, body, options) => send('POST', `/projects/${encodeURIComponent(projectId)}/issues`, { ...options, body }),
      groups: (projectId, options) => send('GET', `/projects/${encodeURIComponent(projectId)}/groups`, options),
    },
    issues: {
      ...issues,
      transitions: (issueId, options) => send('GET', `/issues/${encodeURIComponent(issueId)}/transitions`, options),
      transition: (issueId, body, options) => send('POST', `/issues/${encodeURIComponent(issueId)}/transition`, { ...options, body }),
      comments: (issueId, options) => send('GET', `/issues/${encodeURIComponent(issueId)}/comments`, options),
      createComment: (issueId, body, options) => send('POST', `/issues/${encodeURIComponent(issueId)}/comments`, { ...options, body }),
      attachments: (issueId, options) => send('GET', `/issues/${encodeURIComponent(issueId)}/attachments`, options),
      createAttachment: (issueId, body, options) => send('POST', `/issues/${encodeURIComponent(issueId)}/attachments`, { ...options, body }),
      links: (issueId, options) => send('GET', `/issues/${encodeURIComponent(issueId)}/links`, options),
      createLink: (issueId, body, options) => send('POST', `/issues/${encodeURIComponent(issueId)}/links`, { ...options, body }),
      history: (issueId, options) => send('GET', `/issues/${encodeURIComponent(issueId)}/history`, options),
      activity: (issueId, options) => send('GET', `/issues/${encodeURIComponent(issueId)}/activity`, options),
      watchers: (issueId, options) => send('GET', `/issues/${encodeURIComponent(issueId)}/watchers`, options),
      addWatcher: (issueId, body, options) => send('POST', `/issues/${encodeURIComponent(issueId)}/watchers`, { ...options, body }),
      removeWatcher: (issueId, userId, options) => send('DELETE', `/issues/${encodeURIComponent(issueId)}/watchers/${encodeURIComponent(userId)}`, options),
    },
    issueTypes: createIssueCatalogResource(send, '/issue-types', 'issue_type_id'),
    issueStatuses: createIssueCatalogResource(send, '/issue-statuses', 'issue_status_id'),
    issuePriorities: createIssueCatalogResource(send, '/issue-priorities', 'issue_priority_id'),
    issueWorkflows: createIssueCatalogResource(send, '/issue-workflows', 'issue_workflow_id'),
    issueWorkflowStatuses: createIssueCatalogResource(send, '/issue-workflow-statuses', 'issue_workflow_status_id'),
    issueWorkflowTransitions: createIssueCatalogResource(send, '/issue-workflow-transitions', 'issue_workflow_transition_id'),
    issueLinkTypes: createIssueCatalogResource(send, '/issue-link-types', 'issue_link_type_id'),
    issueFields: createIssueCatalogResource(send, '/issue-fields', 'issue_field_id'),
    issueScreens: createIssueCatalogResource(send, '/issue-screens', 'issue_screen_id'),
    issueScreenFields: createIssueCatalogResource(send, '/issue-screen-fields', 'issue_screen_field_id'),
    schools: {
      ...schools,
      calendars: (schoolId, options) => send('GET', `/schools/${encodeURIComponent(schoolId)}/calendars`, options),
      createCalendar: (schoolId, body, options) => send('POST', `/schools/${encodeURIComponent(schoolId)}/calendars`, { ...options, body }),
      enrollments: (schoolId, options) => send('GET', `/schools/${encodeURIComponent(schoolId)}/enrollments`, options),
      employmentAssignments: (schoolId, options) => send('GET', `/schools/${encodeURIComponent(schoolId)}/employment-assignments`, options),
    },
    schoolYears: {
      ...schoolYears,
      makeCurrent: (schoolYearId, options) => schoolYears.action(schoolYearId, 'make-current', options),
      calendars: (schoolYearId, options) => send('GET', `/school-years/${encodeURIComponent(schoolYearId)}/calendars`, options),
      enrollments: (schoolYearId, options) => send('GET', `/school-years/${encodeURIComponent(schoolYearId)}/enrollments`, options),
    },
    schoolCalendars: {
      ...createListCreateResource(send, '/school-calendars'),
      enrollments: (calendarId, options) => send('GET', `/school-calendars/${encodeURIComponent(calendarId)}/enrollments`, options),
      createEnrollment: (calendarId, body, options) => send('POST', `/school-calendars/${encodeURIComponent(calendarId)}/enrollments`, { ...options, body }),
      employmentAssignments: (calendarId, options) => send('GET', `/school-calendars/${encodeURIComponent(calendarId)}/employment-assignments`, options),
    },
    schoolEnrollments: {
      ...createResource(send, '/school-enrollments'),
      withdraw: (id, options) => send('POST', `/school-enrollments/${encodeURIComponent(id)}/withdraw`, options),
      reenroll: (id, options) => send('POST', `/school-enrollments/${encodeURIComponent(id)}/reenroll`, options),
      graduate: (id, options) => send('POST', `/school-enrollments/${encodeURIComponent(id)}/graduate`, options),
      transfer: (id, options) => send('POST', `/school-enrollments/${encodeURIComponent(id)}/transfer`, options),
    },
    schoolEmployments: {
      ...createResource(send, '/school-employments'),
      hire: (id, options) => send('POST', `/school-employments/${encodeURIComponent(id)}/hire`, options),
      terminate: (id, options) => send('POST', `/school-employments/${encodeURIComponent(id)}/terminate`, options),
      reactivate: (id, options) => send('POST', `/school-employments/${encodeURIComponent(id)}/reactivate`, options),
      retire: (id, options) => send('POST', `/school-employments/${encodeURIComponent(id)}/retire`, options),
      assignments: (id, options) => send('GET', `/school-employments/${encodeURIComponent(id)}/assignments`, options),
      createAssignment: (id, body, options) => send('POST', `/school-employments/${encodeURIComponent(id)}/assignments`, { ...options, body }),
    },
    schoolEmploymentAssignments: {
      ...createResource(send, '/school-employment-assignments'),
      start: (id, options) => send('POST', `/school-employment-assignments/${encodeURIComponent(id)}/start`, options),
      end: (id, options) => send('POST', `/school-employment-assignments/${encodeURIComponent(id)}/end`, options),
      reactivate: (id, options) => send('POST', `/school-employment-assignments/${encodeURIComponent(id)}/reactivate`, options),
    },
    schoolGradeLevels: createResource(send, '/school-grade-levels'),
    employmentAssignmentTypes: createResource(send, '/employment-assignment-types'),
    locationTypes: createListCreateResource(send, '/location-types'),
    locations: createListCreateResource(send, '/locations'),
  }
}
