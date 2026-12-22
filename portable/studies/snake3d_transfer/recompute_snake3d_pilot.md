# Independent Blind Recompute — 3D Snake Transfer Pilot

- **Raw data:** `D:\mindlab\portable\output\snake3d_pilot\snake3d_pilot_all.json` (`16` seeds `500..515`, `40` lives/board/arm = `640` lives/arm).
- **Verifier:** Fresh `self` subagent (`Blind Recompute Verifier Snake3D Pilot`), prohibited from reading `analyse_snake3d_pilot.py`, `study_snake3d_transfer_pilot_frozen.md`, or `findings_snake3d_pilot.md`.
- **Bootstrap:** `10,000`-draw percentile bootstrap (`np.random.default_rng(42)`).

## Agreement Check
- **Integrity:** `16` seeds `500..515`, `0` board mismatches across all `640` paired boards, `initial_apple_reached == (first_apple_step is not None)` verified for all `2,560` lives, 2D `L51-80` mean apples `5.591667`.
- **`cross_layer`:** Exact match on primary (`179/640 = 0.279688` vs `172/640 = 0.268750`, gain `+0.010938`), secondary (`445.7625` vs `450.8172`, `0.36875` vs `0.348438`, `78.6266` vs `80.7016`), conditional medians (`34.0` vs `34.0`), and deaths (`425/145/70` vs `442/118/80`).
- **`same_layer`:** Exact match on primary (`233/640 = 0.364063` vs `182/640 = 0.284375`, gain `+0.079688`), secondary (`392.0359` vs `438.2422`, `0.770313` vs `0.487500`, `74.8016` vs `76.8969`), conditional medians (`17.0` vs `19.0`), and deaths (`443/158/39` vs `440/134/66`).
- **Interaction (`cross_gain - same_gain`):** Exact match (`-0.068750`), 95% CIs match within `~0.002` Monte Carlo tolerance (`rng(0)` vs `rng(42)`).
