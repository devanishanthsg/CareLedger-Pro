import test from 'node:test'
import assert from 'node:assert/strict'
import { initialDraft, validateDraft, previewRows, method } from '../src/features/federated-learning/configuration.js'
import { predictionTasks } from '../src/features/prediction/tasks.js'

test('local defaults and reset are independent of previous edits', () => {
  const draft = initialDraft()
  draft.participants.pop()
  draft.rounds = '10'
  assert.deepEqual(initialDraft(), {
    study: 'diabetes', rounds: '5', epochs: '1', participants: ['DEMO-A', 'DEMO-B', 'DEMO-C'],
  })
})

for (const [key, max] of [['rounds', 20], ['epochs', 5]]) {
  test(key + ' only accepts whole numbers in the demo range', () => {
    for (const value of ['', ' ', 'abc', '-1', '0', '1.5', '1e1', String(max + 1), null]) {
      const draft = { ...initialDraft(), [key]: value }
      assert.ok(validateDraft(draft)[key])
      assert.equal(previewRows(draft), null)
    }
    for (const value of ['1', String(max)]) {
      assert.deepEqual(validateDraft({ ...initialDraft(), [key]: value }), {})
    }
  })
}

test('requires at least two distinct known hospitals', () => {
  const [a, b] = initialDraft().participants
  for (const participants of [[], [a], [a, a], [a, 'unknown'], null]) {
    assert.equal(previewRows({ ...initialDraft(), participants }), null)
  }
  const preview = Object.fromEntries(previewRows({ ...initialDraft(), participants: [a, b] }))
  assert.equal(preview.Participants, 'Hospital A, Hospital B')
  assert.equal(preview.Aggregation, 'Sample-weighted FedAvg')
})

test('all three study choices produce matching previews and unknown choices fail', () => {
  assert.equal(predictionTasks.length, 3)
  for (const task of predictionTasks) {
    const rows = Object.fromEntries(previewRows({ ...initialDraft(), study: task.id }))
    assert.equal(rows.Study, task.title)
    assert.equal(rows.Aggregation, method)
    assert.equal(rows['Training rounds'], 5)
    assert.equal(rows['Local epochs'], 1)
  }
  assert.equal(previewRows({ ...initialDraft(), study: 'unknown' }), null)
})
