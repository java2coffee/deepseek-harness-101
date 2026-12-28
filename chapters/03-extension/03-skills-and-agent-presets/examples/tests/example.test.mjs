import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

const read = (relative) => readFileSync(new URL(`../${relative}`, import.meta.url), 'utf8')

test('project skill has required frontmatter and a level-one heading', () => {
  const skill = read('release-notes-workspace/.dsh/skills/release-note-helper/SKILL.md')
  assert.match(skill, /^---\nname: release-note-helper\ndescription: /)
  assert.match(skill, /\n# Release note helper\n/)
  assert.equal((skill.match(/^# /gm) ?? []).length, 1)
})

test('lower-priority duplicate uses the same skill name from .agents', () => {
  const shadow = read('release-notes-workspace/.agents/skills/shadowed-example/SKILL.md')
  assert.match(shadow, /\nname: release-note-helper\n/)
})

test('user-only demo skill hides itself from model invocation', () => {
  const userOnly = read('release-notes-workspace/.dsh/skills/demo-user-only.md')
  assert.match(userOnly, /\ndisable-model-invocation: true\n/)
  assert.match(userOnly, /\nuser-invocable: true\n/)
})

test('preset overlay inserts a declaration instead of overriding an existing id', () => {
  const preset = read('presets/release-notes.patch.yml')
  assert.match(preset, /- insert:\n {4}- id: preset-release-notes\n/)
  assert.match(preset, /name: '@deepseek-ai\/dsh-agent-preset'/)
  assert.match(preset, /id: release\n/)
  assert.match(preset, /name: Release Notes\n/)
  assert.match(preset, /plugins: \[\]\n/)
})
