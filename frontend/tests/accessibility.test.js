import test, { after } from 'node:test'
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

const vite = await createServer({
  configFile: false, server: { middlewareMode: true, hmr: false, ws: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { Input, Button, StatCard } = await vite.ssrLoadModule('/src/components/ui/Controls.jsx')
const { LoadingState, ErrorState, EmptyState } = await vite.ssrLoadModule('/src/components/feedback/States.jsx')
const { SimulationBanner, ResearchDisclaimer } = await vite.ssrLoadModule('/src/components/common/Site.jsx')
const render = (component, props) => renderToStaticMarkup(createElement(component, props))

test('input names and help remain linked to validation feedback', () => {
  const html = render(Input, { id: 'rounds', label: 'Rounds', hint: 'Whole number',
    'aria-describedby': 'context', error: 'Required' })
  assert.match(html, /for="rounds">Rounds/)
  assert.match(html, /aria-invalid="true"/)
  assert.match(html, /aria-describedby="context rounds-hint rounds-error"/)
  for (const id of ['rounds', 'rounds-hint', 'rounds-error']) assert.ok(html.includes('id="' + id + '"'))
})

test('disabled actions cannot become links or clickable controls', () => {
  const html = render(Button, { disabled: true, href: '/models', children: 'Download artifact' })
  assert.match(html, /<button [^>]*disabled[^>]*>Download artifact/)
  assert.doesNotMatch(html, /href=/)
})

test('shared status and alert roles convey feedback without icons or color', () => {
  for (const component of [LoadingState, EmptyState, SimulationBanner]) {
    assert.match(render(component), /role="status"/)
  }
  assert.match(render(ErrorState), /role="alert"/)
  assert.match(render(SimulationBanner), /Simulation Mode/)
  assert.match(render(ResearchDisclaimer), /Research only/)
})

test('metric definitions keep missing readings distinct from zero', () => {
  assert.match(render(StatCard, { label: 'Count', value: 0 }), /<dt>Count<\/dt><dd>0<\/dd>/)
  assert.match(render(StatCard, { label: 'Count' }), /<dd>Unavailable<\/dd>/)
})
