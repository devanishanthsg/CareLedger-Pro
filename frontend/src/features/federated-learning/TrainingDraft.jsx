import { useRef, useState } from 'react'
import { useDemoWorkspace } from '../../context/DemoWorkspaceContext'
import { Button, Card, Input } from '../../components/ui/Controls'
import { demoHospitals } from '../../mocks/hospitals'
import { predictionTasks } from '../prediction/tasks'
import { initialDraft, limits, method, previewRows, validateDraft } from './configuration'

export default function TrainingDraft() {
  const { study, chooseStudy } = useDemoWorkspace()
  const [settings, setDraft] = useState(initialDraft)
  const draft = { ...settings, study: study.id }
  const [checked, setChecked] = useState(false)
  const [preview, setPreview] = useState(null)
  const summary = useRef(null)
  const errors = checked ? validateDraft(draft) : {}

  function edit(key, value) {
    setPreview(null)
    if (key === 'study') return chooseStudy(value)
    setDraft(current => ({ ...current, [key]: value }))
  }

  function submit(event) {
    event.preventDefault()
    const rows = previewRows(draft)
    setChecked(true)
    setPreview(rows)
    requestAnimationFrame(() => summary.current?.focus())
  }

  function reset(event) {
    event.preventDefault()
    setChecked(false)
    setPreview(null)
    const defaults = initialDraft()
    chooseStudy(defaults.study)
    setDraft(defaults)
  }

  return <Card as="section" className="training-draft">
    <h2>Training configuration</h2>
    <p>Local preview only. Round and epoch limits are provisional demo limits.</p>
    <form noValidate onSubmit={submit} onReset={reset} autoComplete="off">
      {Object.keys(errors).length > 0 && <div className="validation" tabIndex={-1} ref={summary} role="alert">
        Check your configuration
        {Object.entries(errors).map(([key, error]) =>
          <a key={key} href={'#draft-' + key}>{key} · {error}</a>)}
      </div>}
      <label className="field">Prediction task
        <select id="draft-study" value={draft.study} onChange={e => edit('study', e.target.value)}>
          {predictionTasks.map(task => <option key={task.id} value={task.id}>{task.title}</option>)}
        </select>
      </label>
      <div className="draft-numbers">
        {Object.entries(limits).map(([key, max]) =>
          <Input key={key} id={'draft-' + key} required inputMode="numeric" type="text"
            label={(key === 'rounds' ? 'Training rounds' : 'Local epochs') + ' (1–' + max + ')'}
            value={draft[key]} onChange={e => edit(key, e.target.value)} error={errors[key]} />)}
      </div>
      <fieldset aria-describedby={errors.participants ? 'participant-error' : undefined}>
        <legend>Draft participants · choose at least two</legend>
        <div className="draft-sites">
          {demoHospitals.map((site, index) => <label key={site.id}>
            <input type="checkbox" id={index === 0 ? 'draft-participants' : undefined}
              checked={draft.participants.includes(site.id)}
              onChange={e => edit('participants', e.target.checked
                ? [...draft.participants, site.id] : draft.participants.filter(id => id !== site.id))} />
            {site.name}
          </label>)}
        </div>
        {errors.participants && <span id="participant-error" className="validation">{errors.participants}</span>}
      </fieldset>
      <p className="caption">These choices are independent of Hospital management. They do not indicate connectivity or eligibility.</p>
      <p>Aggregation · <strong>{method}</strong></p>
      <div className="actions">
        <Button type="submit">Preview configuration</Button>
        <Button type="reset" variant="outline">Reset</Button>
      </div>
    </form>
    {preview && <section className="draft-preview" ref={summary} tabIndex={-1} aria-label="Configuration preview">
      <h3>Configuration preview</h3>
      <dl>{preview.map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>
      <p>No training session has been created.</p>
    </section>}
  </Card>
}
