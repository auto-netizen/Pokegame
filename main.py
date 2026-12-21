import json
import streamlit as st
import streamlit.components.v1 as components

from game_engine import (
    GOAL,
    GRID_SIZE,
    SLEEP_TRAPS,
    STARTERS,
    WILD_TYPES,
    ZONE_STYLES,
    new_journey_state,
    sprite_url,
    total_maps_for,
    zone_at,
)

st.set_page_config(page_title="Pocket Journey", page_icon="🌿", layout="centered")

LEVEL_WILD_POOLS = [
    {
        "pidgey": {"name": "Pidgey", "emoji": "🕊️", "id": 16, "zone": "meadow"},
        "geodude": {"name": "Geodude", "emoji": "🪨", "id": 74, "zone": "rock"},
        "magikarp": {"name": "Magikarp", "emoji": "🐟", "id": 129, "zone": "water"},
        "zapdos": {"name": "Zapdos", "emoji": "⚡", "id": 145, "zone": "storm"},
    },
    {
        "beedrill": {"name": "Beedrill", "emoji": "🐝", "id": 15, "zone": "meadow"},
        "graveler": {"name": "Graveler", "emoji": "⛰️", "id": 75, "zone": "rock"},
        "goldeen": {"name": "Goldeen", "emoji": "🐠", "id": 118, "zone": "water"},
        "electabuzz": {"name": "Electabuzz", "emoji": "🔌", "id": 125, "zone": "storm"},
    },
]

# Total across all slots <= 5, and each individual slot <= 5
LEVEL_GOALS = [
    [
        ("pidgey", 2),
        ("geodude", 1),
        ("magikarp", 1),
        ("zapdos", 1),
    ],
    [
        ("beedrill", 2),
        ("graveler", 1),
        ("goldeen", 1),
    ],
]


def init_state() -> dict:
    journey = st.session_state.get("journey")
    if not isinstance(journey, dict) or journey.get("starter") not in STARTERS:
        journey = new_journey_state(starter="Bulbasaur", started=False)
        st.session_state.journey = journey
    return journey


def build_canvas_payload(starter_name: str) -> dict:
    info = STARTERS[starter_name]
    stages = [
        {
            "id": stage["id"],
            "name": stage["name"],
            "sprite": sprite_url(stage["id"]),
            "map_index": min(idx, max(0, len(info["stages"]) - 2)),
        }
        for idx, stage in enumerate(info["stages"])
    ]

    zone_grid = [[zone_at((r, c)) for c in range(GRID_SIZE)] for r in range(GRID_SIZE)]

    wild_pools = []
    for pool in LEVEL_WILD_POOLS:
        wild_pools.append({k: {**v, "sprite": sprite_url(v["id"])} for k, v in pool.items()})

    fallback_wild = {k: {**v, "sprite": sprite_url(v["id"])} for k, v in WILD_TYPES.items()}
    trap_payload = {k: {**v, "sprite": sprite_url(v["id"])} for k, v in SLEEP_TRAPS.items()}

    # Clamp fallback goal so it also respects <= 5 per species and <= 5 total
    clamped_goal = []
    total_cap = 0
    for k, v in GOAL.items():
        allowed = max(0, min(5, int(v), 5 - total_cap))
        if allowed > 0:
            clamped_goal.append([k, allowed])
            total_cap += allowed

    return {
        "starter_name": starter_name,
        "type_emoji": info["type_emoji"],
        "color": info["color"],
        "grid_size": GRID_SIZE,
        "level_goals": LEVEL_GOALS,
        "fallback_goal": clamped_goal or [["pidgey", 3], ["magikarp", 2]],
        "maps_total": total_maps_for(starter_name),
        "stages": stages,
        "zone_grid": zone_grid,
        "zone_styles": ZONE_STYLES,
        "wild_pools": wild_pools,
        "fallback_wild": fallback_wild,
        "sleep_traps": trap_payload,
    }


