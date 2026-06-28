export function formatFieldName(value) {
  return String(value)
    .replace(/_/g, ' ')
    .replace(/^\w/, (letter) => letter.toUpperCase())
}

export function formatDate(value) {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

export function formatErrorDetail(detail) {
  if (!Array.isArray(detail)) {
    return detail
  }

  return detail
    .map((item) => {
      const field = Array.isArray(item.loc) ? item.loc.at(-1) : null
      return field ? `${formatFieldName(field)}: ${item.msg}` : item.msg
    })
    .join(' ')
}

export function field(label, value) {
  return { label, value: value ?? '-' }
}

export function dateField(label, value) {
  return field(label, value ? formatDate(value) : '-')
}
