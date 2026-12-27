import test from 'node:test'
import assert from 'node:assert/strict'
import { canPreview, routes, workspaces } from '../src/routes/routeConfig.js'
import { signedOut, demoSession, relatedPage } from '../src/routes/workflow.js'

const [admin, ...sites] = workspaces
const enter = (workspace, session = signedOut) => demoSession(session, { type: 'select', workspace })
const choose = (session, id) => demoSession(session, { type: 'study', id })
const allowed = (path, session) => routes.some(route => route.path === path && canPreview(route, session.workspace))

test('public navigation remains limited to home and demo selector', () => {
  assert.deepEqual(routes.filter(route => route.access === 'public').map(route => route.path), ['/', '/login'])
})

for (const workspace of workspaces) {
  test(workspace.label + ' dashboard destinations and contextual steps', () => {
    const common = ['/learning', '/models', '/analytics']
    const paths = workspace === admin
      ? [...common, '/admin/hospitals', '/admin/blockchain', '/admin/audit', '/admin/monitoring']
      : [...common, '/hospital/prediction']
    const shortcuts = routes.filter(route => !route.overview && canPreview(route, workspace))
    assert.deepEqual(shortcuts.map(route => route.path).sort(), paths.sort())
    const flows = workspace === admin
      ? [['/admin/hospitals', '/learning', '/models', '/admin/blockchain', '/admin/audit'],
          ['/analytics', '/admin/monitoring']]
      : [['/learning', '/models', '/hospital/prediction', '/analytics']]
    for (const flow of flows) flow.forEach((path, index) => {
      assert.equal(relatedPage(path, workspace)?.path, flow[index + 1])
    })
  })
}

test('allowlisted studies preserve identity and ignore malformed navigation input', () => {
  for (const workspace of workspaces) {
    for (const id of ['diabetes', 'heart', 'readmission']) {
      const selected = choose(enter(workspace), id)
      assert.equal(selected.study.id, id)
      assert.equal(selected.workspace, workspace)
      for (const invalid of [null, undefined, [], {}, '../heart', 'constructor', 'https://invalid.example']) {
        assert.equal(choose(selected, invalid), selected)
        assert.equal(relatedPage(invalid, workspace), undefined)
      }
    }
  }
})

test('workspace changes reset study and reject forged identities', () => {
  for (const site of sites) {
    const session = enter(site, choose(enter(admin), 'heart'))
    assert.equal(session.study.id, 'diabetes')
    assert.equal(session.workspace, site)
    assert.equal(enter({ ...admin }, session), session)
    assert.equal(relatedPage('/admin/hospitals', site), undefined)
    assert.equal(relatedPage('/hospital/prediction', admin), undefined)
  }
})

test('revisited history entries must satisfy the current session after switch and exit', () => {
  const history = ['/admin', '/models', '/admin/audit']
  const switched = enter(sites[0], enter(admin))
  assert.deepEqual(history.map(path => allowed(path, switched)), [false, true, false])
  const exited = demoSession(choose(switched, 'heart'), { type: 'exit' })
  assert.equal(exited, signedOut)
  for (const path of [...history.reverse(), '/hospital/prediction']) assert.equal(allowed(path, exited), false)
  assert.equal(choose(exited, 'heart'), signedOut)
})
