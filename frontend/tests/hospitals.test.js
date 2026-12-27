import test from 'node:test'
import assert from 'node:assert/strict'
import { demoHospitals as sites } from '../src/mocks/hospitals.js'
import { filterHospitals, participationCounts, toggleParticipation } from '../src/features/hospitals/directory.js'

test('three distinct demo sites with derived totals', () => {
  assert.deepEqual(sites.map(site => site.name), ['Hospital A', 'Hospital B', 'Hospital C'])
  assert.equal(new Set(sites.map(site => site.id)).size, 3)
  assert.deepEqual(participationCounts(sites), { planned: 3, enabled: 2, disabled: 1 })
})

test('search trims and ignores case across names and demo IDs', () => {
  assert.deepEqual(filterHospitals(sites, ' hoSPital B ', 'all'), [sites[1]])
  assert.deepEqual(filterHospitals(sites, 'demo-c', 'all'), [sites[2]])
  assert.deepEqual(filterHospitals(sites, 'unknown', 'all'), [])
})

test('filters intersect with search', () => {
  assert.deepEqual(filterHospitals(sites, '', 'enabled'), sites.slice(0, 2))
  assert.deepEqual(filterHospitals(sites, 'hospital', 'disabled'), [sites[2]])
  assert.deepEqual(filterHospitals(sites, 'demo-a', 'disabled'), [])
})

test('participation changes are isolated, reversible and leave reset values intact', () => {
  const next = toggleParticipation(sites, 'DEMO-C')
  assert.equal(next[0], sites[0])
  assert.equal(next[1], sites[1])
  assert.equal(participationCounts(next).enabled, 3)
  assert.equal(sites[2].enabled, false)
  assert.deepEqual(toggleParticipation(next, 'DEMO-C'), sites)
  assert.deepEqual(toggleParticipation(sites, 'unknown'), sites)
})
