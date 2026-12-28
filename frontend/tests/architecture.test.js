import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import { dirname, join, normalize } from 'node:path'
import { fileURLToPath } from 'node:url'
import { routes, workspaces, canPreview, overview } from '../src/routes/routeConfig.js'

const root = fileURLToPath(new URL('../', import.meta.url))
const read = path => readFileSync(join(root, path), 'utf8')
const json = path => JSON.parse(read(path))

test('14 unique paths and titles agree with the documented access table', () => {
  const rows = read('docs/routes.md').split('\n').filter(line => /^\| [^|]+ \| \//.test(line))
  assert.equal(rows.length, 14)
  assert.equal(routes.length, 14)
  assert.equal(new Set(routes.map(r => r.title)).size, routes.length)
  const expected = rows.map(row => {
    const [, , path, role] = row.split('|').map(cell => cell.trim())
    const access = ['/403', '/404'].includes(path) ? 'error' :
      { Public: 'public', Administrator: 'admin', Hospital: 'hospital', Both: 'both' }[role]
    assert.ok(access, row)
    return [path, access]
  })
  assert.equal(new Set(routes.map(r => r.path.toLowerCase())).size, routes.length)
  assert.deepEqual(routes.map(r => [r.path, r.access]).sort(), expected.sort())
})

test('unselected or forged demo choices cannot preview any route', () => {
  for (const choice of [null, undefined, { role: 'admin' }, { role: 'hospital' }]) {
    assert.equal(routes.some(route => canPreview(route, choice)), false)
  }
})

test('four demo identities and exactly three site-specific shared descriptions', () => {
  assert.deepEqual(workspaces.map(w => w.label), ['Administrator', 'Hospital A', 'Hospital B', 'Hospital C'])
  const shared = routes.filter(r => r.access === 'both')
  assert.equal(shared.length, 3)
  for (const r of shared) {
    assert.ok(r.description && r.hospital)
    assert.notEqual(r.description, r.hospital)
  }
})

for (const workspace of workspaces) {
  test(workspace.label + ' navigation and overview', () => {
    const allowed = routes.filter(r => canPreview(r, workspace))
    const specific = workspace.label === 'Administrator'
      ? ['/admin', '/admin/hospitals', '/admin/blockchain', '/admin/monitoring', '/admin/audit']
      : ['/hospital', '/hospital/prediction']
    assert.deepEqual(allowed.map(r => r.path).sort(), [...specific, '/learning', '/models', '/analytics'].sort())
    assert.deepEqual(allowed.filter(r => r.overview).map(r => r.path), [specific[0]])
    assert.equal(overview(workspace), specific[0])
  })
}

test('manifest, lock root and installed versions match the approved baseline', () => {
  const manifest = json('package.json')
  const lock = json('package-lock.json').packages
  const approved = {
    dependencies: { react: '19.3.1', 'react-dom': '19.3.1', 'react-router-dom': '7.18.8' },
    devDependencies: { vite: '8.4.6', '@vitejs/plugin-react': '6.4.0' },
  }
  for (const [section, packages] of Object.entries(approved)) {
    assert.deepEqual(manifest[section], packages)
    assert.deepEqual(lock[''][section], packages)
    for (const [name, version] of Object.entries(packages)) {
      assert.equal(lock['node_modules/' + name].version, version)
      assert.equal(json('node_modules/' + name + '/package.json').version, version)
    }
  }
})

test('static local JS, JSX and CSS imports resolve without cycles or unreachable files', () => {
  const files = new Set(readdirSync(join(root, 'src'), { recursive: true })
    .filter(file => /\.(jsx?|css)$/.test(file)).map(file => normalize(file)))
  const seen = new Set()
  const stack = new Set()
  function visit(file) {
    assert.ok(!stack.has(file), 'Cycle at ' + file)
    if (seen.has(file)) return
    stack.add(file)
    const source = read(join('src', file))
    for (const [, spec] of source.matchAll(/(?:from|@?import)\s*['"](\.[^'"]+)['"]/g)) {
      const base = join(dirname(file), spec)
      const target = [base, base + '.js', base + '.jsx'].find(path => files.has(path))
      assert.ok(target, file + ' imports ' + spec)
      visit(target)
    }
    stack.delete(file)
    seen.add(file)
  }
  visit('main.jsx')
  assert.deepEqual([...files].filter(file => !seen.has(file)), [])
})
