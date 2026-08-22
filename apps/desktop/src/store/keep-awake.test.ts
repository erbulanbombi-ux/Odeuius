import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { storedBoolean } from '@/lib/storage'

import { $keepAwake, setKeepAwake } from './keep-awake'

const KEY = 'Odeuius.desktop.keepAwake.v1'
const desktopWindow = window as unknown as { OdeuiusDesktop?: Window['OdeuiusDesktop'] }
const initialOdeuiusDesktop = desktopWindow.OdeuiusDesktop
const setKeepAwakeBridge = vi.fn()

beforeEach(() => {
  desktopWindow.OdeuiusDesktop = { setKeepAwake: setKeepAwakeBridge } as unknown as Window['OdeuiusDesktop']
  setKeepAwake(false)
  setKeepAwakeBridge.mockClear()
})

afterEach(() => {
  desktopWindow.OdeuiusDesktop = initialOdeuiusDesktop
})

describe('keep-awake store', () => {
  it('persists the pref and mirrors it to the main process', () => {
    setKeepAwake(true)
    expect($keepAwake.get()).toBe(true)
    expect(storedBoolean(KEY, false)).toBe(true)
    expect(setKeepAwakeBridge).toHaveBeenLastCalledWith(true)

    setKeepAwake(false)
    expect(storedBoolean(KEY, true)).toBe(false)
    expect(setKeepAwakeBridge).toHaveBeenLastCalledWith(false)
  })
})
