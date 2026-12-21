"""Generate a self-contained, bright, simple interactive HTML5 viewer showing
Candidate B (`candidate/death-value-v1-2`) in `SnakeWorld` with TWO real runs:
  1. Typical Run (default): median fresh validation seed (seed=208, 80 lives)
  2. 30-Apple Highlight: seed=107 (80 lives, peaking at 30 apples in Life 65)

Usage:
    python portable/worlds/snake_viewer.py
"""

from __future__ import annotations

import argparse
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

OUT_HTML = Path(r"D:\mindlab\portable\output\snake_viewer\bob_snake_watch.html")


def collect_snake_run(
    seed: int,
    n_lives: int = 80,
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

    best_idx = max(
        range(len(lives_data)),
        key=lambda i: (lives_data[i]["apples_eaten"], lives_data[i]["steps"]),
    )
    l51 = [l for l in lives_data if l["life"] >= 51]
    l51_apples = float(np.mean([l["apples_eaten"] for l in l51])) if l51 else 0.0
    l51_steps = float(np.mean([l["steps"] for l in l51])) if l51 else 0.0

    return {
        "seed": seed,
        "size": size,
        "best_idx": best_idx,
        "l51_apples": round(l51_apples, 2),
        "l51_steps": round(l51_steps, 1),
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
<title>Bob in SnakeWorld (Candidate B)</title>
<style>
  :root {
    --bg: #f8fafc;
    --card: #ffffff;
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
    margin: 0; padding: 18px 24px;
    background: var(--bg); color: var(--text);
    font-family: "Segoe UI", Arial, sans-serif;
  }
  .header {
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid var(--border); padding-bottom: 12px; margin-bottom: 16px;
    flex-wrap: wrap; gap: 10px;
  }
  h1 { margin: 0; font-size: 23px; color: var(--text); }
  .sub { font-size: 13px; color: var(--muted); margin-top: 2px; }
  .mode-bar {
    display: flex; gap: 8px; align-items: center; flex-wrap: wrap;
  }
  .mode-btn {
    padding: 7px 13px; border-radius: 8px; font-size: 13px; font-weight: 700;
    background: var(--card); border: 1.5px solid var(--border); color: var(--text); cursor: pointer;
  }
  .mode-btn.active { background: #0284c7; border-color: #0284c7; color: #ffffff; }
  .mode-btn.highlight.active { background: #d97706; border-color: #d97706; color: #ffffff; }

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
    background: #854d0e; border: 2px solid #78350f; border-radius: 14px;
    box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.25), 0 4px 12px rgba(15, 23, 42, 0.08);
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
    margin-bottom: 10px; gap: 8px; flex-wrap: wrap;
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
      <h1>Bob in SnakeWorld — Candidate B</h1>
      <div class="sub" id="subBanner">Loading...</div>
    </div>
    <div class="mode-bar">
      <button class="mode-btn active" id="btnTypical">Typical Run (Median Seed)</button>
      <button class="mode-btn highlight" id="btnHighlight">30-Apple Highlight (Peak)</button>
    </div>
  </div>

  <div class="main">
    <div class="card">
      <div class="top-bar">
        <span id="stepText">Life 1 / 80 · Step 1</span>
        <span class="status-pill" id="statusPill">Alive</span>
      </div>
      <canvas id="grid" width="480" height="480"></canvas>
      <div class="legend">
        <span><span class="dot" style="background:#15803d"></span>Bob (Snake)</span>
        <span><span class="dot" style="background:#dc2626"></span>Apple</span>
        <span><span class="dot" style="background:#10b981"></span>Ray: Apple</span>
        <span><span class="dot" style="background:#f59e0b"></span>Ray: Body</span>
        <span><span class="dot" style="background:#64748b"></span>Ray: Wall</span>
      </div>
      <div class="controls">
        <input type="range" id="scrubber" min="0" max="0" value="0"/>
        <div class="btn-row">
          <button class="primary" id="playBtn">Pause</button>
          <button id="prevBtn">◀</button>
          <button id="nextBtn">▶</button>
          <select id="speedSel">
            <option value="4">4 fps</option>
            <option value="12" selected>12 fps</option>
            <option value="24">24 fps</option>
            <option value="45">45 fps</option>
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
            <div class="stat-val" id="valLife">1 / 80</div>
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
          <span style="font-size:13px;font-weight:700;">PROGRESS ACROSS 80 LIVES (CLICK A BAR TO JUMP)</span>
          <div style="display:flex;gap:8px;align-items:center;">
            <button id="bestLifeBtn" style="font-size:12px;padding:5px 10px;">Jump to Best Life</button>
            <select id="lifeSelect"></select>
          </div>
        </div>
        <canvas id="livesChart" width="680" height="220"></canvas>
        <div class="hint" id="chartHint"></div>
      </div>
    </div>
  </div>

<script>
const RUNS = __SNAKE_RUNS__;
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
const btnTypical = document.getElementById("btnTypical");
const btnHighlight = document.getElementById("btnHighlight");
const bestLifeBtn = document.getElementById("bestLifeBtn");

let curMode = "typical";
let DATA = RUNS[curMode];
let curLifeIdx = 0;
let curFrameIdx = 0;
let playing = true;
let animId = null;
let lastTickMs = 0;
let stepFrac = 0;
let respawnWaitUntil = 0;
let eatBurst = null;

function stopLoop() {
  if (animId !== null) { cancelAnimationFrame(animId); animId = null; }
}

function populateLives() {
  lifeSelect.innerHTML = "";
  DATA.lives.forEach((lf, i) => {
    const opt = document.createElement("option");
    opt.value = i;
    opt.textContent = `Life ${lf.life}: ${lf.steps} steps, ${lf.apples_eaten} apples (${lf.death_reason})`;
    lifeSelect.appendChild(opt);
  });
  const bestLf = DATA.lives[DATA.best_idx];
  bestLifeBtn.textContent = `Jump to Best (L${bestLf.life}: ${bestLf.apples_eaten}🍎)`;
  if (curMode === "typical") {
    document.getElementById("subBanner").textContent =
      `Typical Run (Median Seed ${DATA.seed}) · Late avg (L51–80): ${DATA.l51_apples} apples, ${DATA.l51_steps} steps · Shared Brain: ${DATA.params.shared.toLocaleString()} params`;
    document.getElementById("chartHint").textContent =
      `Showing median seed ${DATA.seed} (what Bob usually does). Best life in this run: Life ${bestLf.life} (${bestLf.apples_eaten} apples).`;
  } else {
    document.getElementById("subBanner").textContent =
      `30-Apple Highlight (Seed ${DATA.seed} · Not typical) · Late avg (L51–80): ${DATA.l51_apples} apples, ${DATA.l51_steps} steps · Shared Brain: ${DATA.params.shared.toLocaleString()} params`;
    document.getElementById("chartHint").textContent =
      `Highlight run (Seed ${DATA.seed}): Life ${bestLf.life} reached ${bestLf.apples_eaten} apples in ${bestLf.steps} steps.`;
  }
}

function selectMode(mode, jumpBest = false) {
  curMode = mode;
  DATA = RUNS[curMode];
  btnTypical.classList.toggle("active", mode === "typical");
  btnHighlight.classList.toggle("active", mode === "highlight");
  populateLives();
  selectLife(jumpBest ? DATA.best_idx : 0);
}

function selectLife(idx) {
  curLifeIdx = (idx + DATA.lives.length) % DATA.lives.length;
  const lf = DATA.lives[curLifeIdx];
  curFrameIdx = 0;
  stepFrac = 0;
  respawnWaitUntil = 0;
  eatBurst = null;
  scrubber.max = Math.max(0, lf.frames.length - 1);
  scrubber.value = 0;
  lifeSelect.value = curLifeIdx;
  renderFrame(0);
}

function lerp(a, b, t) { return a + (b - a) * t; }

function drawGardenArena(W, pad, N, cell) {
  const wallGrad = ctx.createLinearGradient(0, 0, W, W);
  wallGrad.addColorStop(0, "#92400e");
  wallGrad.addColorStop(1, "#78350f");
  ctx.fillStyle = wallGrad;
  ctx.fillRect(0, 0, W, W);

  ctx.strokeStyle = "rgba(69, 26, 3, 0.45)";
  ctx.lineWidth = 1.5;
  for (let i = 0; i <= N; i++) {
    const p = pad + i * cell;
    ctx.beginPath(); ctx.moveTo(p, 0); ctx.lineTo(p, pad); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(p, W - pad); ctx.lineTo(p, W); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, p); ctx.lineTo(pad, p); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(W - pad, p); ctx.lineTo(W, p); ctx.stroke();
  }

  for (let r = 0; r < N; r++) {
    for (let c = 0; c < N; c++) {
      ctx.fillStyle = (r + c) % 2 === 0 ? "#dcfce7" : "#d1fae5";
      ctx.fillRect(pad + c * cell, pad + r * cell, cell, cell);
      if ((r * 7 + c * 13) % 11 === 0) {
        const gx = pad + (c + 0.25) * cell;
        const gy = pad + (r + 0.72) * cell;
        ctx.strokeStyle = "rgba(22, 163, 74, 0.25)";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(gx, gy); ctx.lineTo(gx - 2, gy - 5);
        ctx.moveTo(gx + 3, gy); ctx.lineTo(gx + 5, gy - 4);
        ctx.stroke();
      }
    }
  }
  ctx.strokeStyle = "rgba(20, 83, 45, 0.28)";
  ctx.lineWidth = 3;
  ctx.strokeRect(pad, pad, N * cell, N * cell);
}

function drawApple(cx, cy, cell) {
  const r = cell * 0.34;
  ctx.fillStyle = "rgba(15, 23, 42, 0.16)";
  ctx.beginPath();
  ctx.ellipse(cx + 2, cy + r * 0.75, r * 0.85, r * 0.38, 0, 0, Math.PI * 2);
  ctx.fill();

  const grad = ctx.createRadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.1, cx, cy, r);
  grad.addColorStop(0, "#fca5a5");
  grad.addColorStop(0.35, "#ef4444");
  grad.addColorStop(1, "#991b1b");
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.arc(cx, cy + 1, r, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeStyle = "#78350f";
  ctx.lineWidth = 2.4;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(cx, cy - r * 0.65);
  ctx.quadraticCurveTo(cx + 2, cy - r * 1.15, cx + 4, cy - r * 1.25);
  ctx.stroke();

  ctx.fillStyle = "#16a34a";
  ctx.beginPath();
  ctx.ellipse(cx + r * 0.32, cy - r * 0.92, r * 0.3, r * 0.14, -0.45, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "rgba(255, 255, 255, 0.55)";
  ctx.beginPath();
  ctx.ellipse(cx - r * 0.28, cy - r * 0.28, r * 0.18, r * 0.1, -0.6, 0, Math.PI * 2);
  ctx.fill();
}

function getInterpolatedSnake(frame, nextFrame, t, pad, cell) {
  const pts = [];
  const curr = frame.snake;
  const nxt = nextFrame ? nextFrame.snake : null;
  if (!nxt || t <= 0) {
    for (let i = 0; i < curr.length; i++) {
      pts.push([pad + (curr[i][1] + 0.5) * cell, pad + (curr[i][0] + 0.5) * cell]);
    }
    return pts;
  }
  pts.push([
    pad + (lerp(curr[0][1], nxt[0][1], t) + 0.5) * cell,
    pad + (lerp(curr[0][0], nxt[0][0], t) + 0.5) * cell,
  ]);
  for (let i = 1; i < curr.length - 1; i++) {
    pts.push([
      pad + (lerp(curr[i][1], nxt[i][1], t) + 0.5) * cell,
      pad + (lerp(curr[i][0], nxt[i][0], t) + 0.5) * cell,
    ]);
  }
  if (curr.length > 1) {
    const lastIdx = curr.length - 1;
    const targetTail = nxt.length > curr.length ? curr[lastIdx] : nxt[lastIdx];
    pts.push([
      pad + (lerp(curr[lastIdx][1], targetTail[1], t) + 0.5) * cell,
      pad + (lerp(curr[lastIdx][0], targetTail[0], t) + 0.5) * cell,
    ]);
  }
  return pts;
}

function renderGrid(frame, nextFrame, t, isDeadFrame) {
  const N = DATA.size;
  const W = gridCanvas.width;
  const pad = 16;
  const cell = (W - 2 * pad) / N;

  drawGardenArena(W, pad, N, cell);
  const pts = getInterpolatedSnake(frame, nextFrame, t, pad, cell);
  const [hx, hy] = pts[0];

  if (showRaysChk.checked && frame.rays) {
    frame.rays.forEach(([rr, rc, kind]) => {
      const tx = pad + (rc + 0.5) * cell;
      const ty = pad + (rr + 0.5) * cell;
      ctx.beginPath();
      ctx.moveTo(hx, hy);
      ctx.lineTo(tx, ty);
      if (kind === "apple") { ctx.strokeStyle = "rgba(16, 185, 129, 0.72)"; ctx.lineWidth = 2.2; }
      else if (kind === "body") { ctx.strokeStyle = "rgba(245, 158, 11, 0.65)"; ctx.lineWidth = 1.9; }
      else { ctx.strokeStyle = "rgba(100, 116, 139, 0.30)"; ctx.lineWidth = 1.1; }
      ctx.stroke();

      if (kind !== "wall") {
        ctx.fillStyle = kind === "apple" ? "#10b981" : "#f59e0b";
        ctx.beginPath(); ctx.arc(tx, ty, 3.2, 0, Math.PI * 2); ctx.fill();
      }
    });
  }

  frame.apples.forEach(([ar, ac]) => {
    drawApple(pad + (ac + 0.5) * cell, pad + (ar + 0.5) * cell, cell);
  });

  if (eatBurst) {
    const age = (performance.now() - eatBurst.t0) / 350;
    if (age < 1) {
      ctx.strokeStyle = `rgba(239, 68, 68, ${1 - age})`;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.arc(eatBurst.x, eatBurst.y, cell * (0.3 + age * 0.55), 0, Math.PI * 2);
      ctx.stroke();
    } else {
      eatBurst = null;
    }
  }

  ctx.save();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.strokeStyle = "rgba(15, 23, 42, 0.18)";
  ctx.lineWidth = cell * 0.66;
  ctx.beginPath();
  pts.forEach(([x, y], idx) => {
    if (idx === 0) ctx.moveTo(x + 2, y + 4);
    else ctx.lineTo(x + 2, y + 4);
  });
  ctx.stroke();

  for (let i = pts.length - 1; i > 0; i--) {
    const frac = 1 - i / Math.max(1, pts.length);
    const segW = cell * (0.36 + 0.34 * frac);
    ctx.strokeStyle = i % 2 === 0 ? "#15803d" : "#16a34a";
    ctx.lineWidth = segW;
    ctx.beginPath();
    ctx.moveTo(pts[i][0], pts[i][1]);
    ctx.lineTo(pts[i - 1][0], pts[i - 1][1]);
    ctx.stroke();

    ctx.fillStyle = "rgba(187, 247, 208, 0.45)";
    ctx.beginPath();
    ctx.arc(pts[i - 1][0], pts[i - 1][1], segW * 0.16, 0, Math.PI * 2);
    ctx.fill();
  }

  let angle = [-Math.PI / 2, 0, Math.PI / 2, Math.PI][frame.heading];
  if (pts.length > 1) {
    const dx = hx - pts[1][0], dy = hy - pts[1][1];
    if (Math.hypot(dx, dy) > 1) angle = Math.atan2(dy, dx);
  }

  const now = performance.now();
  if (!isDeadFrame && Math.sin(now / 140) > -0.2) {
    ctx.save();
    ctx.translate(hx, hy);
    ctx.rotate(angle);
    const ext = cell * (0.38 + 0.14 * Math.sin(now / 65));
    ctx.strokeStyle = "#ef4444";
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.moveTo(cell * 0.25, 0);
    ctx.lineTo(ext, 0);
    ctx.lineTo(ext + 5, -3.5);
    ctx.moveTo(ext, 0);
    ctx.lineTo(ext + 5, 3.5);
    ctx.stroke();
    ctx.restore();
  }

  ctx.save();
  ctx.translate(hx, hy);
  ctx.rotate(angle);
  const hr = cell * 0.37;
  const headGrad = ctx.createRadialGradient(-hr * 0.2, -hr * 0.2, hr * 0.1, 0, 0, hr * 1.15);
  headGrad.addColorStop(0, "#4ade80");
  headGrad.addColorStop(0.6, "#16a34a");
  headGrad.addColorStop(1, "#14532d");
  ctx.fillStyle = headGrad;
  ctx.beginPath();
  ctx.ellipse(2, 0, hr * 1.12, hr * 0.94, 0, 0, Math.PI * 2);
  ctx.fill();

  const ex = hr * 0.28, ey = hr * 0.48;
  if (isDeadFrame) {
    ctx.strokeStyle = "#fef2f2";
    ctx.lineWidth = 1.8;
    [-ey, ey].forEach(y => {
      ctx.beginPath();
      ctx.moveTo(ex - 3, y - 3); ctx.lineTo(ex + 3, y + 3);
      ctx.moveTo(ex + 3, y - 3); ctx.lineTo(ex - 3, y + 3);
      ctx.stroke();
    });
  } else {
    [-ey, ey].forEach(y => {
      ctx.fillStyle = "#ffffff";
      ctx.beginPath(); ctx.arc(ex, y, 4.3, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#0f172a";
      ctx.beginPath(); ctx.arc(ex + 1.2, y, 2.2, 0, Math.PI * 2); ctx.fill();
    });
  }
  ctx.restore();
  ctx.restore();
}

function renderLivesChart() {
  const W = livesCanvas.width, H = livesCanvas.height;
  lctx.fillStyle = "#f8fafc";
  lctx.fillRect(0, 0, W, H);

  const maxSteps = Math.max(40, ...DATA.lives.map(l => l.steps));
  const n = DATA.lives.length;
  const slot = (W - 24) / n;
  const labelEvery = n <= 25 ? 1 : 10;

  DATA.lives.forEach((lf, i) => {
    const bh = Math.max(3, (lf.steps / maxSteps) * (H - 48));
    const x = 12 + i * slot + (slot > 6 ? 1.5 : 0.4);
    const bw = Math.max(2, slot - (slot > 6 ? 3 : 0.8));
    const y = H - 24 - bh;

    lctx.fillStyle = i === curLifeIdx ? "#d97706" : (i === DATA.best_idx ? "#0284c7" : "#16a34a");
    lctx.fillRect(x, y, bw, bh);

    if (lf.life === 1 || lf.life % labelEvery === 0 || lf.life === n) {
      lctx.fillStyle = "#475569";
      lctx.font = "11px Consolas, monospace";
      lctx.textAlign = "center";
      lctx.fillText(lf.life, x + bw / 2, H - 8);
    }

    if ((i === curLifeIdx || i === DATA.best_idx) && lf.apples_eaten > 0) {
      lctx.fillStyle = "#dc2626";
      lctx.font = "bold 11px Consolas, monospace";
      lctx.textAlign = "center";
      lctx.fillText(lf.apples_eaten + "🍎", x + bw / 2, Math.max(14, y - 5));
    }
  });
}

function renderFrame(t = 0) {
  const lf = DATA.lives[curLifeIdx];
  const f = lf.frames[curFrameIdx];
  if (!f) return;
  const nextF = curFrameIdx + 1 < lf.frames.length ? lf.frames[curFrameIdx + 1] : null;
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

  renderGrid(f, nextF, t, isLast);
  renderLivesChart();
}

function tick(now) {
  if (!playing) return;
  if (!lastTickMs) lastTickMs = now;
  const dt = Math.min(0.1, (now - lastTickMs) / 1000);
  lastTickMs = now;

  const lf = DATA.lives[curLifeIdx];
  const fps = parseInt(speedSel.value, 10) || 12;

  if (respawnWaitUntil > 0) {
    renderFrame(0);
    if (now >= respawnWaitUntil) {
      respawnWaitUntil = 0;
      selectLife(curLifeIdx + 1);
    }
    animId = requestAnimationFrame(tick);
    return;
  }

  if (curFrameIdx < lf.frames.length - 1) {
    stepFrac += dt * fps;
    while (stepFrac >= 1 && curFrameIdx < lf.frames.length - 1) {
      stepFrac -= 1;
      const prevF = lf.frames[curFrameIdx];
      curFrameIdx++;
      const nowF = lf.frames[curFrameIdx];
      if (nowF.apples_eaten > prevF.apples_eaten) {
        const pad = 16, cell = (gridCanvas.width - 2 * pad) / DATA.size;
        eatBurst = {
          x: pad + (nowF.snake[0][1] + 0.5) * cell,
          y: pad + (nowF.snake[0][0] + 0.5) * cell,
          t0: now,
        };
      }
      scrubber.value = curFrameIdx;
    }
    if (curFrameIdx >= lf.frames.length - 1) {
      stepFrac = 0;
      if (autoRespawnChk.checked) {
        respawnWaitUntil = now + (fps >= 20 ? 180 : 400);
      } else {
        playing = false;
        playBtn.textContent = "Play";
        renderFrame(0);
        return;
      }
    }
    renderFrame(stepFrac);
  } else if (autoRespawnChk.checked) {
    respawnWaitUntil = now + (fps >= 20 ? 180 : 400);
    renderFrame(0);
  } else {
    playing = false;
    playBtn.textContent = "Play";
    renderFrame(0);
    return;
  }

  animId = requestAnimationFrame(tick);
}

function startLoop() {
  stopLoop();
  lastTickMs = 0;
  if (playing) animId = requestAnimationFrame(tick);
}

playBtn.onclick = () => {
  playing = !playing;
  playBtn.textContent = playing ? "Pause" : "Play";
  if (playing) {
    const lf = DATA.lives[curLifeIdx];
    if (curFrameIdx >= lf.frames.length - 1) selectLife(curLifeIdx + 1);
    startLoop();
  } else {
    stopLoop();
    renderFrame(0);
  }
};

document.getElementById("prevBtn").onclick = () => {
  playing = false; playBtn.textContent = "Play"; stopLoop();
  if (curFrameIdx > 0) { curFrameIdx--; stepFrac = 0; scrubber.value = curFrameIdx; renderFrame(0); }
};
document.getElementById("nextBtn").onclick = () => {
  playing = false; playBtn.textContent = "Play"; stopLoop();
  const lf = DATA.lives[curLifeIdx];
  if (curFrameIdx < lf.frames.length - 1) { curFrameIdx++; stepFrac = 0; scrubber.value = curFrameIdx; renderFrame(0); }
  else { selectLife(curLifeIdx + 1); }
};
scrubber.oninput = () => { curFrameIdx = parseInt(scrubber.value, 10); stepFrac = 0; renderFrame(0); };
speedSel.onchange = () => { if (playing) startLoop(); };
showRaysChk.onchange = () => renderFrame(stepFrac);
lifeSelect.onchange = () => { selectLife(parseInt(lifeSelect.value, 10)); };
btnTypical.onclick = () => selectMode("typical", false);
btnHighlight.onclick = () => selectMode("highlight", true);
bestLifeBtn.onclick = () => selectLife(DATA.best_idx);

livesCanvas.onclick = (e) => {
  const rect = livesCanvas.getBoundingClientRect();
  const x = (e.clientX - rect.left) * (livesCanvas.width / rect.width);
  const slot = (livesCanvas.width - 24) / DATA.lives.length;
  const idx = Math.floor((x - 12) / slot);
  if (idx >= 0 && idx < DATA.lives.length) selectLife(idx);
};

selectMode("typical", false);
startLoop();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--typical-seed", type=int, default=208)
    parser.add_argument("--highlight-seed", type=int, default=107)
    parser.add_argument("--lives", type=int, default=80)
    args = parser.parse_args()

    typical = collect_snake_run(seed=args.typical_seed, n_lives=args.lives)
    highlight = collect_snake_run(seed=args.highlight_seed, n_lives=args.lives)
    payload = {"typical": typical, "highlight": highlight}

    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    html_text = HTML_TEMPLATE.replace("__SNAKE_RUNS__", json.dumps(payload, separators=(",", ":")))
    OUT_HTML.write_text(html_text, encoding="utf-8")

    size_mb = OUT_HTML.stat().st_size / (1024 * 1024)
    print(f"Wrote {OUT_HTML} ({size_mb:.2f} MB)")
    print(f"Typical (seed={typical['seed']}): L51-80 avg apples={typical['l51_apples']}, steps={typical['l51_steps']}, best=L{typical['lives'][typical['best_idx']]['life']} ({typical['lives'][typical['best_idx']]['apples_eaten']} apples)")
    print(f"Highlight (seed={highlight['seed']}): L51-80 avg apples={highlight['l51_apples']}, steps={highlight['l51_steps']}, best=L{highlight['lives'][highlight['best_idx']]['life']} ({highlight['lives'][highlight['best_idx']]['apples_eaten']} apples)")


if __name__ == "__main__":
    main()