def render_home_screen() -> None:
    st.markdown("### Choose Your Pokemon")
    st.caption("Tap under a Pokemon to start at its base form and evolve through its maps.")
    cols = st.columns(4, gap="small")
    for col, (name, info) in zip(cols, STARTERS.items()):
        base = info["stages"][0]
        final = info["stages"][-1]
        maps_count = total_maps_for(name)
        map_word = "1 map" if maps_count == 1 else f"{maps_count} maps"
        with col:
            st.image(sprite_url(base["id"]), use_container_width=True)
            st.markdown(f"**{info['type_emoji']} {name}**")
            st.caption(f"-> {final['name']} ({map_word})")
            if st.button(f"Pick {name}", key=f"pick_{name}", use_container_width=True):
                fresh = new_journey_state(starter=name, started=True)
                fresh["starter"] = name
                fresh["started"] = True
                st.session_state.journey = fresh
                st.rerun()


def render_canvas_game(starter_name: str) -> None:
    payload_json = json.dumps(build_canvas_payload(starter_name))

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
      <style>
        * {{ box-sizing: border-box; touch-action: manipulation; }}
        body {{
          margin: 0;
          padding: 4px;
          font-family: system-ui, -apple-system, sans-serif;
          background: transparent;
          color: #0f172a;
        }}
        .hud {{
          background: #ffffff;
          border: 2px solid #cbd5e1;
          border-radius: 14px;
          padding: 8px 10px;
          margin-bottom: 8px;
          box-shadow: 0 3px 10px rgba(15, 23, 42, 0.08);
        }}
        .hud-top {{
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 6px;
        }}
        .hud-sprite {{
          width: 44px;
          height: 44px;
          object-fit: contain;
          flex-shrink: 0;
        }}
        .hud-title {{ font-weight: 800; font-size: 14px; }}
        .hud-msg {{ font-size: 12px; color: #334155; }}
        .goals {{
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(64px, 1fr));
          gap: 6px;
        }}
        .goal-chip {{
          background: #f1f5f9;
          border: 1.5px solid #cbd5e1;
          border-radius: 10px;
          text-align: center;
          padding: 4px 2px;
          font-size: 12px;
          font-weight: 800;
        }}
        .goal-chip.done {{ background: #bbf7d0; border-color: #22c55e; }}
        .canvas-wrap {{
          position: relative;
          width: 100%;
          max-width: 520px;
          margin: 0 auto 10px auto;
          border-radius: 16px;
          overflow: hidden;
          border: 2px solid #cbd5e1;
          background: #ffffff;
        }}
        canvas {{
          display: block;
          width: 100%;
          height: auto;
        }}
        .evo-overlay {{
          display: none;
          position: absolute;
          inset: 0;
          background: radial-gradient(circle, #1e293b 0%, #020617 100%);
          z-index: 20;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          color: #ffffff;
          text-align: center;
          padding: 18px;
        }}
        .evo-overlay.active {{ display: flex; }}
        .evo-stage {{
          position: relative;
          width: 220px;
          height: 220px;
          display: flex;
          align-items: center;
          justify-content: center;
          margin-bottom: 12px;
        }}
        .evo-rings {{
          position: absolute;
          inset: 8px;
          border-radius: 50%;
          background: repeating-conic-gradient(
            from 0deg,
            rgba(250, 204, 21, 0.35) 0deg 15deg,
            transparent 15deg 30deg
          );
          animation: spinRays 2.4s linear infinite;
        }}
        .evo-sprite {{
          position: relative;
          z-index: 2;
          width: 170px;
          height: 170px;
          object-fit: contain;
          transition: transform 0.25s ease, filter 0.25s ease;
        }}
        .evo-sprite.silhouette {{
          filter: brightness(0) invert(1) drop-shadow(0 0 18px #fef08a);
        }}
        .evo-sprite.pulse {{
          transform: scale(1.18);
          filter: brightness(2.6) drop-shadow(0 0 28px #fde047);
        }}
        .evo-sprite.revealed {{
          transform: scale(1.08);
          filter: brightness(1) drop-shadow(0 0 26px #4ade80);
        }}
        .evo-caption {{
          font-size: 20px;
          font-weight: 900;
          letter-spacing: 0.3px;
          text-shadow: 0 2px 10px rgba(0, 0, 0, 0.6);
        }}
        .evo-sub {{
          font-size: 13px;
          color: #fde047;
          margin-top: 6px;
          min-height: 18px;
        }}
        @keyframes spinRays {{
          from {{ transform: rotate(0deg); }}
          to {{ transform: rotate(360deg); }}
        }}
        .dpad {{
          display: grid;
          grid-template-columns: repeat(3, 68px);
          grid-template-rows: repeat(2, 60px);
          gap: 8px;
          justify-content: center;
          margin: 6px auto;
        }}
        .dpad button {{
          border: 2px solid #94a3b8;
          border-radius: 14px;
          background: #ffffff;
          font-size: 24px;
          font-weight: 800;
          cursor: pointer;
          box-shadow: 0 3px 0 #cbd5e1;
        }}
        .dpad button:active {{
          transform: translateY(2px);
          background: #e2e8f0;
        }}
        .empty {{ visibility: hidden; pointer-events: none; }}
      </style>
    </head>
    <body>
      <div class="hud" id="hud">
        <div class="hud-top">
          <img id="hudImg" class="hud-sprite" alt="buddy">
          <div>
            <div class="hud-title" id="hudTitle"></div>
            <div class="hud-msg" id="hudMsg"></div>
          </div>
        </div>
        <div class="goals" id="goals"></div>
      </div>

      <div class="canvas-wrap">
        <canvas id="gameCanvas" width="550" height="550"></canvas>
        <div class="evo-overlay" id="evoOverlay">
          <div class="evo-stage">
            <div class="evo-rings"></div>
            <img id="evoImg" class="evo-sprite silhouette" alt="evolving">
          </div>
          <div class="evo-caption" id="evoCaption"></div>
          <div class="evo-sub" id="evoSub"></div>
        </div>
      </div>

      <div class="dpad" id="dpad">
        <button class="empty"></button>
        <button id="btnUp" aria-label="Up">⬆️</button>
        <button class="empty"></button>
        <button id="btnLeft" aria-label="Left">⬅️</button>
        <button id="btnDown" aria-label="Down">⬇️</button>
        <button id="btnRight" aria-label="Right">➡️</button>
      </div>

      <script>
        const CFG = {payload_json};
        const N = CFG.grid_size;
        const START = [5, 5];
        const canvas = document.getElementById("gameCanvas");
        const ctx = canvas.getContext("2d");
        const cell = canvas.width / N;

        const imgCache = {{}};
        function loadImg(url) {{
          if (!imgCache[url]) {{
            const im = new Image();
            im.crossOrigin = "anonymous";
            im.src = url;
            im.onload = () => draw();
            imgCache[url] = im;
          }}
          return imgCache[url];
        }}

        CFG.stages.forEach(s => loadImg(s.sprite));
        CFG.wild_pools.forEach(pool => Object.values(pool).forEach(w => loadImg(w.sprite)));
        Object.values(CFG.fallback_wild).forEach(w => loadImg(w.sprite));
        Object.values(CFG.sleep_traps).forEach(t => loadImg(t.sprite));

        function wildPoolForMap(mapIdx) {{
          return CFG.wild_pools[mapIdx % CFG.wild_pools.length] || CFG.fallback_wild;
        }}

        function goalForMap(mapIdx) {{
          const raw = CFG.level_goals[mapIdx % CFG.level_goals.length] || CFG.fallback_goal;
          const clamped = [];
          let total = 0;
          for (const [kind, target] of raw) {{
            const perKind = Math.max(0, Math.min(5, Number(target) || 0, 5 - total));
            if (perKind > 0) {{
              clamped.push([kind, perKind]);
              total += perKind;
            }}
          }}
          return clamped.length ? clamped : CFG.fallback_goal;
        }}

        function sceneryForMap(mapIdx) {{
          const protect = new Set([
            "5,5", "4,5", "6,5", "5,4", "5,6",
            "7,1", "8,1", "8,2", "9,1", "10,1", "10,2"
          ]);
          const rocks = new Set(
            mapIdx === 0
              ? ["1,1","1,2","2,1","3,2","0,4","4,1"]
              : ["0,1","1,2","2,2","3,1","2,0","4,2"]
          );
          const waters = new Set(
            mapIdx === 0
              ? ["8,2","9,2","9,3","10,3"]
              : ["8,3","9,2","10,3","7,3"]
          );
          protect.forEach(k => {{ rocks.delete(k); waters.delete(k); }});
          return {{ rocks, waters }};
        }}

        function trapHaloSet(traps) {{
          const halo = new Set();
          for (const key of Object.keys(traps)) {{
            const [tr, tc] = key.split(",").map(Number);
            for (let dr = -1; dr <= 1; dr++) {{
              for (let dc = -1; dc <= 1; dc++) {{
                if (Math.abs(dr) + Math.abs(dc) <= 1) {{
                  const rr = tr + dr, cc = tc + dc;
                  if (rr >= 0 && rr < N && cc >= 0 && cc < N) {{
                    halo.add(`${{rr}},${{cc}}`);
                  }}
                }}
              }}
            }}
          }}
          return halo;
        }}

        function populateLevel(mapIdx) {{
          const {{ rocks, waters }} = sceneryForMap(mapIdx);
          const pool = wildPoolForMap(mapIdx);
          const goalList = goalForMap(mapIdx);

          const trapSpots = [[2,3],[3,3],[7,3],[8,4],[3,7],[4,8],[7,7],[6,9]]
            .filter(([r,c]) => {{
              const key = `${{r}},${{c}}`;
              return !rocks.has(key) && key !== "5,5";
            }});
          for (let i = trapSpots.length - 1; i > 0; i--) {{
            const j = Math.floor(Math.random() * (i + 1));
            [trapSpots[i], trapSpots[j]] = [trapSpots[j], trapSpots[i]];
          }}
          const traps = {{}};
          if (trapSpots[0]) traps[`${{trapSpots[0][0]}},${{trapSpots[0][1]}}`] = "snorlax";
          if (trapSpots[1]) traps[`${{trapSpots[1][0]}},${{trapSpots[1][1]}}`] = "gengar";

          // Keep wild Pokémon strictly outside purple trap tiles AND their 1-tile halos
          const forbidden = new Set([...rocks, "5,5", ...trapHaloSet(traps)]);
          const wild = {{}};
          const counts = {{}};

          const allOpenTiles = [];
          for (let r = 0; r < N; r++) {{
            for (let c = 0; c < N; c++) {{
              const key = `${{r}},${{c}}`;
              if (!forbidden.has(key)) allOpenTiles.push([r, c, key]);
            }}
          }}

          for (const [kind, target] of goalList) {{
            counts[kind] = 0;
            const info = pool[kind] || CFG.fallback_wild[kind];
            const preferredZone = info ? info.zone : null;

            const matching = allOpenTiles.filter(([r, c, key]) =>
              !wild[key] && preferredZone && CFG.zone_grid[r][c] === preferredZone
            );
            const fallbackTiles = allOpenTiles.filter(([_, __, key]) => !wild[key]);
            const candidates = matching.length >= target ? matching : fallbackTiles;

            for (let i = candidates.length - 1; i > 0; i--) {{
              const j = Math.floor(Math.random() * (i + 1));
              [candidates[i], candidates[j]] = [candidates[j], candidates[i]];
            }}
            candidates.slice(0, target).forEach(([_, __, key]) => {{
              wild[key] = kind;
            }});
          }}

          return {{ rocks, waters, wild, traps, goalList, counts }};
        }}

        const initialLevel = populateLevel(0);
        let state = {{
          stageIdx: 0,
          evolving: false,
          completed: false,
          pos: [...START],
          renderPos: [...START],
          rocks: initialLevel.rocks,
          waters: initialLevel.waters,
          wild: initialLevel.wild,
          traps: initialLevel.traps,
          goalList: initialLevel.goalList,
          counts: initialLevel.counts,
          particles: [],
          popups: [],
          evoFlash: 0,
          sleepFlash: 0,
          msg: `Map 1/${{CFG.maps_total}}: Walk over the target Pokémon to evolve ${{CFG.stages[0].name}} → ${{CFG.stages[1].name}}!`
        }};

        function requestHomeScreen() {{
          try {{
            const parentUrl = new URL(window.parent.location.href);
            parentUrl.searchParams.set("go_home", "1");
            window.parent.location.replace(parentUrl.toString());
          }} catch (e) {{
            window.parent.postMessage({{ type: "POCKET_JOURNEY_HOME" }}, "*");
          }}
        }}

        function playEvolutionSequence(oldStage, newStage, isFinal) {{
          state.evolving = true;
          const overlay = document.getElementById("evoOverlay");
          const evoImg = document.getElementById("evoImg");
          const caption = document.getElementById("evoCaption");
          const sub = document.getElementById("evoSub");

          overlay.classList.add("active");
          evoImg.src = oldStage.sprite;
          evoImg.className = "evo-sprite silhouette";
          caption.textContent = `What? ${{oldStage.name}} is evolving!`;
          sub.textContent = "";

          const steps = [
            {{ delay: 450,  sprite: newStage.sprite, pulse: true  }},
            {{ delay: 900,  sprite: oldStage.sprite, pulse: false }},
            {{ delay: 1350, sprite: newStage.sprite, pulse: true  }},
            {{ delay: 1800, sprite: oldStage.sprite, pulse: false }},
            {{ delay: 2200, sprite: newStage.sprite, pulse: true  }},
            {{ delay: 2550, sprite: newStage.sprite, pulse: true  }},
          ];

          steps.forEach(s => {{
            setTimeout(() => {{
              evoImg.src = s.sprite;
              evoImg.className = s.pulse ? "evo-sprite silhouette pulse" : "evo-sprite silhouette";
            }}, s.delay);
          }});

          setTimeout(() => {{
            evoImg.src = newStage.sprite;
            evoImg.className = "evo-sprite revealed";
            caption.textContent = `🎉 ${{oldStage.name}} evolved into ${{newStage.name}}!`;
            sub.textContent = isFinal
              ? "Final evolution complete! Returning to Home Screen..."
              : "Get ready for the next map!";
          }}, 2950);

          setTimeout(() => {{
            overlay.classList.remove("active");
            state.evolving = false;
            updateHud();
            if (isFinal) {{
              requestHomeScreen();
            }}
          }}, isFinal ? 4650 : 3850);
        }}

        function touchesTrap(r, c) {{
          for (const [key, kind] of Object.entries(state.traps)) {{
            const [tr, tc] = key.split(",").map(Number);
            if (Math.abs(r - tr) + Math.abs(c - tc) <= 1) return kind;
          }}
          return null;
        }}

        function spawnBurst(r, c, color, count = 24) {{
          const cx = (c + 0.5) * cell;
          const cy = (r + 0.5) * cell;
          for (let i = 0; i < count; i++) {{
            const ang = (Math.PI * 2 * i) / count + Math.random() * 0.3;
            const spd = 1.5 + Math.random() * 4.5;
            state.particles.push({{
              x: cx, y: cy,
              vx: Math.cos(ang) * spd,
              vy: Math.sin(ang) * spd,
              life: 1.0,
              color
            }});
          }}
        }}

        function resetMap(reason) {{
          const mapIdx = Math.min(state.stageIdx, Math.max(0, CFG.maps_total - 1));
          const fresh = populateLevel(mapIdx);
          state.pos = [...START];
          state.rocks = fresh.rocks;
          state.waters = fresh.waters;
          state.wild = fresh.wild;
          state.traps = fresh.traps;
          state.goalList = fresh.goalList;
          state.counts = fresh.counts;
          state.sleepFlash = 1.0;
          state.msg = reason;
          spawnBurst(START[0], START[1], "#c026d3", 18);
        }}

        function step(dr, dc) {{
          if (state.completed || state.evolving) return;
          const nr = Math.max(0, Math.min(N - 1, state.pos[0] + dr));
          const nc = Math.max(0, Math.min(N - 1, state.pos[1] + dc));
          const key = `${{nr}},${{nc}}`;

          if (state.rocks.has(key)) {{
            state.msg = "🪨 Rocks block that tile — steer around!";
            updateHud();
            return;
          }}

          state.pos = [nr, nc];

          const trapKind = touchesTrap(nr, nc);
          if (trapKind) {{
            const t = CFG.sleep_traps[trapKind];
            const curName = CFG.stages[state.stageIdx].name;
            resetMap(`${{t.emoji}} ${{t.name}} put ${{curName}} to sleep! Map restarted.`);
            updateHud();
            return;
          }}

          if (state.wild[key]) {{
            const kind = state.wild[key];
            delete state.wild[key];
            const goalMap = Object.fromEntries(state.goalList);
            const target = goalMap[kind] || 1;
            state.counts[kind] = Math.min(target, (state.counts[kind] || 0) + 1);
            const pool = wildPoolForMap(state.stageIdx);
            const w = pool[kind] || CFG.fallback_wild[kind];
            state.msg = `Got ${{w.emoji}} ${{w.name}} (${{state.counts[kind]}}/${{target}})`;
            state.popups.push({{ r: nr, c: nc, text: `+1 ${{w.emoji}}`, life: 1.0 }});
            spawnBurst(nr, nc, "#22c55e", 10);

            const allDone = state.goalList.every(([k, g]) => (state.counts[k] || 0) >= g);
            if (allDone) {{
              const nextIdx = state.stageIdx + 1;
              if (nextIdx < CFG.stages.length) {{
                const oldStage = CFG.stages[state.stageIdx];
                const newStage = CFG.stages[nextIdx];
                const isFinal = nextIdx === CFG.stages.length - 1;
                state.stageIdx = nextIdx;
                state.evoFlash = 1.4;
                spawnBurst(nr, nc, "#facc15", 45);

                if (!isFinal) {{
                  const fresh = populateLevel(nextIdx);
                  state.pos = [...START];
                  state.renderPos = [...START];
                  state.rocks = fresh.rocks;
                  state.waters = fresh.waters;
                  state.wild = fresh.wild;
                  state.traps = fresh.traps;
                  state.goalList = fresh.goalList;
                  state.counts = fresh.counts;
                  state.msg = `Map ${{nextIdx + 1}}/${{CFG.maps_total}}: evolve ${{newStage.name}} → ${{CFG.stages[nextIdx + 1].name}}!`;
                }} else {{
                  state.completed = true;
                  state.msg = `🏆 ${{newStage.name}} reached final evolution!`;
                }}

                updateHud();
                playEvolutionSequence(oldStage, newStage, isFinal);
                return;
              }}
            }}
          }} else {{
            const zKey = CFG.zone_grid[nr][nc];
            const splash = state.waters.has(key) ? " (splashing in water!)" : "";
            state.msg = `Roaming ${{CFG.zone_styles[zKey].label}}${{splash}} — dodge 💤 & 👻!`;
          }}
          updateHud();
        }}

        function updateHud() {{
          const stage = CFG.stages[Math.min(state.stageIdx, CFG.stages.length - 1)];
          const pool = wildPoolForMap(state.stageIdx);
          document.getElementById("hud").style.borderColor = CFG.color;
          document.getElementById("hudImg").src = stage.sprite;
          const mapNum = Math.min(state.stageIdx + 1, Math.max(1, CFG.maps_total));
          document.getElementById("hudTitle").textContent =
            `${{CFG.type_emoji}} ${{stage.name}} · Map ${{mapNum}}/${{CFG.maps_total}}`;
          document.getElementById("hudMsg").textContent = state.msg;

          const goalsEl = document.getElementById("goals");
          goalsEl.innerHTML = state.goalList.map(([kind, target]) => {{
            const w = pool[kind] || CFG.fallback_wild[kind];
            const got = state.counts[kind] || 0;
            const cls = got >= target ? "goal-chip done" : "goal-chip";
            return `<div class="${{cls}}">${{w.emoji}} ${{got}}/${{target}}</div>`;
          }}).join("");
        }}

        function draw(now = 0) {{
          const t = now * 0.003;
          ctx.clearRect(0, 0, canvas.width, canvas.height);

          for (let r = 0; r < N; r++) {{
            for (let c = 0; c < N; c++) {{
              const key = `${{r}},${{c}}`;
              const z = CFG.zone_styles[CFG.zone_grid[r][c]];
              ctx.fillStyle = z.bg;
              ctx.fillRect(c * cell, r * cell, cell, cell);
              ctx.strokeStyle = z.border;
              ctx.lineWidth = 1;
              ctx.strokeRect(c * cell + 0.5, r * cell + 0.5, cell - 1, cell - 1);

              if (state.rocks.has(key)) {{
                ctx.fillStyle = "#a8a29e";
                ctx.beginPath();
                ctx.arc((c + 0.5) * cell, (r + 0.5) * cell, cell * 0.36, 0, Math.PI * 2);
                ctx.fill();
                ctx.font = `${{Math.floor(cell * 0.46)}}px sans-serif`;
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillText("🪨", (c + 0.5) * cell, (r + 0.5) * cell + 1);
              }} else if (state.waters.has(key)) {{
                ctx.fillStyle = "#7dd3fc";
                ctx.fillRect(c * cell + 2, r * cell + 2, cell - 4, cell - 4);
                ctx.strokeStyle = "rgba(255,255,255,0.75)";
                ctx.beginPath();
                ctx.arc((c + 0.5) * cell, (r + 0.5) * cell, cell * (0.22 + 0.06 * Math.sin(t + r + c)), 0, Math.PI * 2);
                ctx.stroke();
              }}
            }}
          }}

          const halo = trapHaloSet(state.traps);
          halo.forEach(key => {{
            const [rr, cc] = key.split(",").map(Number);
            const pulse = 0.22 + 0.12 * Math.sin(t * 2);
            ctx.fillStyle = `rgba(192, 38, 211, ${{pulse}})`;
            ctx.fillRect(cc * cell + 2, rr * cell + 2, cell - 4, cell - 4);
          }});

          Object.keys(state.traps).forEach(key => {{
            const [tr, tc] = key.split(",").map(Number);
            const trap = CFG.sleep_traps[state.traps[key]];
            const im = loadImg(trap.sprite);
            if (im.complete) {{
              ctx.drawImage(im, tc * cell + 4, tr * cell + 4, cell - 8, cell - 8);
            }}
          }});

          const pool = wildPoolForMap(state.stageIdx);
          Object.entries(state.wild).forEach(([key, kind]) => {{
            const [wr, wc] = key.split(",").map(Number);
            const w = pool[kind] || CFG.fallback_wild[kind];
            const im = loadImg(w.sprite);
            const bob = Math.sin(t + wr + wc) * 2;
            if (im.complete) {{
              ctx.drawImage(im, wc * cell + 5, wr * cell + 5 + bob, cell - 10, cell - 10);
            }}
          }});

          state.renderPos[0] += (state.pos[0] - state.renderPos[0]) * 0.35;
          state.renderPos[1] += (state.pos[1] - state.renderPos[1]) * 0.35;

          const stage = CFG.stages[Math.min(state.stageIdx, CFG.stages.length - 1)];
          const pImg = loadImg(stage.sprite);
          const px = state.renderPos[1] * cell;
          const py = state.renderPos[0] * cell;

          ctx.save();
          ctx.fillStyle = "rgba(37, 99, 235, 0.22)";
          ctx.beginPath();
          ctx.arc(px + cell / 2, py + cell / 2, cell * 0.45, 0, Math.PI * 2);
          ctx.fill();

          if (state.evoFlash > 0) {{
            ctx.shadowColor = "#facc15";
            ctx.shadowBlur = 24;
            state.evoFlash = Math.max(0, state.evoFlash - 0.03);
          }} else if (state.sleepFlash > 0) {{
            ctx.shadowColor = "#c026d3";
            ctx.shadowBlur = 18;
            state.sleepFlash = Math.max(0, state.sleepFlash - 0.04);
          }}
          if (pImg.complete) {{
            ctx.drawImage(pImg, px + 3, py + 3, cell - 6, cell - 6);
          }}
          ctx.restore();

          state.particles = state.particles.filter(p => {{
            p.x += p.vx; p.y += p.vy; p.life -= 0.03;
            if (p.life <= 0) return false;
            ctx.globalAlpha = p.life;
            ctx.fillStyle = p.color;
            ctx.beginPath();
            ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
            ctx.fill();
            ctx.globalAlpha = 1;
            return true;
          }});

          state.popups = state.popups.filter(pop => {{
            pop.r -= 0.025; pop.life -= 0.03;
            if (pop.life <= 0) return false;
            ctx.globalAlpha = pop.life;
            ctx.fillStyle = "#0f172a";
            ctx.font = "bold 14px system-ui";
            ctx.textAlign = "center";
            ctx.fillText(pop.text, (pop.c + 0.5) * cell, (pop.r + 0.3) * cell);
            ctx.globalAlpha = 1;
            return true;
          }});

          requestAnimationFrame(draw);
        }}

        document.getElementById("btnUp").addEventListener("click", () => step(-1, 0));
        document.getElementById("btnDown").addEventListener("click", () => step(1, 0));
        document.getElementById("btnLeft").addEventListener("click", () => step(0, -1));
        document.getElementById("btnRight").addEventListener("click", () => step(0, 1));

        updateHud();
        requestAnimationFrame(draw);
      </script>
    </body>
    </html>
    """
    components.html(html, height=760, scrolling=False)


def main() -> None:
    game = init_state()
    if not game.get("started"):
        render_home_screen()
        return

    starter_name = game["starter"]
    render_canvas_game(starter_name)

    if st.button("Home Screen", key="home_btn", use_container_width=True):
        st.session_state.journey = new_journey_state(starter=starter_name, started=False)
        st.rerun()

    if st.query_params.get("go_home") == "1":
        st.query_params.clear()
        st.session_state.journey = new_journey_state(starter=starter_name, started=False)
        st.rerun()


if __name__ == "__main__":
    main()
