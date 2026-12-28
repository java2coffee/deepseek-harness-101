import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

const root = new URL('../', import.meta.url)
const pkg = JSON.parse(readFileSync(new URL('package.json', root), 'utf8'))
const patch = readFileSync(new URL('cordis.patch.yml', root), 'utf8')

test('declares a bundle patch and a DSH engine range', () => {
  assert.equal(pkg.dsh.bundle.patch, './cordis.patch.yml')
  assert.equal(pkg.engines.dsh, '>=0.4.0-rc.1 <0.5.0')
})

test('patch inserts a row that resolves to this package name', () => {
  assert.match(patch, /-\s*insert:/)
  assert.match(patch, new RegExp(`name: ${pkg.name}$`, 'm'))
})

test('plugin entry exports apply', async () => {
  const mod = await import(new URL('index.js', root))
  assert.equal(mod.name, 'dsh-chapter301-hello')
  assert.equal(typeof mod.apply, 'function')
})
