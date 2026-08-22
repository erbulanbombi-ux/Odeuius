import { useQuery } from '@tanstack/react-query'

import { getOdeuiusConfigRecord, type ProfileScope, profileScopeKey } from '@/Odeuius'
import { queryClient, writeCache } from '@/lib/query-client'
import type { OdeuiusConfigRecord } from '@/types/Odeuius'

// One shared cache for the whole profile config record (`GET /api/config`).
// Every settings surface (MCP, model, config) reads and writes through this key
// so a save in one shows in the others, and revisiting a tab paints the cache
// instead of blanking on a fresh fetch.
//
// Distinct from session/hooks/use-Odeuius-config.ts, which is side-effecting —
// it pushes personality/cwd/voice/… into the session stores for live chat.
export const Odeuius_CONFIG_KEY = ['Odeuius-config-record'] as const

// Per-scope cache key. The base key (no suffix) is the app-wide active
// profile, unchanged for every caller that passes nothing. An explicit scope —
// the Capabilities scope selector configuring ANOTHER profile, possibly on
// another registered gateway — gets its own suffixed key so switching the
// selector refetches and never paints stale cross-profile config (the
// AGENTS.md scope-in-key rule). profileScopeKey folds a remote pin's
// connection id into the suffix, so two gateways' same-named profiles never
// share a cache row.
export const OdeuiusConfigKey = (profile?: ProfileScope) =>
  profile == null ? Odeuius_CONFIG_KEY : ([...Odeuius_CONFIG_KEY, profileScopeKey(profile)] as const)

// staleTime 0 → serve cache instantly, background-revalidate on every mount.
// `profile` scopes both the query key and the fetch; omitting it preserves the
// exact app-wide behavior (base key, `profileScoped(undefined)` fallback).
export const useOdeuiusConfigRecord = (profile?: ProfileScope) =>
  useQuery({
    queryKey: OdeuiusConfigKey(profile),
    // null/undefined both mean "no override" → fetch with undefined so
    // capabilityScoped falls back to the app-wide active profile (passing null
    // would wrongly target the primary backend).
    queryFn: () => getOdeuiusConfigRecord(profile ?? undefined),
    staleTime: 0
  })

// setOdeuiusConfigCache writes the app-wide (base-key) record. Pass a profile to
// write the suffixed per-profile cache instead — keeps the selector's optimistic
// write-through landing on the same key its query reads.
export const setOdeuiusConfigCache = writeCache<OdeuiusConfigRecord>(Odeuius_CONFIG_KEY)
export const OdeuiusConfigCacheWriter = (profile?: ProfileScope) =>
  writeCache<OdeuiusConfigRecord>(OdeuiusConfigKey(profile))

export const invalidateOdeuiusConfig = (profile?: ProfileScope) =>
  queryClient.invalidateQueries({ queryKey: OdeuiusConfigKey(profile) })
