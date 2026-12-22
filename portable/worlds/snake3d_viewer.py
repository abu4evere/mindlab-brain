"""Record one seed of the 3D Snake transfer main study move by move and build a self-contained HTML viewer.

The rerun is the frozen study's own code (`run_snake3d_main.run_seed`'s steps) with a read-only recorder on
`Snake3DWorld.step`; it must reproduce the saved per-life results of that seed exactly (checked, printed).

  python portable/worlds/snake3d_viewer.py --seed 618
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import portable.studies.snake3d_transfer.run_snake3d_main as R  # noqa: E402
from portable.studies.snake3d_transfer.transfer_setup import make_paired_3d_agents  # noqa: E402
from portable.worlds.snake3d import Snake3DWorld  # noqa: E402

OUT_HTML = Path(r"D:\mindlab\portable\output\snake3d_viewer\bob_snake3d_watch.html")
REC = {"frames": None}
_step, _reset = Snake3DWorld.step, Snake3DWorld.reset


def _cell(z, r, c):
    return z * 100 + r * 10 + c


def _snap(w, a):
    return [a, [_cell(*x) for x in w.snake], [_cell(*x) for x in w.apples]]


def step(self, a):
    obs = _step(self, a)
    if REC["frames"] is not None:
        REC["frames"].append(_snap(self, int(a)))
    return obs


def reset(self, seed):
    obs = _reset(self, seed)
    if REC["frames"] is not None:
        REC["frames"].append(_snap(self, -1))
    return obs


def record(seed: int) -> dict:
    saved = json.loads((R.OUT_DIR / f"seed_{seed}.json").read_text(encoding="utf-8"))
    Snake3DWorld.step, Snake3DWorld.reset = step, reset
    try:
        snake_ag, _ = R._pretrain_2d(seed)
        button_ag, _ = R._pretrain_buttons(seed, saved["pretrain_2d"]["total_steps"])
        runs, ok = {}, True
        for board in ("same_layer", "cross_layer"):
            t_snake, fresh, w_snake, w_fresh = make_paired_3d_agents(
                snake_ag, body_init_seed=seed * 10 + 1, run_seed=seed * 10 + 2, board_type=board, life=R.LIFE_STEPS)
            t_button, _, w_button, _ = make_paired_3d_agents(
                button_ag, body_init_seed=seed * 10 + 1, run_seed=seed * 10 + 2, board_type=board, life=R.LIFE_STEPS)
            for arm, ag, w in (("snake", t_snake, w_snake), ("buttons", t_button, w_button), ("fresh", fresh, w_fresh)):
                lives = []
                for k in range(R.EVAL_LIVES):
                    REC["frames"] = []
                    rec = _one_life(ag, w, seed, k)       # the study's own life loop, at life index k
                    s = saved[board][arm][k]
                    ok &= all(rec[f] == s[f] for f in ("steps", "apples_eaten", "layer_changes", "death_reason",
                                                       "neck_reversal"))
                    lives.append({**s, "frames": REC["frames"]})
                    REC["frames"] = None
                runs[f"{board}|{arm}"] = lives
    finally:
        Snake3DWorld.step, Snake3DWorld.reset = _step, _reset
    print(f"seed {seed}: matches the saved study results = {ok}", flush=True)
    return {"seed": seed, "matches_saved": bool(ok), "runs": runs}


def _one_life(agent, world, seed, k):
    from portable.body import check_obs
    obs = check_obs(world.reset(seed * 1000 + k), world)
    steps, prev, last_two = 0, None, (None, None)
    while True:
        a = agent.act(obs)
        obs2 = check_obs(world.step(a), world)
        agent.learn(obs, a, obs2)
        steps += 1
        last_two = (prev, a)
        prev = a
        obs = obs2
        if obs2.done:
            break
    rev = (world.death_reason == "self" and last_two[0] in R.VERT and last_two[1] in R.VERT and last_two[0] != last_two[1])
    return {"steps": steps, "apples_eaten": int(world.apples_eaten), "layer_changes": int(world.layer_changes),
            "death_reason": world.death_reason, "neck_reversal": bool(rev)}


HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bob in 3D Snake</title><style>
:root{--bg:#f6faf7;--card:#fff;--ink:#17301f;--muted:#5d7466;--line:#dce8df;--grass:#e3f6e8;--grass2:#d4efdb;--wall:#7a3e12;--snake:#1d9d4a;--head:#0d6b2f;--apple:#d92b2b;--accent:#0a7cc4;--amber:#e08a00}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f1712;--card:#16211a;--ink:#e6f2ea;--muted:#9bb4a4;--line:#26362c;--grass:#1b2b20;--grass2:#203326;--snake:#2fbf63;--head:#7be39f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,Segoe UI,Arial,sans-serif}
main{max-width:1200px;margin:0 auto;padding:16px}h1{font-size:22px;margin:4px 0}.sub{color:var(--muted);margin:0 0 12px}
.row{display:flex;gap:12px;flex-wrap:wrap}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px}
.layers{display:flex;gap:10px;flex-wrap:wrap;justify-content:center}.layer{text-align:center}.layer h3{margin:0 0 6px;font-size:13px;color:var(--muted);font-weight:600}
.layer.active h3{color:var(--accent)}canvas{border-radius:10px;display:block}.layer.active canvas{outline:3px solid var(--accent)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-top:10px}.stat{border:1px solid var(--line);border-radius:10px;padding:8px}
.stat b{display:block;font-size:22px}.stat span{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
select,button{font:inherit;padding:6px 10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink)}button.primary{background:var(--accent);color:#fff;border-color:var(--accent)}
.controls{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:10px}input[type=range]{flex:1;min-width:160px}
#chart{width:100%;height:220px;cursor:pointer}.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;color:var(--muted)}.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}
.note{font-size:13px;color:var(--muted)}table{border-collapse:collapse;font-size:14px;width:100%}td,th{padding:4px 8px;border-bottom:1px solid var(--line);text-align:left}
</style></head><body><main>
<h1>Bob in 3D Snake: does 2D practice help?</h1>
<p class="sub">Seed __SEED__ of the frozen 3D Snake transfer study. Three brains that differ only in what their shared core lived through before 3D:
<b>2D Snake</b> (80 lives of flat Snake), <b>ButtonWorld</b> (the same number of steps in a different world), <b>fresh</b> (nothing). Each learns 120 lives in 3D.</p>
<div class="row">
<div class="card" style="flex:1 1 560px">
<div class="controls"><label>Brain <select id="arm"><option value="snake">2D Snake practice</option><option value="buttons">ButtonWorld practice</option><option value="fresh">Fresh</option></select></label>
<label>Boards <select id="board"><option value="same_layer">Apples on Bob's layer</option><option value="cross_layer">Apples on other layers</option></select></label>
<label>Life <select id="life"></select></label></div>
<div class="layers" id="layers" style="margin-top:12px"></div>
<div class="controls"><button class="primary" id="play">Play</button><button id="back">&#9664;</button><button id="fwd">&#9654;</button>
<input type="range" id="scrub" min="0" value="0"><select id="fps"><option>6</option><option selected>12</option><option>24</option></select></div>
<div class="stats"><div class="stat"><span>Life</span><b id="sLife">-</b></div><div class="stat"><span>Step</span><b id="sStep">-</b></div>
<div class="stat"><span>Apples</span><b id="sApples">-</b></div><div class="stat"><span>Layer changes</span><b id="sLayers">-</b></div>
<div class="stat"><span>Last move</span><b id="sMove">-</b></div><div class="stat"><span>How it ended</span><b id="sEnd" style="font-size:15px">-</b></div></div>
</div>
<div class="card" style="flex:1 1 420px">
<b>Apples per life over 120 lives</b> <span class="note">(bars: the brain you picked; lines: the three brains, averaged over 10 lives; click a bar to watch that life)</span>
<canvas id="chart"></canvas>
<div class="legend"><span><i class="dot" style="background:#1d9d4a"></i>2D Snake practice</span><span><i class="dot" style="background:#e08a00"></i>ButtonWorld practice</span><span><i class="dot" style="background:#0a7cc4"></i>Fresh</span></div>
<p class="note" style="margin-top:10px"><b>Reached an apple</b> (share of the 120 lives), this seed:</p><table id="sum"></table>
<p class="note">Layers: the snake lives on 3 stacked 10&times;10 boards. "Up" and "down" move one layer; going down right after up (or up right after down) runs into Bob's own neck. The board where Bob's head is has a blue frame.</p>
</div></div>
</main><script>
const D=__DATA__;const C={snake:"#1d9d4a",buttons:"#e08a00",fresh:"#0a7cc4"};const MOVES=["turn left","straight","turn right","up","down"];
const $=id=>document.getElementById(id);let arm="snake",board="same_layer",life=0,f=0,timer=null;
const css=k=>getComputedStyle(document.documentElement).getPropertyValue(k).trim();
const L=document.getElementById("layers");const cv=[];
for(let z=2;z>=0;z--){const d=document.createElement("div");d.className="layer";d.innerHTML=`<h3>${["Bottom layer","Middle layer","Top layer"][z]}</h3>`;const c=document.createElement("canvas");d.appendChild(c);L.appendChild(d);cv[z]={c,d}}
function size(){const w=Math.max(150,Math.min(230,(L.clientWidth-30)/3));cv.forEach(o=>{o.c.width=o.c.height=Math.round(w*devicePixelRatio);o.c.style.width=o.c.style.height=w+"px"})}
function run(){return D.runs[board+"|"+arm]}function cur(){return run()[life]}
function draw(){const lf=cur(),fr=lf.frames[f];const head=fr[1][0];const hz=Math.floor(head/100);
cv.forEach((o,z)=>{const x=o.c.getContext("2d"),W=o.c.width,s=W/10;o.d.classList.toggle("active",z===hz);
for(let r=0;r<10;r++)for(let c=0;c<10;c++){x.fillStyle=(r+c)%2?css("--grass"):css("--grass2");x.fillRect(c*s,r*s,s,s)}
fr[2].forEach(p=>{if(Math.floor(p/100)!==z)return;const r=Math.floor(p%100/10),c=p%10;x.fillStyle=css("--apple");x.beginPath();x.arc(c*s+s/2,r*s+s/2,s*.36,0,7);x.fill()});
fr[1].forEach((p,i)=>{if(Math.floor(p/100)!==z)return;const r=Math.floor(p%100/10),c=p%10;x.fillStyle=i===0?css("--head"):css("--snake");const m=i===0?s*.06:s*.14;x.beginPath();x.roundRect(c*s+m,r*s+m,s-2*m,s-2*m,s*.25);x.fill();
if(i===0){x.fillStyle="#fff";x.beginPath();x.arc(c*s+s*.38,r*s+s*.4,s*.09,0,7);x.arc(c*s+s*.62,r*s+s*.4,s*.09,0,7);x.fill()}});
if(z!==hz){const r=Math.floor(head%100/10),c=head%10;x.strokeStyle=css("--head");x.setLineDash([4,3]);x.lineWidth=2;x.strokeRect(c*s+3,r*s+3,s-6,s-6);x.setLineDash([])}});
let ap=0,lc=0;for(let i=1;i<=f;i++){const a=lf.frames[i],b=lf.frames[i-1];if(a[2].length&&b[2].some(p=>p===a[1][0]))ap++;if(Math.floor(a[1][0]/100)!==Math.floor(b[1][0]/100))lc++}
$("sLife").textContent=`${life+1} / 120`;$("sStep").textContent=`${f} / ${lf.frames.length-1}`;$("sApples").textContent=ap;$("sLayers").textContent=lc;
$("sMove").textContent=fr[0]<0?"-":MOVES[fr[0]];const last=f===lf.frames.length-1;
const end={wall:"hit a wall",self:lf.neck_reversal?"ran into its neck (up then down)":"ran into itself",starved:"starved",full:"board full",null:"survived 600 steps"}[lf.death_reason];
$("sEnd").textContent=last?end:"alive";$("scrub").value=f}
function setLife(k){life=k;f=0;$("scrub").max=cur().frames.length-1;$("life").value=k;draw();chart()}
function populate(){$("life").innerHTML=run().map((l,i)=>`<option value="${i}">Life ${i+1}: ${l.apples_eaten} apples, ${l.steps} steps</option>`).join("");setLife(Math.min(life,run().length-1))}
function chart(){const c=$("chart"),W=c.clientWidth,H=c.clientHeight;c.width=W*devicePixelRatio;c.height=H*devicePixelRatio;const x=c.getContext("2d");x.scale(devicePixelRatio,devicePixelRatio);
const n=120,mx=Math.max(3,...["snake","buttons","fresh"].flatMap(a=>D.runs[board+"|"+a].map(l=>l.apples_eaten))),bw=(W-30)/n,y=v=>H-20-(H-34)*v/mx;
x.fillStyle=css("--muted");x.font="11px system-ui";x.fillText(mx+" apples",2,12);x.fillText("life 1",24,H-4);x.fillText("life 120",W-50,H-4);
run().forEach((l,i)=>{x.fillStyle=i===life?"#e08a00":C[arm]+"88";const top=y(l.apples_eaten);x.fillRect(26+i*bw,top,Math.max(1,bw-1),H-20-top)});
["snake","buttons","fresh"].forEach(a=>{const v=D.runs[board+"|"+a].map(l=>l.apples_eaten);x.strokeStyle=C[a];x.lineWidth=2;x.beginPath();
v.forEach((_,i)=>{const s=v.slice(Math.max(0,i-9),i+1);const m=s.reduce((p,q)=>p+q,0)/s.length;const X=26+i*bw+bw/2;i?x.lineTo(X,y(m)):x.moveTo(X,y(m))});x.stroke()});
c.onclick=e=>{const r=c.getBoundingClientRect();const i=Math.floor((e.clientX-r.left-26)/bw);if(i>=0&&i<n)setLife(i)};
$("sum").innerHTML="<tr><th>Brain</th><th>Apples on Bob's layer</th><th>Apples on other layers</th></tr>"+[["snake","2D Snake practice"],["buttons","ButtonWorld practice"],["fresh","Fresh"]].map(([a,n])=>{const r=b=>{const v=D.runs[b+"|"+a];return Math.round(100*v.filter(l=>l.initial_apple_reached).length/v.length)+"%"};return `<tr><td>${n}</td><td>${r("same_layer")}</td><td>${r("cross_layer")}</td></tr>`}).join("")}
$("arm").onchange=e=>{arm=e.target.value;populate()};$("board").onchange=e=>{board=e.target.value;populate()};$("life").onchange=e=>setLife(+e.target.value);
$("scrub").oninput=e=>{f=+e.target.value;draw()};$("back").onclick=()=>{f=Math.max(0,f-1);draw()};$("fwd").onclick=()=>{f=Math.min(cur().frames.length-1,f+1);draw()};
function stop(){clearInterval(timer);timer=null;$("play").textContent="Play"}
$("play").onclick=()=>{if(timer)return stop();$("play").textContent="Pause";timer=setInterval(()=>{if(f<cur().frames.length-1){f++;draw()}else if(life<119){setLife(life+1)}else stop()},1000/+$("fps").value)};
$("fps").onchange=()=>{if(timer){stop();$("play").click()}};addEventListener("resize",()=>{size();draw();chart()});size();populate();
</script></body></html>"""


def build(data: dict) -> Path:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    html = HTML.replace("__SEED__", str(data["seed"])).replace("__DATA__", json.dumps(data, separators=(",", ":")))
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"wrote {OUT_HTML} ({OUT_HTML.stat().st_size / 1e6:.1f} MB)")
    return OUT_HTML


def build3d(data: dict) -> Path:
    """The 3D page (three.js; views: 3D, follow Bob, Bob's eyes, from above, from the side; Bob's sight lines)."""
    tpl = (Path(__file__).parent / "snake3d_viewer_3d.html").read_text(encoding="utf-8")
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    (OUT_HTML.parent / f"seed{data['seed']}_frames.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    OUT_HTML.write_text(tpl.replace("__SEED__", str(data["seed"])).replace("__DATA__", json.dumps(data, separators=(",", ":"))),
                        encoding="utf-8")
    print(f"wrote {OUT_HTML} ({OUT_HTML.stat().st_size / 1e6:.1f} MB)")
    return OUT_HTML


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--frames", help="build from saved frames (seedN_frames.json) instead of recording again")
    a = ap.parse_args()
    build3d(json.loads(Path(a.frames).read_text(encoding="utf-8")) if a.frames else record(a.seed))
