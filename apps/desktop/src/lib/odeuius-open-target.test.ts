import { describe, expect, it } from 'vitest'

import {
  normalizeOdeuiusOpenString,
  pathFromOdeuiusDeepLink,
  pathFromOpenDeepLink,
  resolveOdeuiusOpenPath
} from './Odeuius-open-target'

describe('normalizeOdeuiusOpenString', () => {
  it('accepts hash-router paths and strips a leading hash', () => {
    expect(normalizeOdeuiusOpenString('/index-network/intent/1')).toBe('/index-network/intent/1')
    expect(normalizeOdeuiusOpenString('#/index-network/intent/1')).toBe('/index-network/intent/1')
  })

  it('maps plugin-scoped Odeuius:// deep links to the same path', () => {
    expect(normalizeOdeuiusOpenString('Odeuius://index-network/intent/1')).toBe('/index-network/intent/1')
    expect(normalizeOdeuiusOpenString('Odeuius://index-network/intent/1?focus=true')).toBe(
      '/index-network/intent/1?focus=true'
    )
  })

  it('maps Odeuius://open/… deep links by stripping the open host', () => {
    expect(normalizeOdeuiusOpenString('Odeuius://open/index-network/intent/1')).toBe('/index-network/intent/1')
    expect(normalizeOdeuiusOpenString('Odeuius://open/settings/plugins')).toBe('/settings/plugins')
  })

  it('rejects reserved Odeuius kinds and unsafe paths', () => {
    expect(normalizeOdeuiusOpenString('Odeuius://blueprint/morning-brief')).toBeNull()
    expect(normalizeOdeuiusOpenString('Odeuius://plugin/install')).toBeNull()
    expect(normalizeOdeuiusOpenString('https://example.com/x')).toBeNull()
    expect(normalizeOdeuiusOpenString('/../etc/passwd')).toBeNull()
    expect(normalizeOdeuiusOpenString('index-network')).toBeNull()
  })
})

describe('resolveOdeuiusOpenPath', () => {
  it('merges structured path + params', () => {
    expect(resolveOdeuiusOpenPath({ path: '/index-network/intent/1', params: { focus: 'true' } })).toBe(
      '/index-network/intent/1?focus=true'
    )
  })

  it('resolves href the same as a bare string', () => {
    expect(resolveOdeuiusOpenPath({ href: 'Odeuius://index-network/intent/1' })).toBe('/index-network/intent/1')
  })
})

describe('pathFromOdeuiusDeepLink', () => {
  it('builds the navigate path from a plugin-scoped deep-link payload', () => {
    expect(pathFromOdeuiusDeepLink('index-network', 'intent/1')).toBe('/index-network/intent/1')
  })

  it('builds the navigate path from Odeuius://open/… payloads', () => {
    expect(pathFromOpenDeepLink('index-network/intent/1')).toBe('/index-network/intent/1')
    expect(pathFromOdeuiusDeepLink('open', 'agent/42')).toBe('/agent/42')
  })

  it('ignores reserved kinds', () => {
    expect(pathFromOdeuiusDeepLink('blueprint', 'morning-brief')).toBeNull()
    expect(pathFromOdeuiusDeepLink('plugin', 'install')).toBeNull()
  })
})
