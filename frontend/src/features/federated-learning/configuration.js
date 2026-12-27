import { demoHospitals } from '../../mocks/hospitals.js'
import { predictionTasks } from '../prediction/tasks.js'

// Presentation limits for the local exercise only.
export const limits = { rounds: 20, epochs: 5 }
export const method = 'Sample-weighted FedAvg'

export function initialDraft() {
  return {
    study: predictionTasks[0].id, rounds: '5', epochs: '1',
    participants: demoHospitals.map(site => site.id),
  }
}

export function validateDraft(draft) {
  const errors = {}
  if (!predictionTasks.some(task => task.id === draft.study)) errors.study = 'Choose a listed study.'
  for (const [key, max] of Object.entries(limits)) {
    const raw = draft[key]
    if (typeof raw !== 'string' || !/^\d+$/.test(raw) || Number(raw) < 1 || Number(raw) > max) {
      errors[key] = 'Enter a whole number from 1 to ' + max + '.'
    }
  }
  const ids = draft.participants
  if (!Array.isArray(ids) || ids.length < 2 || new Set(ids).size !== ids.length ||
      !ids.every(id => demoHospitals.some(site => site.id === id))) {
    errors.participants = 'Select at least two different hospitals.'
  }
  return errors
}

export function previewRows(draft) {
  if (Object.keys(validateDraft(draft)).length) return null
  return [
    ['Study', predictionTasks.find(task => task.id === draft.study).title],
    ['Training rounds', Number(draft.rounds)],
    ['Local epochs', Number(draft.epochs)],
    ['Participants', demoHospitals.filter(site => draft.participants.includes(site.id)).map(site => site.name).join(', ')],
    ['Aggregation', method],
  ]
}
