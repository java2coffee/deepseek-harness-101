import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

const root = new URL('../', import.meta.url)
const source = readFileSync(new URL('src/greet-tool.ts', root), 'utf8')

test('plugin declares the tools dependency and a Config schema', () => {
  assert.match(source, /export const inject = \['tools'\]/)
  assert.match(source, /export const Config: Schema<Config>/)
  assert.match(source, /greeting: Schema\.string\(\)\.default\('Hello'\)/)
})

test('tool definition declares required name and output rendering', () => {
  assert.match(source, /defineTool\(\{/)
  assert.match(source, /name: 'greet'/)
  assert.match(source, /required: true/)
  assert.match(source, /render: \(_args, value\) => \[\{ type: 'text', text: value \}\]/)
})
