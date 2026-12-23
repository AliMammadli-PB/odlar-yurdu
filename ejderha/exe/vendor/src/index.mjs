// NETLIB = {joinNet, joinLan, sockets}
// joinNet: Trystero over public Nostr relays (internet mode).
// joinLan: the same Trystero core over the tiny relay inside the .exe.
import {joinRoom as joinNet, getRelaySockets} from '@trystero-p2p/nostr'
import {createTopicStrategy, createRelayManager, makeSocket, toJson, fromJson} from '@trystero-p2p/core'

const mgr = createRelayManager(c => c.socket, c => c.close?.())
const subs = new WeakMap() // client -> Map(topic -> Set(handler))
const subsOf = c => subs.get(c) ?? (subs.set(c, new Map()), subs.get(c))

const joinLan = createTopicStrategy({
  steadyAnnounceIntervalMs: 2500,
  init: cfg => cfg.relayConfig.urls.map(url => {
    const client = mgr.register(url, () => {
      const c = makeSocket(url, raw => {
        const m = fromJson(raw)
        if (Array.isArray(m) && m[0] === 'm') subsOf(c).get(m[1])?.forEach(h => h(m[1], m[2]))
      }, () => subsOf(c).forEach((_, t) => c.send(toJson(['s', t]))))
      return c
    })
    return mgr.lease(client, client.ready)
  }),
  subscribeTopic: (c, topic, onMessage) => {
    const all = subsOf(c)
    let set = all.get(topic)
    if (!set) { all.set(topic, set = new Set()); c.send(toJson(['s', topic])) }
    const h = (t, d) => void onMessage(t, d)
    set.add(h)
    return () => {
      if (!set.delete(h) || set.size) return
      all.delete(topic)
      c.send(toJson(['u', topic]))
    }
  },
  publishTopic: (c, topic, msg) => { c.send(toJson(['p', topic, typeof msg === 'string' ? msg : toJson(msg)])) }
})

const sockets = () => ({...getRelaySockets(), ...mgr.getSockets()})
export {joinNet, joinLan, sockets}
