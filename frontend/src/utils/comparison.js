import { isRecord, named, validateMeasurement } from './measurements.js'

const reasons = {
  aligned: 'Supplied metadata supports a direct display comparison under the declared design.',
  design: 'Declare the experimental variable and seed design.',
  arms: 'At least two experiment arms are required.',
  provenance: 'Required experiment metadata is absent or malformed.',
  seeds: 'Supply one seed per run or distinct seeds and a summary method per aggregate.',
  measurement: 'A defined, valid measurement is required for each arm.',
  task: 'Research tasks differ.',
  dataset: 'Dataset versions differ.',
  population: 'Evaluation population or split differs.',
  protocol: 'Evaluation protocols differ.',
  configuration: 'Controlled experiment settings differ.',
  trainingData: 'Training populations differ without a documented local subset relationship.',
  definition: 'Metric, units, calculation, class conventions or uncertainty methods differ.',
  unmatched: 'The comparison requires the same seeds and aggregation rule.',
  method: 'Training methods differ outside the declared variable.',
  partition: 'Partition conditions differ outside the declared variable.',
  round: 'Round comparisons require one federated experiment and distinct checkpoints.',
  model: 'Model lineages differ.',
  contrast: 'The declared variable must have distinct levels.',
}

function result(status, code, field) {
  return { status, code, explanation: reasons[code], ...(field ? { field } : {}) }
}
const insufficient = (code, field) => result('insufficient-evidence', code, field)
const conflict = code => result('incompatible', code)
const seed = value => Number.isSafeInteger(value) && value >= 0
const fields = ['task', 'experiment', 'model', 'lineage', 'dataset', 'population',
  'protocol', 'configuration', 'trainingData', 'method', 'partition']

export function validateProvenance(run) {
  if (!isRecord(run)) return insufficient('provenance')
  for (const key of fields) {
    if (!named(run[key])) return insufficient('provenance', key)
  }
  if (!['Local-only', 'Centralized', 'Federated'].includes(run.method)) return insufficient('provenance', 'method')
  const partitions = run.method === 'Federated' ? ['IID', 'Non-IID'] : ['IID', 'Non-IID', 'Not applicable']
  if (!partitions.includes(run.partition)) return insufficient('provenance', 'partition')
  if (run.partition !== 'Not applicable' && !named(run.partitionRecipe)) return insufficient('provenance', 'partitionRecipe')
  if (run.round !== undefined && (!seed(run.round) || run.method !== 'Federated')) return insufficient('round')
  if (run.seeds !== undefined) {
    if (run.seed !== undefined || !named(run.summary) || !Array.isArray(run.seeds) ||
        run.seeds.length < 2 || !Array.from(run.seeds).every(seed) ||
        new Set(run.seeds).size !== run.seeds.length) return insufficient('seeds')
  } else if (!seed(run.seed) || run.summary !== undefined) return insufficient('seeds')
  if (!isRecord(run.measurement) || !named(run.measurement.calculation)) return insufficient('provenance', 'calculation')
  const reading = validateMeasurement(run.measurement)
  if (reading.code === 'definition') return insufficient('provenance', 'definition')
  return { status: 'valid', code: 'complete', explanation: 'Required provenance is present.' }
}

function seedKey(run) {
  return run.seeds ? [...run.seeds].sort((a, b) => a - b).join(',') : String(run.seed)
}

function compareTrainingData(runs) {
  const reference = runs.find(run => run.method !== 'Local-only') ?? runs[0]
  for (const run of runs) {
    if (run.trainingData === reference.trainingData) continue
    if (run.method !== 'Local-only') return conflict('trainingData')
    if (!named(run.subsetOf)) return insufficient('trainingData', 'subsetOf')
    if (run.subsetOf !== reference.trainingData) return conflict('trainingData')
  }
}

// One factor at a time. IDs are references to documented protocols, never proof.
export function compareExperiments(runs, design) {
  if (!isRecord(design) || !['method', 'partition', 'round', 'model'].includes(design.variable) ||
      !['individual', 'matched', 'aggregate'].includes(design.seedMode)) return insufficient('design')
  if (!Array.isArray(runs) || runs.length < 2) return insufficient('arms')
  const { variable, seedMode } = design
  for (const run of runs) {
    const check = validateProvenance(run)
    if (check.status !== 'valid') return check
    const reading = validateMeasurement(run.measurement)
    if (reading.status !== 'valid') return insufficient('measurement', reading.code)
    if ((seedMode === 'aggregate') !== Boolean(run.seeds)) return insufficient('seeds')
  }
  const first = runs[0]
  const same = key => runs.every(run => run[key] === first[key])
  for (const key of ['task', 'dataset', 'population', 'protocol', 'configuration']) {
    if (!same(key)) return conflict(key)
  }
  if (!same('lineage')) return conflict('model')
  const metric = first.measurement
  const definition = ['metric', 'calculation', 'average', 'positiveClass', 'classSet', 'cpuBasis']
  for (const { measurement } of runs) {
    if (definition.some(key => measurement[key] !== metric[key]) ||
        measurement.bounds?.method !== metric.bounds?.method ||
        measurement.bounds?.level !== metric.bounds?.level) return conflict('definition')
  }
  if (seedMode === 'individual' && !same('seed')) return insufficient('unmatched')
  if (seedMode !== 'individual' &&
      (!same('summary') || runs.some(run => seedKey(run) !== seedKey(first)))) return conflict('unmatched')
  if (variable !== 'method' && !same('method')) return conflict('method')
  if (variable === 'method') {
    const issue = compareTrainingData(runs)
    if (issue) return issue
  } else if (!same('trainingData')) return conflict('trainingData')

  if (variable === 'partition') {
    if (runs.some(run => run.partition === 'Not applicable')) return conflict('partition')
    if (same('partitionRecipe')) return conflict('partition')
  } else {
    const applicable = runs.filter(run => run.partition !== 'Not applicable')
    if (variable !== 'method' && !same('partition')) return conflict('partition')
    if (applicable.some(run => run.partition !== applicable[0].partition ||
        run.partitionRecipe !== applicable[0].partitionRecipe)) return conflict('partition')
  }
  if (variable === 'round') {
    if (runs.some(run => run.round === undefined)) return insufficient('round')
    if (!same('experiment') || first.method !== 'Federated') return conflict('round')
  } else if (!same('round')) return conflict('round')
  if (new Set(runs.map(run => run[variable])).size !== runs.length) return conflict('contrast')
  return result('compatible', 'aligned')
}
