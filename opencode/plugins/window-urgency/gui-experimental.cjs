"use strict"

const { Ipc, Plugin } = require("@opencode/plugin/gui")
const { createEffect, onCleanup } = require("solid-js")

const Urgency = Ipc.define({
  id: "window-urgency.flash",
  methods: {
    request: {},
  },
})

const FORM_KINDS = new Set(["question", "mcp-elicitation", "websearch.provider"])

function windowHasSession(ctx, serverId, sessionId, rootId) {
  const matches = (ref) =>
    ref && ref.server && ref.server.id === serverId && (ref.id === sessionId || ref.id === rootId)

  if (matches(ctx.sessions.current())) return true
  if (ctx.sessions.list().some(matches)) return true
  return ctx.tabs.list().some((tab) => matches(tab.session))
}

module.exports = Plugin.define({
  os: ["linux"],

  setup(ctx) {
    const urgency = ctx.main(Urgency)

    const flash = () => {
      void urgency.request({ signal: ctx.signal }).catch(() => {})
    }

    createEffect(() => {
      const cleanups = []
      const timers = new Set()

      const defer = (fn, ms) => {
        const timer = setTimeout(() => {
          timers.delete(timer)
          fn()
        }, ms)
        timers.add(timer)
      }

      for (const serverId of ctx.servers.list()) {
        const server = ctx.servers.get(serverId)
        const data = server && server.data
        if (!data) continue

        const notifyIfOwned = (sessionId, includeSubagent) => {
          const info = data.session.get(sessionId)
          const rootId = data.session.root(sessionId)
          if (!includeSubagent && ((info && info.parentID) || rootId !== sessionId)) return
          if (!windowHasSession(ctx, serverId, sessionId, rootId)) return
          flash()
        }

        cleanups.push(
          data.on("session.execution.succeeded", (event) => {
            notifyIfOwned(event.data.sessionID, false)
          }),
          data.on("session.execution.failed", (event) => {
            notifyIfOwned(event.data.sessionID, false)
          }),
          data.on("permission.asked", (event) => {
            const sessionId = event.data.sessionID
            const requestId = event.data.id
            defer(() => {
              const pending = data.session.permission && data.session.permission.list(sessionId)
              if (pending && !pending.some((item) => item.id === requestId)) return
              notifyIfOwned(sessionId, true)
            }, 250)
          }),
          data.on("form.created", (event) => {
            const form = event.data.form
            const kind = form && form.metadata && form.metadata.kind
            if (!FORM_KINDS.has(kind)) return
            const sessionId = form.sessionID
            const formId = form.id
            defer(() => {
              const pending = data.session.form && data.session.form.list(sessionId)
              if (pending && !pending.some((item) => item.id === formId)) return
              notifyIfOwned(sessionId, true)
            }, 250)
          }),
        )
      }

      onCleanup(() => {
        for (const timer of timers) clearTimeout(timer)
        timers.clear()
        for (const stop of cleanups) stop()
      })
    })
  },

  main(ctx) {
    const attach = (win) => {
      const onFocus = () => {
        if (!win.isDestroyed()) win.flashFrame(false)
      }
      win.on("focus", onFocus)
      ctx.onCleanup(() => {
        if (!win.isDestroyed()) {
          win.off("focus", onFocus)
          win.flashFrame(false)
        }
      })
    }

    for (const win of ctx.windows.list()) attach(win)
    ctx.windows.on("open", attach)

    ctx.provide(Urgency, {
      request: (_input, caller) => {
        const win = ctx.windows.get(caller.window)
        if (!win || win.isDestroyed() || win.isFocused()) return
        win.flashFrame(true)
        ctx.log.write("debug", "window-urgency flashed", { window: caller.window })
      },
    })

    ctx.log.write("info", "window-urgency ready")
  },
})
