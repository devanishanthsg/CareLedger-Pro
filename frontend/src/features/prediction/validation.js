// Local UI definitions only. No transport format or clinical rules.
export function optionValue(option) {
  return typeof option === 'string' ? option : option?.value
}

export function validDefinition(fields) {
  if (!Array.isArray(fields) || !fields.length) return false
  const keys = new Set()
  for (const field of fields) {
    if (!field || typeof field !== 'object' || Array.isArray(field)) return false
    const { key, label, type, options, required } = field
    if (typeof key !== 'string' || !/^[a-zA-Z][\w-]*$/.test(key) ||
        key in Object.prototype || keys.has(key)) return false
    keys.add(key)
    if (typeof label !== 'string' || !label.trim()) return false
    if (required !== undefined && typeof required !== 'boolean') return false
    if (type === 'number' && options === undefined) continue
    if (type !== 'select' || !Array.isArray(options) || !options.length) return false
    const values = new Set()
    for (const option of options) {
      const value = optionValue(option)
      if (typeof value !== 'string' || !value.trim() || values.has(value)) return false
      if (typeof option !== 'string' && (Array.isArray(option) ||
          typeof option.label !== 'string' || !option.label.trim())) return false
      values.add(value)
    }
  }
  return true
}

export function validateField(field, value) {
  if (value == null || (typeof value === 'string' && !value.trim())) {
    return field.required ? 'This field is required.' : ''
  }
  if (field.type === 'select') {
    return field.options.some(option => optionValue(option) === value) ? '' : 'Choose a listed option.'
  }
  const numeric = typeof value === 'number' || (typeof value === 'string' &&
    /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(value.trim()))
  return numeric && Number.isFinite(Number(value)) ? '' : 'Enter a finite number.'
}

export function canSubmit(fields, modelReady, onSubmit) {
  return validDefinition(fields) && modelReady === true && typeof onSubmit === 'function'
}
