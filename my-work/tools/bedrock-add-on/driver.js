// Puts simulated players into the test world and moves them. Test world only.
import { world, system } from "@minecraft/server"; import * as T from "@minecraft/server-gametest"; const P = {};
system.afterEvents.scriptEventReceive.subscribe(ev => { try { const m = JSON.parse(ev.message); if (ev.id === "t:join") P[m.n] = T.spawnSimulatedPlayer({ dimension: world.getDimension("overworld"), ...m.at }, m.n, "Survival"); else if (ev.id === "t:do") { const p = P[m.p], a = (m.a ?? []).map(x => x?.entity ? world.getEntity(x.entity) : x); const r = p[m.f](...a); if (/^interact/.test(m.f)) console.info("DBC driver " + m.f + " -> " + r); } } catch (e) { console.warn("[driver] " + ev.id + " " + ev.message + ": " + e); } }, { namespaces: ["t"] });
console.warn("[driver] ready");
