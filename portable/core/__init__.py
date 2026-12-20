"""The agent's core.

Everything under `portable/core/` only ever depends on `portable/body.py`'s
contract (sizes and the `Obs` it hands over): never on a concrete world in
`portable/worlds/`, and never branching on an action index, a sense channel
or a need by position or name (plan v1, Global Constraints).
"""
