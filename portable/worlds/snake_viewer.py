"""Generate a self-contained interactive HTML5 viewer showing the unchanged
Curiosity v1.1 Bob living and learning across consecutive lives in `SnakeWorld`.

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
from portable.body import check_obs, felt
from portable.config import Config
from portable.worlds.snake import SnakeWorld

OUT_HTML = ROOT / "portable" / "output" / "snake_viewer" / "bob_snake_watch.html"


def collect_snake_run(
    seed: int = 42,
    n_lives: int = 12,
    life_steps: int = 600,
    size: int = 10,
    n_apples: int = 2,
) -> dict:
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(seed))
    world = SnakeWorld(size=size, n_apples=n_apples, life=life_steps)
    agent.attach(world)
    bundle = agent._bundles[agent._attached_id]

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
        lp_sum = 0.0
        felt_sum = 0.0
        err_sum = 0.0
        steps = 0

        while True:
            # Capture pre-action state + live LP bonuses before acting
            bonuses = [
                round(float(bundle.lp.bonus(agent.region, a)), 4)
                if agent.region is not None
                else 0.0
                for a in range(world.n_actions)
            ]
            pre_snake = [list(pt) for pt in world.snake]
            pre_heading = int(world.heading)
            pre_apples = [list(pt) for pt in world.apples]
            pre_rays = [
                [int(r), int(c), kind, int(dist)]
                for (r, c, kind, dist) in world.last_ray_hits
            ]

            a = int(agent.act(obs))
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)

            steps += 1
            lp_sig = float(agent.last_lp_sig)
            err_m = float(agent.last_err_m)
            hunger_after = float(obs2.needs[0])
            felt_after = float(felt(obs2.needs))

            lp_sum += lp_sig
            felt_sum += felt_after
            err_sum += err_m

            frames.append(
                {
                    "step": steps,
                    "snake": pre_snake,
                    "heading": pre_heading,
                    "apples": pre_apples,
                    "rays": pre_rays,
                    "action": a,
                    "bonuses": bonuses,
                    "hunger": round(hunger_after, 4),
                    "felt": round(felt_after, 4),
                    "lp_sig": round(lp_sig, 4),
                    "err_m": round(err_m, 4),
                    "region": int(agent.region) if agent.region is not None else -1,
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
                "lp_sum": round(lp_sum, 3),
                "mean_felt": round(felt_sum / steps, 4) if steps else 0.0,
                "mean_err": round(err_sum / steps, 4) if steps else 0.0,
                "frames": frames,
            }
        )

    return {
        "seed": seed,
        "size": size,
        "n_apples": n_apples,
        "life_limit": life_steps,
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
<title>Bob in SnakeWorld — Portable Brain (Curiosity v1.1)</title>
<style>
  :root {
    --bg: #0b0f15;
    --panel: #111722;
    --panel2: #0e141e;
    --border: #263447;
    --text: #e2e8f0;
    --muted: #94a3b8;
    --amber: #f59e0b;
    --blue: #38bdf8;
    --green: #34d399;
    --red: #f87171;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 18px 22px;
    background: var(--bg); color: var(--text);
    font-family: "Segoe UI", Arial, sans-serif;
  }
  .header {
    display: flex; justify-content: space-between; align-items: flex-end;
    border-bottom: 1px solid var(--border); padding-bottom: 12px; margin-bottom: 16px;
  }
  .eyebrow { font-size: 11px; letter-spacing: 1.8px; color: var(--muted); font-weight: 700; }
  h1 { margin: 4px 0 2px 0; font-size: 24px; }
  .sub { font-size: 13px; color: var(--muted); }
  .pills { display: flex; gap: 8px; flex-wrap: wrap; }
  .pill {
    padding: 5px 10px; border-radius: 6px; font-size: 12px; font-weight: 600;
    font-family: Consolas, monospace; background: var(--panel); border: 1px solid var(--border);
  }
  .pill.amber { border-color: var(--amber); color: #fde68a; }
  .pill.blue { border-color: var(--blue); color: #bae6fd; }
  .pill.green { border-color: var(--green); color: #a7f3d0; }

  .main {
    display: grid; grid-template-columns: 490px 1fr; gap: 18px; align-items: start;
  }
  .card {
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 14px;
  }
  .card-title {
    font-size: 12px; letter-spacing: 1.4px; font-weight: 700; color: var(--muted);
    margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center;
  }
  canvas#grid {
    display: block; width: 460px; height: 460px; background: #090d13;
    border: 1px solid #2b3a4f; border-radius: 8px;
  }
  .controls {
    margin-top: 12px; display: flex; flex-direction: column; gap: 10px;
  }
  .btn-row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  button, select {
    background: #172131; color: var(--text); border: 1px solid #334155;
    border-radius: 6px; padding: 6px 11px; font-size: 12.5px; font-weight: 600; cursor: pointer;
  }
  button:hover { border-color: var(--blue); }
  button.primary { background: #0c2d48; border-color: var(--blue); color: #e0f2fe; }
  input[type=range] { width: 100%; accent-color: var(--amber); }
  .legend-row {
    display: flex; gap: 12px; font-size: 11.5px; color: var(--muted); margin-top: 6px; flex-wrap: wrap;
  }
  .dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 4px; }

  .right-col { display: flex; flex-direction: column; gap: 14px; }
  .stats-grid {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;
  }
  .stat-box {
    background: var(--panel2); border: 1px solid #233044; border-radius: 8px; padding: 10px;
  }
  .stat-label { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.8px; }
  .stat-val { font-size: 20px; font-weight: 700; font-family: Consolas, monospace; margin-top: 3px; }

  .actions-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 6px; }
  .act-card {
    background: var(--panel2); border: 1px solid #253347; border-radius: 8px; padding: 10px;
    transition: border-color 0.1s;
  }
  .act-card.chosen { border-color: var(--amber); background: #1e170c; }
  .act-head { display: flex; justify-content: space-between; font-size: 12.5px; font-weight: 700; }
  .act-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
  .bar-bg { height: 7px; background: #1e293b; border-radius: 4px; margin-top: 8px; overflow: hidden; }
  .bar-fill { height: 100%; background: var(--green); }

  .charts-row { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  canvas.mini {
    width: 100%; height: 120px; display: block; background: var(--panel2);
    border: 1px solid #233044; border-radius: 8px;
  }
  .life-pills { display: flex; gap: 6px; flex-wrap: wrap; }
  .life-btn {
    padding: 5px 9px; border-radius: 6px; font-size: 11.5px; font-family: Consolas, monospace;
    background: var(--panel2); border: 1px solid #29384d; color: var(--muted); cursor: pointer;
  }
  .life-btn.active { border-color: var(--amber); color: #fef3c7; background: #261c0d; }
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="eyebrow">MIND LAB · PORTABLE BRAIN · CURIOSITY v1.1 IN SNAKEWORLD (ZERO BRAIN EDITS)</div>
      <h1>Bob Living in SnakeWorld</h1>
      <div class="sub">Unchanged 6,777-param Shared Brain + blank Snake Body Interface (24 ray senses, 1 hunger need, 3 anonymous actions).</div>
    </div>
    <div class="pills">
      <span class="pill amber" id="pillShared">Shared: 6,777</span>
      <span class="pill blue" id="pillBody">Snake Body: 0</span>
      <span class="pill green" id="pillTotal">Total: 0</span>
    </div>
  </div>

  <div class="main">
    <div class="card">
      <div class="card-title">
        <span>SNAKEWORLD (10×10 · EGOCENTRIC RAYS)</span>
        <span id="stepBadge" style="font-family:Consolas,monospace;color:#e2e8f0;">Step 0 / 0</span>
      </div>
      <canvas id="grid" width="460" height="460"></canvas>
      <div class="legend-row">
        <span><span class="dot" style="background:#38bdf8"></span>Snake Head/Body</span>
        <span><span class="dot" style="background:#f87171"></span>Apple (eases hunger)</span>
        <span><span class="dot" style="background:#34d399"></span>Ray: Apple</span>
        <span><span class="dot" style="background:#f59e0b"></span>Ray: Body</span>
        <span><span class="dot" style="background:#64748b"></span>Ray: Wall</span>
      </div>
      <div class="controls">
        <input type="range" id="scrubber" min="0" max="0" value="0"/>
        <div class="btn-row">
          <button class="primary" id="playBtn">Play</button>
          <button id="prevBtn">◀ Step</button>
          <button id="nextBtn">Step ▶</button>
          <select id="speedSel">
            <option value="2">2 fps</option>
            <option value="6" selected>6 fps</option>
            <option value="15">15 fps</option>
            <option value="30">30 fps</option>
          </select>
          <label style="font-size:12px;color:var(--muted);margin-left:auto;cursor:pointer;">
            <input type="checkbox" id="showRays" checked/> Show 8 rays
          </label>
        </div>
      </div>
    </div>

    <div class="right-col">
      <div class="card">
        <div class="card-title">
          <span>SELECT LIFE (BRAIN PERSISTS ACROSS ALL LIVES — NO RESET)</span>
          <span id="lifeSummary" style="font-family:Consolas,monospace;color:#fde68a;"></span>
        </div>
        <div class="life-pills" id="lifePills"></div>
      </div>

      <div class="card">
        <div class="card-title"><span>LIVE BRAIN &amp; BODY STATE</span><span id="regionLabel" style="font-family:Consolas,monospace;"></span></div>
        <div class="stats-grid">
          <div class="stat-box">
            <div class="stat-label">Hunger Need</div>
            <div class="stat-val" id="valHunger" style="color:#fca5a5;">0.00</div>
          </div>
          <div class="stat-box">
            <div class="stat-label">Apples Eaten</div>
            <div class="stat-val" id="valApples" style="color:#34d399;">0</div>
          </div>
          <div class="stat-box">
            <div class="stat-label">Curiosity (LP)</div>
            <div class="stat-val" id="valLp" style="color:#6ee7b7;">0.000</div>
          </div>
          <div class="stat-box">
            <div class="stat-label">Model Error</div>
            <div class="stat-val" id="valErr" style="color:#fde68a;">0.000</div>
          </div>
        </div>

        <div class="actions-row" id="actionsRow"></div>
      </div>

      <div class="charts-row">
        <div class="card">
          <div class="card-title"><span>HUNGER &amp; CURIOSITY THIS LIFE</span></div>
          <canvas class="mini" id="traceCanvas" width="440" height="120"></canvas>
        </div>
        <div class="card">
          <div class="card-title"><span>STEPS &amp; APPLES ACROSS LIVES 1–12</span></div>
          <canvas class="mini" id="livesCanvas" width="440" height="120"></canvas>
        </div>
      </div>
    </div>
  </div>

<script>
const DATA = __SNAKE_DATA__;

document.getElementById("pillShared").textContent = "Shared: " + DATA.params.shared.toLocaleString();
document.getElementById("pillBody").textContent = "Snake Body: " + DATA.params.body.toLocaleString();
document.getElementById("pillTotal").textContent = "Total: " + DATA.params.total.toLocaleString();

let curLifeIdx = 0;
let curFrameIdx = 0;
let playing = false;
let timer = null;

const gridCanvas = document.getElementById("grid");
const ctx = gridCanvas.getContext("2d");
const scrubber = document.getElementById("scrubber");
const playBtn = document.getElementById("playBtn");
const speedSel = document.getElementById("speedSel");
const showRaysChk = document.getElementById("showRays");

const ACT_NAMES = ["Action 0 (Left)", "Action 1 (Straight)", "Action 2 (Right)"];

function buildLifePills() {
  const wrap = document.getElementById("lifePills");
  wrap.innerHTML = "";
  DATA.lives.forEach((lf, idx) => {
    const b = document.createElement("button");
    b.className = "life-btn" + (idx === curLifeIdx ? " active" : "");
    b.textContent = `L${lf.life}: ${lf.steps}st · ${lf.apples_eaten}🍎 (${lf.death_reason})`;
    b.onclick = () => selectLife(idx);
    wrap.appendChild(b);
  });
}

function selectLife(idx) {
  curLifeIdx = idx;
  curFrameIdx = 0;
  const lf = DATA.lives[curLifeIdx];
  scrubber.max = Math.max(0, lf.frames.length - 1);
  scrubber.value = 0;
  buildLifePills();
  renderFrame();
}

function renderGrid(frame) {
  const N = DATA.size;
  const W = gridCanvas.width;
  const cell = W / N;
  ctx.fillStyle = "#090d13";
  ctx.fillRect(0, 0, W, W);

  // Grid lines
  ctx.strokeStyle = "#192231";
  ctx.lineWidth = 1;
  for (let i = 0; i <= N; i++) {
    ctx.beginPath(); ctx.moveTo(i * cell, 0); ctx.lineTo(i * cell, W); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, i * cell); ctx.lineTo(W, i * cell); ctx.stroke();
  }

  const [hr, hc] = frame.snake[0];
  const hx = (hc + 0.5) * cell;
  const hy = (hr + 0.5) * cell;

  // 8 egocentric rays
  if (showRaysChk.checked && frame.rays) {
    frame.rays.forEach(([rr, rc, kind, dist]) => {
      const tx = (rc + 0.5) * cell;
      const ty = (rr + 0.5) * cell;
      ctx.beginPath();
      ctx.moveTo(hx, hy);
      ctx.lineTo(tx, ty);
      if (kind === "apple") { ctx.strokeStyle = "rgba(52, 211, 153, 0.75)"; ctx.lineWidth = 2.2; }
      else if (kind === "body") { ctx.strokeStyle = "rgba(245, 158, 11, 0.65)"; ctx.lineWidth = 1.8; }
      else { ctx.strokeStyle = "rgba(100, 116, 139, 0.35)"; ctx.lineWidth = 1.2; }
      ctx.stroke();
    });
  }

  // Apples
  frame.apples.forEach(([ar, ac]) => {
    const ax = (ac + 0.5) * cell;
    const ay = (ar + 0.5) * cell;
    ctx.fillStyle = "rgba(248, 113, 113, 0.22)";
    ctx.beginPath(); ctx.arc(ax, ay, cell * 0.42, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#f87171";
    ctx.beginPath(); ctx.arc(ax, ay, cell * 0.28, 0, Math.PI * 2); ctx.fill();
  });

  // Snake body (tail -> head)
  for (let i = frame.snake.length - 1; i >= 0; i--) {
    const [r, c] = frame.snake[i];
    const pad = i === 0 ? 4 : 6;
    ctx.fillStyle = i === 0 ? "#38bdf8" : "#0ea5e9";
    ctx.globalAlpha = i === 0 ? 1.0 : Math.max(0.45, 0.9 - i * 0.04);
    ctx.beginPath();
    ctx.roundRect(c * cell + pad, r * cell + pad, cell - 2 * pad, cell - 2 * pad, 6);
    ctx.fill();
  }
  ctx.globalAlpha = 1.0;

  // Heading indicator on head
  const dirs = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const [dx, dy] = dirs[frame.heading];
  ctx.fillStyle = "#082f49";
  ctx.beginPath();
  ctx.arc(hx + dx * cell * 0.16, hy + dy * cell * 0.16, 4.2, 0, Math.PI * 2);
  ctx.fill();
}

function renderTrace(lf) {
  const c = document.getElementById("traceCanvas");
  const g = c.getContext("2d");
  const W = c.width, H = c.height;
  g.fillStyle = "#0e141e"; g.fillRect(0, 0, W, H);
  const frames = lf.frames;
  if (!frames.length) return;

  // Hunger line (red)
  g.strokeStyle = "#f87171"; g.lineWidth = 1.8; g.beginPath();
  frames.forEach((f, i) => {
    const x = (i / Math.max(1, frames.length - 1)) * (W - 12) + 6;
    const y = H - 10 - f.hunger * (H - 22);
    if (i === 0) g.moveTo(x, y); else g.lineTo(x, y);
  });
  g.stroke();

  // LP signal spikes (green)
  const maxLp = Math.max(0.5, ...frames.map(f => f.lp_sig));
  g.strokeStyle = "#34d399"; g.lineWidth = 1.4; g.beginPath();
  frames.forEach((f, i) => {
    const x = (i / Math.max(1, frames.length - 1)) * (W - 12) + 6;
    const y = H - 10 - (Math.max(0, f.lp_sig) / maxLp) * (H - 22);
    if (i === 0) g.moveTo(x, y); else g.lineTo(x, y);
  });
  g.stroke();

  // Playhead
  const px = (curFrameIdx / Math.max(1, frames.length - 1)) * (W - 12) + 6;
  g.strokeStyle = "#fbbf24"; g.lineWidth = 1.5;
  g.beginPath(); g.moveTo(px, 4); g.lineTo(px, H - 4); g.stroke();
}

function renderLivesChart() {
  const c = document.getElementById("livesCanvas");
  const g = c.getContext("2d");
  const W = c.width, H = c.height;
  g.fillStyle = "#0e141e"; g.fillRect(0, 0, W, H);
  const maxSteps = Math.max(50, ...DATA.lives.map(l => l.steps));
  const n = DATA.lives.length;
  const slot = (W - 20) / n;
  DATA.lives.forEach((lf, i) => {
    const bh = (lf.steps / maxSteps) * (H - 32);
    const x = 10 + i * slot + 4;
    const bw = Math.max(8, slot - 8);
    g.fillStyle = i === curLifeIdx ? "#f59e0b" : "#38bdf8";
    g.globalAlpha = i === curLifeIdx ? 0.95 : 0.45;
    g.fillRect(x, H - 18 - bh, bw, bh);
    g.globalAlpha = 1.0;
    g.fillStyle = "#cbd5e1";
    g.font = "10px Consolas, monospace";
    g.textAlign = "center";
    g.fillText("L" + lf.life, x + bw / 2, H - 5);
    if (lf.apples_eaten > 0) {
      g.fillStyle = "#34d399";
      g.fillText(lf.apples_eaten + "🍎", x + bw / 2, Math.max(12, H - 22 - bh));
    }
  });
}

function renderFrame() {
  const lf = DATA.lives[curLifeIdx];
  const f = lf.frames[curFrameIdx];
  if (!f) return;

  document.getElementById("stepBadge").textContent = `Step ${f.step} / ${lf.steps} (${lf.death_reason})`;
  document.getElementById("lifeSummary").textContent =
    `Steps: ${lf.steps} · Apples: ${lf.apples_eaten} · LP sum: ${lf.lp_sum} · Mean felt: ${lf.mean_felt}`;
  document.getElementById("regionLabel").textContent = f.region >= 0 ? `LP Region: ${f.region}` : "LP Region: —";
  document.getElementById("valHunger").textContent = f.hunger.toFixed(3);
  document.getElementById("valApples").textContent = f.apples_eaten;
  document.getElementById("valLp").textContent = f.lp_sig.toFixed(3);
  document.getElementById("valErr").textContent = f.err_m.toFixed(4);

  const actWrap = document.getElementById("actionsRow");
  const maxB = Math.max(0.1, ...f.bonuses);
  actWrap.innerHTML = "";
  for (let a = 0; a < 3; a++) {
    const div = document.createElement("div");
    div.className = "act-card" + (f.action === a ? " chosen" : "");
    const pct = Math.min(100, Math.round((Math.max(0, f.bonuses[a]) / maxB) * 100));
    div.innerHTML = `
      <div class="act-head"><span>${ACT_NAMES[a]}</span><span>${f.action === a ? "CHOSEN" : ""}</span></div>
      <div class="act-sub">Curiosity bonus: ${f.bonuses[a].toFixed(3)}</div>
      <div class="bar-bg"><div class="bar-fill" style="width:${pct}%"></div></div>
    `;
    actWrap.appendChild(div);
  }

  renderGrid(f);
  renderTrace(lf);
  renderLivesChart();
}

function togglePlay() {
  playing = !playing;
  playBtn.textContent = playing ? "Pause" : "Play";
  if (timer) { clearInterval(timer); timer = null; }
  if (playing) {
    const fps = parseInt(speedSel.value, 10) || 6;
    timer = setInterval(() => {
      const lf = DATA.lives[curLifeIdx];
      if (curFrameIdx < lf.frames.length - 1) {
        curFrameIdx++;
        scrubber.value = curFrameIdx;
        renderFrame();
      } else {
        togglePlay();
      }
    }, Math.round(1000 / fps));
  }
}

playBtn.onclick = togglePlay;
document.getElementById("prevBtn").onclick = () => {
  if (curFrameIdx > 0) { curFrameIdx--; scrubber.value = curFrameIdx; renderFrame(); }
};
document.getElementById("nextBtn").onclick = () => {
  const lf = DATA.lives[curLifeIdx];
  if (curFrameIdx < lf.frames.length - 1) { curFrameIdx++; scrubber.value = curFrameIdx; renderFrame(); }
};
scrubber.oninput = () => { curFrameIdx = parseInt(scrubber.value, 10); renderFrame(); };
speedSel.onchange = () => { if (playing) { togglePlay(); togglePlay(); } };
showRaysChk.onchange = renderFrame;

selectLife(0);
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
            f"reason={lf['death_reason']:<8}, lp_sum={lf['lp_sum']:6.2f}, mean_felt={lf['mean_felt']:.4f}"
        )


if __name__ == "__main__":
    main()
