import { contextBridge, ipcRenderer, webFrame, webUtils } from 'electron'

// Which translucency the OS can back. Asked synchronously because the renderer
// needs it before its first paint, and answered by main because deciding it
// needs `os.release()` — a sandboxed preload may only require electron, events,
// timers and url, so importing node:os here throws before contextBridge runs
// and takes the ENTIRE bridge down with it (window.OdeuiusDesktop undefined =>
// "Desktop IPC bridge is unavailable"). No reply means no glass, which degrades
// to an ordinary opaque window rather than a page thinned over nothing.
const translucencySupport = ipcRenderer.sendSync('Odeuius:translucency:support')

contextBridge.exposeInMainWorld('OdeuiusDesktop', {
  glassSupported: translucencySupport?.glass === true,
  translucencySupported: translucencySupport?.translucency === true,
  getConnection: profile => ipcRenderer.invoke('Odeuius:connection', profile),
  // Registry-scoped backend resolution: { connectionId, profile } → descriptor.
  getConnectionFor: payload => ipcRenderer.invoke('Odeuius:connection:for', payload),
  getProfileRoutes: profiles => ipcRenderer.invoke('Odeuius:plugin-profile-routes', profiles),
  revalidateConnection: () => ipcRenderer.invoke('Odeuius:connection:revalidate'),
  touchBackend: profile => ipcRenderer.invoke('Odeuius:backend:touch', profile),
  getGatewayWsUrl: profile => ipcRenderer.invoke('Odeuius:gateway:ws-url', profile),
  // Registry-scoped fresh WS URL: { connectionId, profile } → result shape of
  // getGatewayWsUrl, minted against that connection's backend.
  getGatewayWsUrlFor: payload => ipcRenderer.invoke('Odeuius:gateway:ws-url-for', payload),
  // Union agent roster across every registered connection.
  getAgentRoster: () => ipcRenderer.invoke('Odeuius:agents:roster'),
  openSessionWindow: (sessionId, opts) => ipcRenderer.invoke('Odeuius:window:openSession', sessionId, opts),
  openSessionInTerminal: (sessionId, opts) => ipcRenderer.invoke('Odeuius:window:openInTerminal', sessionId, opts),
  openWindow: () => ipcRenderer.invoke('Odeuius:window:openInstance'),
  claimAmbientCue: key => ipcRenderer.invoke('Odeuius:ambient:claim', key),
  wakeIndicator: {
    getState: () => ipcRenderer.invoke('Odeuius:wake-indicator:get'),
    setState: state => ipcRenderer.send('Odeuius:wake-indicator:set', state),
    onState: callback => {
      const listener = (_event, state) => callback(state)
      ipcRenderer.on('Odeuius:wake-indicator:state', listener)

      return () => ipcRenderer.removeListener('Odeuius:wake-indicator:state', listener)
    }
  },
  petOverlay: {
    // Main renderer → main process: window lifecycle + drag. `request` is
    // `{ bounds, screen }`; resolves with the screen bounds it actually used.
    open: request => ipcRenderer.invoke('Odeuius:pet-overlay:open', request),
    close: () => ipcRenderer.invoke('Odeuius:pet-overlay:close'),
    setBounds: bounds => ipcRenderer.send('Odeuius:pet-overlay:set-bounds', bounds),
    setIgnoreMouse: ignore => ipcRenderer.send('Odeuius:pet-overlay:ignore-mouse', ignore),
    // Flip the overlay focusable (and focus it) while the composer needs keys.
    setFocusable: focusable => ipcRenderer.send('Odeuius:pet-overlay:set-focusable', focusable),
    // Main renderer → overlay (forwarded by main): push the latest pet state.
    pushState: payload => ipcRenderer.send('Odeuius:pet-overlay:state', payload),
    // Overlay → main renderer (forwarded by main): pop back in / composer submit.
    control: payload => ipcRenderer.send('Odeuius:pet-overlay:control', payload),
    // Overlay subscribes to state pushes.
    onState: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('Odeuius:pet-overlay:state', listener)

      return () => ipcRenderer.removeListener('Odeuius:pet-overlay:state', listener)
    },
    // Main renderer subscribes to overlay control messages.
    onControl: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('Odeuius:pet-overlay:control', listener)

      return () => ipcRenderer.removeListener('Odeuius:pet-overlay:control', listener)
    }
  },
  // HUD mode: the chrome-free floating chat. A full app renderer (own gateway)
  // sized as a floating bar, so it mounts the real composer. Main owns the
  // window; `onChanged` keeps every window's toggle truthful.
  hud: {
    open: request => ipcRenderer.invoke('Odeuius:hud:open', request),
    close: () => ipcRenderer.invoke('Odeuius:hud:close'),
    setIgnoreMouse: ignore => ipcRenderer.send('Odeuius:hud:ignore-mouse', ignore),
    moveBy: delta => ipcRenderer.send('Odeuius:hud:move-by', delta),
    setBounds: bounds => ipcRenderer.send('Odeuius:hud:set-bounds', bounds),
    // Whether the band covers the window below the bar. Main pairs it with the
    // user's translucency setting to decide the native frost (macOS vibrancy /
    // Windows 11 DWM backdrop) — see hudFrostFor.
    setFrost: showing => ipcRenderer.invoke('Odeuius:hud:frost', showing),
    // The HUD tells main which session it is on; main hands that back to the
    // app window when the HUD closes, so the app can re-home onto it.
    setSession: sessionId => ipcRenderer.send('Odeuius:hud:session', sessionId),
    onGoto: callback => {
      const listener = (_event, sessionId) => callback(sessionId)
      ipcRenderer.on('Odeuius:hud:goto', listener)

      return () => ipcRenderer.removeListener('Odeuius:hud:goto', listener)
    },
    onChanged: callback => {
      const listener = (_event, state) => callback(state)
      ipcRenderer.on('Odeuius:hud:changed', listener)

      return () => ipcRenderer.removeListener('Odeuius:hud:changed', listener)
    },
    // Linux only, and silent elsewhere: where the cursor is, in page
    // coordinates, or null when it has left the window. Stands in for the
    // mousemove that `setIgnoreMouseEvents(true, { forward: true })` delivers on
    // macOS and Windows but not here.
    onCursor: callback => {
      const listener = (_event, point) => callback(point)
      ipcRenderer.on('Odeuius:hud:cursor', listener)

      return () => ipcRenderer.removeListener('Odeuius:hud:cursor', listener)
    }
  },
  // Quick Entry: the global-hotkey mini composer window. Main owns the OS
  // shortcut + the persisted preference; the quick window only captures text
  // and hands it back, and the primary renderer submits it through the normal
  // prompt path.
  quickEntry: {
    getSettings: () => ipcRenderer.invoke('Odeuius:quick-entry:settings:get'),
    setSettings: patch => ipcRenderer.invoke('Odeuius:quick-entry:settings:set', patch),
    submit: payload => ipcRenderer.send('Odeuius:quick-entry:submit', payload),
    dismiss: () => ipcRenderer.send('Odeuius:quick-entry:dismiss'),
    // Primary renderer → main → quick window: gateway connection state + the
    // recent-session options the target picker offers. Main caches the latest
    // payload so a freshly spawned quick window starts from truth.
    pushState: payload => ipcRenderer.send('Odeuius:quick-entry:state', payload),
    // Quick window subscribes to those pushes.
    onState: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('Odeuius:quick-entry:state', listener)

      return () => ipcRenderer.removeListener('Odeuius:quick-entry:state', listener)
    },
    // Main → primary renderer: a submit captured by the quick window.
    onSubmit: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('Odeuius:quick-entry:submit', listener)

      return () => ipcRenderer.removeListener('Odeuius:quick-entry:submit', listener)
    },
    // Main → quick window: you were just summoned (reset draft + refocus).
    onShown: callback => {
      const listener = () => callback()
      ipcRenderer.on('Odeuius:quick-entry:shown', listener)

      return () => ipcRenderer.removeListener('Odeuius:quick-entry:shown', listener)
    }
  },
  getBootProgress: () => ipcRenderer.invoke('Odeuius:boot-progress:get'),
  getConnectionConfig: profile => ipcRenderer.invoke('Odeuius:connection-config:get', profile),
  saveConnectionConfig: payload => ipcRenderer.invoke('Odeuius:connection-config:save', payload),
  applyConnectionConfig: payload => ipcRenderer.invoke('Odeuius:connection-config:apply', payload),
  testConnectionConfig: payload => ipcRenderer.invoke('Odeuius:connection-config:test', payload),
  // v2 multi-connection registry: named agent sources (local / remote / cloud / ssh).
  connections: {
    list: () => ipcRenderer.invoke('Odeuius:connections:list'),
    save: payload => ipcRenderer.invoke('Odeuius:connections:save', payload),
    remove: id => ipcRenderer.invoke('Odeuius:connections:remove', id),
    setPrimary: id => ipcRenderer.invoke('Odeuius:connections:set-primary', id),
    setLaunchMode: mode => ipcRenderer.invoke('Odeuius:connections:set-launch-mode', mode),
    setLastUsed: id => ipcRenderer.invoke('Odeuius:connections:set-last-used', id),
    test: id => ipcRenderer.invoke('Odeuius:connections:test', id),
    // Fan out `Odeuius update` to every eligible registered connection.
    // Optional excludeIds skips rows the caller updates through another path.
    updateAll: options => ipcRenderer.invoke('Odeuius:connections:update-all', options),
    // Registry lifecycle push (main → renderer): a connection was removed or
    // materially edited, so secondaries scoped to it must be disposed (and,
    // for edits, re-dialed at the new target).
    onChanged: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('Odeuius:connections:changed', listener)

      return () => ipcRenderer.removeListener('Odeuius:connections:changed', listener)
    }
  },
  sshConfigHosts: () => ipcRenderer.invoke('Odeuius:ssh-config:hosts'),
  sshResolveHost: host => ipcRenderer.invoke('Odeuius:ssh-config:resolve', host),
  probeConnectionConfig: remoteUrl => ipcRenderer.invoke('Odeuius:connection-config:probe', remoteUrl),
  oauthLoginConnectionConfig: remoteUrl => ipcRenderer.invoke('Odeuius:connection-config:oauth-login', remoteUrl),
  oauthLogoutConnectionConfig: remoteUrl => ipcRenderer.invoke('Odeuius:connection-config:oauth-logout', remoteUrl),
  // Odeuius Cloud: one portal login powers discovery + silent per-agent sign-in
  // (cloud-auto-discovery Phase 3).
  cloud: {
    status: () => ipcRenderer.invoke('Odeuius:cloud:status'),
    login: () => ipcRenderer.invoke('Odeuius:cloud:login'),
    logout: () => ipcRenderer.invoke('Odeuius:cloud:logout'),
    discover: org => ipcRenderer.invoke('Odeuius:cloud:discover', org),
    agentSignIn: dashboardUrl => ipcRenderer.invoke('Odeuius:cloud:agent-sign-in', dashboardUrl)
  },
  profile: {
    get: () => ipcRenderer.invoke('Odeuius:profile:get'),
    set: name => ipcRenderer.invoke('Odeuius:profile:set', name)
  },
  api: request => ipcRenderer.invoke('Odeuius:api', request),
  notify: payload => ipcRenderer.invoke('Odeuius:notify', payload),
  requestMicrophoneAccess: () => ipcRenderer.invoke('Odeuius:requestMicrophoneAccess'),
  readWindowBelow: () => ipcRenderer.invoke('Odeuius:window:readBelow'),
  readFileDataUrl: filePath => ipcRenderer.invoke('Odeuius:readFileDataUrl', filePath),
  readFileDataUrlForAttach: filePath => ipcRenderer.invoke('Odeuius:readFileDataUrlForAttach', filePath),
  dataUrlReadMax: {
    get: () => ipcRenderer.invoke('Odeuius:data-url-read-max:get'),
    set: maxMb => ipcRenderer.invoke('Odeuius:data-url-read-max:set', maxMb)
  },
  readFileText: filePath => ipcRenderer.invoke('Odeuius:readFileText', filePath),
  selectPaths: options => ipcRenderer.invoke('Odeuius:selectPaths', options),
  selectSavePath: options => ipcRenderer.invoke('Odeuius:selectSavePath', options),
  writeClipboard: text => ipcRenderer.invoke('Odeuius:writeClipboard', text),
  readClipboard: () => ipcRenderer.invoke('Odeuius:readClipboard'),
  saveGatewayFile: payload => ipcRenderer.invoke('Odeuius:saveGatewayFile', payload),
  saveImageFromUrl: url => ipcRenderer.invoke('Odeuius:saveImageFromUrl', url),
  contextMenuEdit: command => ipcRenderer.invoke('Odeuius:context-menu:edit', command),
  contextMenuCopyImage: () => ipcRenderer.invoke('Odeuius:context-menu:copy-image'),
  contextMenuSpellcheck: action => ipcRenderer.invoke('Odeuius:context-menu:spellcheck', action),
  contextMenuGuestAddWord: payload => ipcRenderer.invoke('Odeuius:context-menu:guest-add-word', payload),
  onContextMenuSpellcheck: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:context-menu-spellcheck', listener)

    return () => ipcRenderer.removeListener('Odeuius:context-menu-spellcheck', listener)
  },
  saveImageBuffer: (data, ext) => ipcRenderer.invoke('Odeuius:saveImageBuffer', { data, ext }),
  saveClipboardImage: () => ipcRenderer.invoke('Odeuius:saveClipboardImage'),
  getPathForFile: file => {
    try {
      return webUtils.getPathForFile(file) || ''
    } catch {
      return ''
    }
  },
  normalizePreviewTarget: (target, baseDir) => ipcRenderer.invoke('Odeuius:normalizePreviewTarget', target, baseDir),
  watchPreviewFile: url => ipcRenderer.invoke('Odeuius:watchPreviewFile', url),
  watchDirectory: dir => ipcRenderer.invoke('Odeuius:watchDirectory', dir),
  stopPreviewFileWatch: id => ipcRenderer.invoke('Odeuius:stopPreviewFileWatch', id),
  setActiveWork: payload => ipcRenderer.send('Odeuius:active-work', payload),
  setTitleBarTheme: payload => ipcRenderer.send('Odeuius:titlebar-theme', payload),
  setNativeTheme: mode => ipcRenderer.send('Odeuius:native-theme', mode),
  setTranslucency: payload => ipcRenderer.send('Odeuius:translucency', payload),
  setKeepAwake: on => ipcRenderer.send('Odeuius:keep-awake', on),
  setDisableF12: blocked => ipcRenderer.send('Odeuius:devtools:disable-f12', blocked),
  setPreviewShortcutActive: active => ipcRenderer.send('Odeuius:previewShortcutActive', Boolean(active)),
  openExternal: url => ipcRenderer.invoke('Odeuius:openExternal', url),
  openPreviewInBrowser: url => ipcRenderer.invoke('Odeuius:openPreviewInBrowser', url),
  reachPreviewUrl: url => ipcRenderer.invoke('Odeuius:preview:reach', url),
  fetchLinkTitle: url => ipcRenderer.invoke('Odeuius:fetchLinkTitle', url),
  resolveFavicon: url => ipcRenderer.invoke('Odeuius:resolveFavicon', url),
  sanitizeWorkspaceCwd: cwd => ipcRenderer.invoke('Odeuius:workspace:sanitize', cwd),
  settings: {
    getDefaultProjectDir: () => ipcRenderer.invoke('Odeuius:setting:defaultProjectDir:get'),
    setDefaultProjectDir: dir => ipcRenderer.invoke('Odeuius:setting:defaultProjectDir:set', dir),
    pickDefaultProjectDir: () => ipcRenderer.invoke('Odeuius:setting:defaultProjectDir:pick')
  },
  zoom: {
    // Current zoom of this window, as { level, percent }.
    get: () => ipcRenderer.invoke('Odeuius:zoom:get'),
    // Synchronous zoom factor (1 = 100%). Coordinate math needs it in the
    // same tick as the event it converts, so no IPC round-trip here.
    factor: () => webFrame.getZoomFactor(),
    setPercent: percent => ipcRenderer.send('Odeuius:zoom:set-percent', percent),
    // Fires on every zoom change, including the Ctrl/Cmd +/-/0 shortcuts,
    // so the settings UI can stay in sync with the keyboard.
    onChanged: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('Odeuius:zoom:changed', listener)

      return () => ipcRenderer.removeListener('Odeuius:zoom:changed', listener)
    }
  },
  revealLogs: () => ipcRenderer.invoke('Odeuius:logs:reveal'),
  getRecentLogs: () => ipcRenderer.invoke('Odeuius:logs:recent'),
  // Fire-and-forget: persists a renderer error-boundary catch (with component
  // stack) to desktop.log so crashes survive the window (#79428).
  reportRendererError: report => ipcRenderer.send('Odeuius:logs:renderer-error', report),
  readDir: dirPath => ipcRenderer.invoke('Odeuius:fs:readDir', dirPath),
  gitRoot: startPath => ipcRenderer.invoke('Odeuius:fs:gitRoot', startPath),
  revealPath: targetPath => ipcRenderer.invoke('Odeuius:fs:reveal', targetPath),
  openDir: dirPath => ipcRenderer.invoke('Odeuius:fs:openDir', dirPath),
  desktopPluginsRoot: () => ipcRenderer.invoke('Odeuius:fs:desktopPluginsRoot'),
  logsRoot: () => ipcRenderer.invoke('Odeuius:fs:logsRoot'),
  agentPluginsRoot: () => ipcRenderer.invoke('Odeuius:fs:agentPluginsRoot'),
  renamePath: (targetPath, newName) => ipcRenderer.invoke('Odeuius:fs:rename', targetPath, newName),
  writeTextFile: (filePath, content) => ipcRenderer.invoke('Odeuius:fs:writeText', filePath, content),
  trashPath: targetPath => ipcRenderer.invoke('Odeuius:fs:trash', targetPath),
  git: {
    worktreeList: repoPath => ipcRenderer.invoke('Odeuius:git:worktreeList', repoPath),
    worktreeAdd: (repoPath, options) => ipcRenderer.invoke('Odeuius:git:worktreeAdd', repoPath, options),
    worktreeRemove: (repoPath, worktreePath, options) =>
      ipcRenderer.invoke('Odeuius:git:worktreeRemove', repoPath, worktreePath, options),
    branchSwitch: (repoPath, branch) => ipcRenderer.invoke('Odeuius:git:branchSwitch', repoPath, branch),
    branchList: repoPath => ipcRenderer.invoke('Odeuius:git:branchList', repoPath),
    baseBranchList: repoPath => ipcRenderer.invoke('Odeuius:git:baseBranchList', repoPath),
    repoStatus: repoPath => ipcRenderer.invoke('Odeuius:git:repoStatus', repoPath),
    fileDiff: (repoPath, filePath) => ipcRenderer.invoke('Odeuius:git:fileDiff', repoPath, filePath),
    scanRepos: (roots, options) => ipcRenderer.invoke('Odeuius:git:scanRepos', roots, options),
    review: {
      list: (repoPath, scope, baseRef) => ipcRenderer.invoke('Odeuius:git:review:list', repoPath, scope, baseRef),
      diff: (repoPath, filePath, scope, baseRef, staged) =>
        ipcRenderer.invoke('Odeuius:git:review:diff', repoPath, filePath, scope, baseRef, staged),
      stage: (repoPath, filePath) => ipcRenderer.invoke('Odeuius:git:review:stage', repoPath, filePath),
      unstage: (repoPath, filePath) => ipcRenderer.invoke('Odeuius:git:review:unstage', repoPath, filePath),
      revert: (repoPath, filePath) => ipcRenderer.invoke('Odeuius:git:review:revert', repoPath, filePath),
      revParse: (repoPath, ref) => ipcRenderer.invoke('Odeuius:git:review:revParse', repoPath, ref),
      commit: (repoPath, message, push) => ipcRenderer.invoke('Odeuius:git:review:commit', repoPath, message, push),
      commitContext: repoPath => ipcRenderer.invoke('Odeuius:git:review:commitContext', repoPath),
      push: repoPath => ipcRenderer.invoke('Odeuius:git:review:push', repoPath),
      shipInfo: repoPath => ipcRenderer.invoke('Odeuius:git:review:shipInfo', repoPath),
      prList: (repoPath, branches, numbers) =>
        ipcRenderer.invoke('Odeuius:git:review:prList', repoPath, branches, numbers),
      fetchPrComment: (repoPath, url) => ipcRenderer.invoke('Odeuius:git:review:fetchPrComment', repoPath, url),
      createPr: repoPath => ipcRenderer.invoke('Odeuius:git:review:createPr', repoPath)
    }
  },
  terminal: {
    cwd: id => ipcRenderer.invoke('Odeuius:terminal:cwd', id),
    dispose: id => ipcRenderer.invoke('Odeuius:terminal:dispose', id),
    resize: (id, size) => ipcRenderer.invoke('Odeuius:terminal:resize', id, size),
    start: options => ipcRenderer.invoke('Odeuius:terminal:start', options),
    write: (id, data) => ipcRenderer.invoke('Odeuius:terminal:write', id, data),
    onData: (id, callback) => {
      const channel = `Odeuius:terminal:${id}:data`
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on(channel, listener)

      return () => ipcRenderer.removeListener(channel, listener)
    },
    onExit: (id, callback) => {
      const channel = `Odeuius:terminal:${id}:exit`
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on(channel, listener)

      return () => ipcRenderer.removeListener(channel, listener)
    }
  },
  onClosePreviewRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('Odeuius:close-preview-requested', listener)

    return () => ipcRenderer.removeListener('Odeuius:close-preview-requested', listener)
  },
  onPreviewNav: callback => {
    const listener = (_event, command) => callback(command)
    ipcRenderer.on('Odeuius:preview-nav', listener)

    return () => ipcRenderer.removeListener('Odeuius:preview-nav', listener)
  },
  onOpenFolderRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('Odeuius:open-folder-requested', listener)

    return () => ipcRenderer.removeListener('Odeuius:open-folder-requested', listener)
  },
  onOpenUpdatesRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('Odeuius:open-updates', listener)

    return () => ipcRenderer.removeListener('Odeuius:open-updates', listener)
  },
  onDeepLink: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:deep-link', listener)

    return () => ipcRenderer.removeListener('Odeuius:deep-link', listener)
  },
  signalDeepLinkReady: () => ipcRenderer.invoke('Odeuius:deep-link-ready'),
  probePluginRepo: payload => ipcRenderer.invoke('Odeuius:plugin:probe', payload),
  installDesktopPlugin: payload => ipcRenderer.invoke('Odeuius:plugin:installDesktop', payload),
  onWindowStateChanged: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:window-state-changed', listener)

    return () => ipcRenderer.removeListener('Odeuius:window-state-changed', listener)
  },
  onFocusSession: callback => {
    const listener = (_event, sessionId) => callback(sessionId)
    ipcRenderer.on('Odeuius:focus-session', listener)

    return () => ipcRenderer.removeListener('Odeuius:focus-session', listener)
  },
  onNotificationAction: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:notification-action', listener)

    return () => ipcRenderer.removeListener('Odeuius:notification-action', listener)
  },
  onNotificationActivate: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:notification-activate', listener)

    return () => ipcRenderer.removeListener('Odeuius:notification-activate', listener)
  },
  onPreviewFileChanged: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:preview-file-changed', listener)

    return () => ipcRenderer.removeListener('Odeuius:preview-file-changed', listener)
  },
  onBackendExit: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:backend-exit', listener)

    return () => ipcRenderer.removeListener('Odeuius:backend-exit', listener)
  },
  // Soft gateway-mode apply finished tearing down the primary backend. Renderer
  // should wipe session lists + re-dial without a window reload.
  onConnectionApplied: callback => {
    const listener = () => callback()
    ipcRenderer.on('Odeuius:connection:applied', listener)

    return () => ipcRenderer.removeListener('Odeuius:connection:applied', listener)
  },
  onPowerResume: callback => {
    const listener = () => callback()
    ipcRenderer.on('Odeuius:power-resume', listener)

    return () => ipcRenderer.removeListener('Odeuius:power-resume', listener)
  },
  // AC ↔ battery transitions; renderers slow their backstop polls on battery.
  getOnBattery: () => ipcRenderer.invoke('Odeuius:power-battery:get'),
  onBatteryChanged: callback => {
    const listener = (_event, onBattery) => callback(Boolean(onBattery))
    ipcRenderer.on('Odeuius:power-battery', listener)

    return () => ipcRenderer.removeListener('Odeuius:power-battery', listener)
  },
  onBootProgress: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:boot-progress', listener)

    return () => ipcRenderer.removeListener('Odeuius:boot-progress', listener)
  },
  // First-launch bootstrap progress -- emitted by the install.ps1 stage
  // runner in main.ts (apps/desktop/electron/bootstrap-runner.ts).
  // Renderer's install overlay subscribes to live events and queries the
  // current snapshot via getBootstrapState() to recover after a devtools
  // reload mid-bootstrap.
  getBootstrapState: () => ipcRenderer.invoke('Odeuius:bootstrap:get'),
  continueBootstrapLocal: () => ipcRenderer.invoke('Odeuius:bootstrap:continue-local'),
  resetBootstrap: () => ipcRenderer.invoke('Odeuius:bootstrap:reset'),
  repairBootstrap: () => ipcRenderer.invoke('Odeuius:bootstrap:repair'),
  cancelBootstrap: () => ipcRenderer.invoke('Odeuius:bootstrap:cancel'),
  onBootstrapEvent: callback => {
    const listener = (_event, payload) => callback(payload)
    ipcRenderer.on('Odeuius:bootstrap:event', listener)

    return () => ipcRenderer.removeListener('Odeuius:bootstrap:event', listener)
  },
  getVersion: () => ipcRenderer.invoke('Odeuius:version'),
  getRemoteDisplayReason: () => ipcRenderer.invoke('Odeuius:get-remote-display-reason'),
  uninstall: {
    summary: () => ipcRenderer.invoke('Odeuius:uninstall:summary'),
    run: mode => ipcRenderer.invoke('Odeuius:uninstall:run', { mode })
  },
  updates: {
    check: () => ipcRenderer.invoke('Odeuius:updates:check'),
    apply: opts => ipcRenderer.invoke('Odeuius:updates:apply', opts),
    getBranch: () => ipcRenderer.invoke('Odeuius:updates:branch:get'),
    setBranch: name => ipcRenderer.invoke('Odeuius:updates:branch:set', name),
    onProgress: callback => {
      const listener = (_event, payload) => callback(payload)
      ipcRenderer.on('Odeuius:updates:progress', listener)

      return () => ipcRenderer.removeListener('Odeuius:updates:progress', listener)
    }
  },
  themes: {
    fetchMarketplace: id => ipcRenderer.invoke('Odeuius:vscode-theme:fetch', id),
    searchMarketplace: query => ipcRenderer.invoke('Odeuius:vscode-theme:search', query)
  },
  // Find-in-page (Ctrl/Cmd+F): delegates to Electron's
  // webContents.findInPage on the IPC sender's window so a Cmd+F pressed
  // in a secondary session window searches THAT window, not the primary.
  // `onFoundInPage` returns the unsubscribe fn; the renderer wires it via
  // `initFindInPageListener` in store/find-in-page.ts and tears it down
  // when the FindBar unmounts.
  findInPage: (query, options) => ipcRenderer.invoke('Odeuius:find-in-page', query, options),
  stopFindInPage: () => ipcRenderer.invoke('Odeuius:stop-find-in-page'),
  onFoundInPage: callback => {
    const listener = (_event, result) => callback(result)
    ipcRenderer.on('Odeuius:found-in-page', listener)

    return () => ipcRenderer.removeListener('Odeuius:found-in-page', listener)
  },
  // Main-process `before-input-event` forwards Ctrl/Cmd+F here so renderer
  // can open the FindBar even when the GTK compositor has already grabbed
  // the chord at the windowing layer (#81727).
  onOpenFindBarRequested: callback => {
    const listener = () => callback()
    ipcRenderer.on('Odeuius:open-find-bar', listener)

    return () => ipcRenderer.removeListener('Odeuius:open-find-bar', listener)
  }
})
