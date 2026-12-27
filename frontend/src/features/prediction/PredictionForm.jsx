import { useId, useState } from 'react'
import { Button, Input } from '../../components/ui/Controls'
import { EmptyState, ErrorState } from '../../components/feedback/States'
import { canSubmit, optionValue, validDefinition, validateField } from './validation'

export function PredictionField({ field, error, ...props }) {
  const id = useId()
  const common = { ...props, id, name: 'field-' + field.key, required: field.required }
  if (field.type === 'number') {
    return <Input {...common} type="number" step="any" label={field.label} error={error} />
  }
  return <div className="field">
    <label htmlFor={id}>{field.label}</label>
    <select {...common} aria-invalid={!!error} aria-describedby={error ? id + '-error' : undefined}>
      <option value="">Choose an option</option>
      {field.options.map(option => {
        const value = optionValue(option)
        return <option key={value} value={value}>{option.label ?? value}</option>
      })}
    </select>
    {error && <span id={id + '-error'} className="validation">{error}</span>}
  </div>
}

export default function PredictionForm({ fields, modelReady, onSubmit }) {
  const [errors, setErrors] = useState({})
  const ready = canSubmit(fields, modelReady, onSubmit)

  function submit(event) {
    event.preventDefault()
    if (!ready) return
    const form = event.currentTarget
    const values = {}
    const next = {}
    for (const field of fields) {
      const control = form.elements.namedItem('field-' + field.key)
      values[field.key] = control.value
      const error = control.validity.badInput ? 'Enter a number.' : validateField(field, values[field.key])
      if (error) next[field.key] = error
    }
    setErrors(next)
    const first = Object.keys(next)[0]
    if (first) form.elements.namedItem('field-' + first).focus()
    else onSubmit(values)
  }

  return <form autoComplete="off" noValidate onSubmit={submit}>
    {fields == null ? <EmptyState message="Inputs are unavailable until the study fields are approved." />
      : !validDefinition(fields) ? <ErrorState message="Invalid input definition. Select another study." />
      : fields.map(field => <PredictionField key={field.key} field={field} disabled={!ready}
          error={errors[field.key]} onChange={() => setErrors(current => ({ ...current, [field.key]: '' }))} />)}
    <Button type="submit" disabled={!ready}>Run prediction</Button>
  </form>
}
