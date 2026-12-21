"""Generate a self-contained, bright, simple interactive HTML5 viewer showing
the unchanged Curiosity v1.1 Bob living and respawning across consecutive lives
in `SnakeWorld`.

Usage:
    python portable/worlds/snake_viewer.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portable.agent import Agent
from portable.body import check_obs
from portable.config import Config
from portable.worlds.snake import SnakeWorld

OUT_HTML = ROOT / "portable" / "output" / "snake_viewer" / "bob_snake_watch.html"


def collect_snake_run(
    seed: int = 42,
    n_lives: int = 20,
    life_steps: int = 600,
    size: int = 10,
    n_apples: int = 2,
) -> dict:
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(seed))
    world = SnakeWorld(size=size, n_apples=n_apples, life=life_steps)
    agent.attach(world)

    shared_params = int(
        sum(
            p.size
            for mod in (agent.encoder.gru, agent.model, agent.value)
            for p in mod.params.values()
        )
    )
    total_params = int(agent.n_params())
    body_params = total_params - shared_params

    lives_data: list[dict] = []

    for life_idx in range(n_lives):
        agent.learning = True
        obs = check_obs(world.reset(seed * 100 + life_idx), world)

        frames: list[dict] = []
        steps = 0

        while True:
            pre_snake = [list(pt) for pt in world.snake]
            pre_heading = int(world.heading)
            pre_apples = [list(pt) for pt in world.apples]
            pre_rays = [
                [int(r), int(c), kind]
                for (r, c, kind, _dist) in world.last_ray_hits
            ]

            a = int(agent.act(obs))
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)

            steps += 1
            frames.append(
                {
                    "step": steps,
                    "snake": pre_snake,
                    "heading": pre_heading,
                    "apples": pre_apples,
                    "rays": pre_rays,
                    "action": a,
                    "hunger": round(float(obs2.needs[0]), 3),
                    "lp_sig": round(float(agent.last_lp_sig), 3),
                    "apples_eaten": int(world.apples_eaten),
                }
            )
            obs = obs2
            if obs2.done:
                break

        lives_data.append(
            {
                "life": life_idx + 1,
                "steps": steps,
                "apples_eaten": int(world.apples_eaten),
                "death_reason": world.death_reason or "ended",
                "frames": frames,
            }
        )

    return {
        "seed": seed,
        "size": size,
        "n_apples": n_apples,
        "params": {
            "shared": shared_params,
            "body": body_params,
            "total": total_params,
        },
        "lives": lives_data,
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Bob in SnakeWorld</title>
<style>
  :root {
    --bg: #f8fafc;
    --card: #ffffff;
    --arena: #f1f5f9;
    --border: #cbd5e1;
    --text: #0f172a;
    --muted: #64748b;
    --blue: #0284c7;
    --amber: #d97706;
    --green: #059669;
    --red: #dc2626;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 20px 26px;
    background: var(--bg); color: var(--text);
    font-family: "Segoe UI", Arial, sans-serif;
  }
  .header {
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid var(--border); padding-bottom: 12px; margin-bottom: 18px;
    flex-wrap: wrap; gap: 10px;
  }
  h1 { margin: 0; font-size: 24px; color: var(--text); }
  .sub { font-size: 13px; color: var(--muted); margin-top: 2px; }
  .badge-note {
    font-size: 12px; color: var(--muted); background: var(--card);
    border: 1px solid var(--border); border-radius: 8px; padding: 7px 12px;
    font-family: Consolas, monospace;
  }

  .main {
    display: grid; grid-template-columns: 512px 1fr; gap: 20px; align-items: start;
    max-width: 1280px; margin: 0 auto;
  }
  .card {
    background: var(--card); border: 1px solid var(--border);
    border-radius: 12px; padding: 16px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
  }
  .top-bar {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 10px; font-size: 13px; font-weight: 700;
  }
  .status-pill {
    padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600;
    background: #e0f2fe; color: #0369a1;
  }
  .status-pill.dead { background: #fee2e2; color: #b91c1c; }

  canvas#grid {
    display: block; width: 480px; height: 480px;
    background: var(--arena); border: 2px solid #94a3b8; border-radius: 10px;
  }
  .legend {
    display: flex; gap: 14px; font-size: 12px; color: var(--muted);
    margin-top: 10px; flex-wrap: wrap;
  }
  .dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 5px; }

  .controls { margin-top: 12px; display: flex; flex-direction: column; gap: 10px; }
  input[type=range] { width: 100%; accent-color: var(--blue); cursor: pointer; }
  .btn-row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  button, select {
    background: #ffffff; color: var(--text); border: 1px solid var(--border);
    border-radius: 7px; padding: 6px 12px; font-size: 13px; font-weight: 600; cursor: pointer;
  }
  button:hover { border-color: var(--blue); }
  button.primary { background: var(--blue); border-color: var(--blue); color: #ffffff; }
  label.chk { font-size: 12.5px; color: var(--text); cursor: pointer; display: flex; align-items: center; gap: 5px; }

  .right-col { display: flex; flex-direction: column; gap: 16px; }
  .stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
  .stat {
    background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 12px;
  }
  .stat-lbl { font-size: 11.5px; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.6px; }
  .stat-val { font-size: 24px; font-weight: 700; font-family: Consolas, monospace; margin-top: 4px; }
  .meter-bg { height: 8px; background: #e2e8f0; border-radius: 999px; margin-top: 8px; overflow: hidden; }
  .meter-fill { height: 100%; border-radius: 999px; transition: width 0.08s; }

  .life-row {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 10px; gap: 10px; flex-wrap: wrap;
  }
  canvas#livesChart {
    width: 100%; height: 220px; display: block;
    background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; cursor: pointer;
  }
  .hint { font-size: 12px; color: var(--muted); margin-top: 8px; }
</style>
</head>
<body>
  <div class="header">
    <div>
      <h1>Bob in SnakeWorld</h1>
      <div class="sub">Watch Bob explore, eat apples, die, and respawn — keeping everything he learned across lives.</div>
    </div>
    <div class="badge-note" id="paramNote"></div>
  </div>

  <div class="main">
    <div class="card">
      <div class="top-bar">
        <span id="stepText">Life 1 / 20 · Step 1</span>
        <span class="status-pill" id="statusPill">Alive</span>
      </div>
      <canvas id="grid" width="480" height="480"></canvas>
      <div class="legend">
        <span><span class="dot" style="background:#0284c7"></span>Bob</span>
        <span><span class="dot" style="background:#ef4444"></span>Apple</span>
        <span><span class="dot" style="background:#10b981"></span>Ray sees Apple</span>
        <span><span class="dot" style="background:#f59e0b"></span>Ray sees Body</span>
        <span><span class="dot" style="background:#94a3b8"></span>Ray sees Wall</span>
      </div>
      <div class="controls">
        <input type="range" id="scrubber" min="0" max="0" value="0"/>
        <div class="btn-row">
          <button class="primary" id="playBtn">Pause</button>
          <button id="prevBtn">◀</button>
          <button id="nextBtn">▶</button>
          <select id="speedSel">
            <option value="4">4 fps</option>
            <option value="10" selected>10 fps</option>
            <option value="20">20 fps</option>
            <option value="40">40 fps</option>
          </select>
          <label class="chk" style="margin-left:auto;"><input type="checkbox" id="autoRespawn" checked/> Auto-respawn</label>
          <label class="chk"><input type="checkbox" id="showRays" checked/> Rays</label>
        </div>
      </div>
    </div>

    <div class="right-col">
      <div class="card">
        <div class="top-bar">
          <span>RIGHT NOW</span>
          <span id="actionBadge" style="font-family:Consolas,monospace;color:var(--blue);">Action: Straight</span>
        </div>
        <div class="stats-grid">
          <div class="stat">
            <div class="stat-lbl">Life</div>
            <div class="stat-val" id="valLife">1 / 20</div>
          </div>
          <div class="stat">
            <div class="stat-lbl">Apples Eaten</div>
            <div class="stat-val" id="valApples" style="color:var(--green);">0</div>
          </div>
          <div class="stat">
            <div class="stat-lbl">Total Steps</div>
            <div class="stat-val" id="valSteps">1</div>
          </div>
        </div>

        <div class="stats-grid" style="grid-template-columns: 1fr 1fr; margin-top: 12px;">
          <div class="stat">
            <div class="stat-lbl">Hunger (<span id="hungerNum">0.30</span>)</div>
            <div class="meter-bg"><div class="meter-fill" id="hungerBar" style="width:30%;background:var(--red);"></div></div>
          </div>
          <div class="stat">
            <div class="stat-lbl">Curiosity Spark (<span id="lpNum">0.00</span>)</div>
            <div class="meter-bg"><div class="meter-fill" id="lpBar" style="width:0%;background:var(--green);"></div></div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="life-row">
          <span style="font-size:13px;font-weight:700;">PROGRESS ACROSS LIVES (CLICK A BAR TO JUMP)</span>
          <select id="lifeSelect"></select>
        </div>
        <canvas id="livesChart" width="680" height="220"></canvas>
        <div class="hint">Each bar shows how many steps Bob survived in that life; numbers above bars show apples eaten.</div>
      </div>
    </div>
  </div>

<script>
const DATA = __SNAKE_DATA__;

document.getElementById("paramNote").textContent =
  `Shared Brain: ${DATA.params.shared.toLocaleString()} params · Snake Body: ${DATA.params.body.toLocaleString()} · No reset between lives`;

const ACT_NAMES = ["Turn Left", "Straight", "Turn Right"];
const gridCanvas = document.getElementById("grid");
const ctx = gridCanvas.getContext("2d");
const livesCanvas = document.getElementById("livesChart");
const lctx = livesCanvas.getContext("2d");

const scrubber = document.getElementById("scrubber");
const playBtn = document.getElementById("playBtn");
const speedSel = document.getElementById("speedSel");
const autoRespawnChk = document.getElementById("autoRespawn");
const showRaysChk = document.getElementById("showRays");
const lifeSelect = document.getElementById("lifeSelect");

let curLifeIdx = 0;
let curFrameIdx = 0;
let playing = true;
let timer = null;
let respawnTimeout = null;

// Populate life dropdown
DATA.lives.forEach((lf, i) => {
  const opt = document.createElement("option");
  opt.value = i;
  opt.textContent = `Life ${lf.life}: ${lf.steps} steps, ${lf.apples_eaten} apples (${lf.death_reason})`;
  lifeSelect.appendChild(opt);
});

function clearTimers() {
  if (timer) { clearInterval(timer); timer = null; }
  if (respawnTimeout) { clearTimeout(respawnTimeout); respawnTimeout = null; }
}

function selectLife(idx, startAtEnd = false) {
  curLifeIdx = (idx + DATA.lives.length) % DATA.lives.length;
  const lf = DATA.lives[curLifeIdx];
  curFrameIdx = startAtEnd ? Math.max(0, lf.frames.length - 1) : 0;
  scrubber.max = Math.max(0, lf.frames.length - 1);
  scrubber.value = curFrameIdx;
  lifeSelect.value = curLifeIdx;
  renderFrame();
}

function renderGrid(frame) {
  const N = DATA.size;
  const W = gridCanvas.width;
  const cell = W / N;

  ctx.fillStyle = "#f1f5f9";
  ctx.fillRect(0, 0, W, W);

  // Crisp grid lines
  ctx.strokeStyle = "#cbd5e1";
  ctx.lineWidth = 1;
  for (let i = 0; i <= N; i++) {
    ctx.beginPath(); ctx.moveTo(i * cell, 0); ctx.lineTo(i * cell, W); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i * cell); ctx.lineTo(W, i * cell); ctx.stroke();
  }

  const [hr, hc] = frame.snake[0];
  const hx = (hc + 0.5) * cell;
  const hy = (hr + 0.5) * cell;

  // Vision rays
  if (showRaysChk.checked && frame.rays) {
    frame.rays.forEach(([rr, rc, kind]) => {
      const tx = (rc + 0.5) * cell;
      const ty = (rr + 0.5) * cell;
      ctx.beginPath();
      ctx.moveTo(hx, hy);
      ctx.lineTo(tx, ty);
      if (kind === "apple") { ctx.strokeStyle = "rgba(16, 185, 129, 0.85)"; ctx.lineWidth = 2.4; }
      else if (kind === "body") { ctx.strokeStyle = "rgba(245, 158, 11, 0.75)"; ctx.lineWidth = 2.0; }
      else { ctx.strokeStyle = "rgba(148, 163, 184, 0.45)"; ctx.lineWidth = 1.2; }
      ctx.stroke();
    });
  }

  // Apples
  frame.apples.forEach(([ar, ac]) => {
    const ax = (ac + 0.5) * cell;
    const ay = (ar + 0.5) * cell;
    ctx.fillStyle = "#ef4444";
    ctx.beginPath(); ctx.arc(ax, ay, cell * 0.32, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#fecaca";
    ctx.beginPath(); ctx.arc(ax - cell * 0.08, ay - cell * 0.08, cell * 0.09, 0, Math.PI * 2); ctx.fill();
  });

  // Snake segments
  for (let i = frame.snake.length - 1; i >= 0; i--) {
    const [r, c] = frame.snake[i];
    const pad = i === 0 ? 4 : 6;
    ctx.fillStyle = i === 0 ? "#0284c7" : "#38bdf8";
    ctx.beginPath();
    ctx.roundRect(c * cell + pad, r * cell + pad, cell - 2 * pad, cell - 2 * pad, 8);
    ctx.fill();
  }

  // Eyes / heading dot on head
  const dirs = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const [dx, dy] = dirs[frame.heading];
  ctx.fillStyle = "#ffffff";
  ctx.beginPath();
  ctx.arc(hx + dx * cell * 0.18, hy + dy * cell * 0.18, 5, 0, Math.PI * 2);
  ctx.fill();
}

function renderLivesChart() {
  const W = livesCanvas.width, H = livesCanvas.height;
  lctx.fillStyle = "#f8fafc";
  lctx.fillRect(0, 0, W, H);

  const maxSteps = Math.max(40, ...DATA.lives.map(l => l.steps));
  const n = DATA.lives.length;
  const slot = (W - 24) / n;

  DATA.lives.forEach((lf, i) => {
    const bh = Math.max(4, (lf.steps / maxSteps) * (H - 48));
    const x = 12 + i * slot + 3;
    const bw = Math.max(10, slot - 6);
    const y = H - 24 - bh;

    lctx.fillStyle = i === curLifeIdx ? "#d97706" : "#38bdf8";
    lctx.fillRect(x, y, bw, bh);

    lctx.fillStyle = "#475569";
    lctx.font = "11px Consolas, monospace";
    lctx.textAlign = "center";
    lctx.fillText(lf.life, x + bw / 2, H - 8);

    if (lf.apples_eaten > 0) {
      lctx.fillStyle = "#059669";
      lctx.font = "bold 11px Consolas, monospace";
      lctx.fillText(lf.apples_eaten + "🍎", x + bw / 2, Math.max(14, y - 5));
    }
  });
}

function renderFrame() {
  const lf = DATA.lives[curLifeIdx];
  const f = lf.frames[curFrameIdx];
  if (!f) return;

  const isLast = curFrameIdx === lf.frames.length - 1;
  document.getElementById("stepText").textContent = `Life ${lf.life} / ${DATA.lives.length} · Step ${f.step} / ${lf.steps}`;

  const pill = document.getElementById("statusPill");
  if (isLast) {
    pill.className = "status-pill dead";
    pill.textContent = autoRespawnChk.checked
      ? `Died (${lf.death_reason}) → Spawning next...`
      : `Died (${lf.death_reason})`;
  } else {
    pill.className = "status-pill";
    pill.textContent = "Alive";
  }

  document.getElementById("actionBadge").textContent = `Action: ${ACT_NAMES[f.action]}`;
  document.getElementById("valLife").textContent = `${lf.life} / ${DATA.lives.length}`;
  document.getElementById("valApples").textContent = f.apples_eaten;
  document.getElementById("valSteps").textContent = f.step;

  document.getElementById("hungerNum").textContent = f.hunger.toFixed(2);
  document.getElementById("hungerBar").style.width = `${Math.min(100, Math.round(f.hunger * 100))}%`;

  const lpVal = Math.max(0, f.lp_sig);
  document.getElementById("lpNum").textContent = lpVal.toFixed(2);
  document.getElementById("lpBar").style.width = `${Math.min(100, Math.round((lpVal / 2.5) * 100))}%`;

  renderGrid(f);
  renderLivesChart();
}

function startPlaybackLoop() {
  clearTimers();
  if (!playing) return;
  const fps = parseInt(speedSel.value, 10) || 10;
  timer = setInterval(() => {
    const lf = DATA.lives[curLifeIdx];
    if (curFrameIdx < lf.frames.length - 1) {
      curFrameIdx++;
      scrubber.value = curFrameIdx;
      renderFrame();
    } else if (autoRespawnChk.checked) {
      clearTimers();
      const pauseMs = fps >= 20 ? 150 : 350;
      respawnTimeout = setTimeout(() => {
        if (!playing) return;
        selectLife(curLifeIdx + 1, false);
        startPlaybackLoop();
      }, pauseMs);
    } else {
      playing = false;
      playBtn.textContent = "Play";
      clearTimers();
    }
  }, Math.round(1000 / fps));
}

playBtn.onclick = () => {
  playing = !playing;
  playBtn.textContent = playing ? "Pause" : "Play";
  if (playing) {
    const lf = DATA.lives[curLifeIdx];
    if (curFrameIdx >= lf.frames.length - 1) {
      selectLife(curLifeIdx + 1, false);
    }
    startPlaybackLoop();
  } else {
    clearTimers();
  }
};

document.getElementById("prevBtn").onclick = () => {
  playing = false; playBtn.textContent = "Play"; clearTimers();
  if (curFrameIdx > 0) { curFrameIdx--; scrubber.value = curFrameIdx; renderFrame(); }
};
document.getElementById("nextBtn").onclick = () => {
  playing = false; playBtn.textContent = "Play"; clearTimers();
  const lf = DATA.lives[curLifeIdx];
  if (curFrameIdx < lf.frames.length - 1) { curFrameIdx++; scrubber.value = curFrameIdx; renderFrame(); }
  else { selectLife(curLifeIdx + 1, false); }
};
scrubber.oninput = () => { curFrameIdx = parseInt(scrubber.value, 10); renderFrame(); };
speedSel.onchange = () => { if (playing) startPlaybackLoop(); };
showRaysChk.onchange = renderFrame;
lifeSelect.onchange = () => { selectLife(parseInt(lifeSelect.value, 10), false); };

livesCanvas.onclick = (e) => {
  const rect = livesCanvas.getBoundingClientRect();
  const x = (e.clientX - rect.left) * (livesCanvas.width / rect.width);
  const slot = (livesCanvas.width - 24) / DATA.lives.length;
  const idx = Math.floor((x - 12) / slot);
  if (idx >= 0 && idx < DATA.lives.length) selectLife(idx, false);
};

selectLife(0, false);
startPlaybackLoop();
</script>
</body>
</html>
"""


def main() -> None:
    data = collect_snake_run()
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    html_text = HTML_TEMPLATE.replace("__SNAKE_DATA__", json.dumps(data, separators=(",", ":")))
    OUT_HTML.write_text(html_text, encoding="utf-8")

    print(f"Wrote {OUT_HTML}")
    print(f"Params: shared={data['params']['shared']} body={data['params']['body']} total={data['params']['total']}")
    for lf in data["lives"]:
        print(
            f"Life {lf['life']:2d}: steps={lf['steps']:3d}, apples={lf['apples_eaten']:2d}, "
            f"reason={lf['death_reason']}"
        )


if __name__ == "__main__":
    main()
