# Against the strongest rival, with more worlds and a small memory (v3, 28 Dec 2026)

**Status: written before the nets 0 to 15 lived. A look, no test.** One practice net (900) was lived before. The second look (`memory_outside_v2.md`) passed its own line, but its rivals were weak. Here three things that could break it:
1. **The strongest rival, swap:** a whole net kept for each situation (the known road: RCD, OWL, MBCD, Continuous Evolution Pool, and our own look 22 in Bob). It gets the same sign for "the world has changed" as catch, puts the net of 50 to 100 steps ago away unspoiled, and takes out the one that gets most of the last 40 moments right. **both** = swap and the 100 extra lessons.
2. **Many worlds:** home, A, B, home, C, A, B, C, home, A. In A, B and C five digits have each other's names, every time other five.
3. **A small memory:** room for 1,000 old moments instead of all (12,000 to 20,000). When it is full, dice say what goes. Days that become thin are joined with their neighbours when they say the same (added after the practice net: without it, thin days could not be asked any more).

Program: `portable/studies/outside/rivals.py`. With endless memory in the old world, its catch net 0 lives the life of `days.py` letter for letter (checked; a first version did not, because it looked at all of several equally near pictures instead of the first).

**First of all, over the whole time after the first change, and in the steps 10 to 100 after coming back to a known world, in both worlds:**
- **"One net and its memories are as good as a whole net for each situation"** only if catch is not clearly worse than swap in any of the four numbers.
- **"It works with a small memory"** only if catch1k is clearly better than all1k in all four.
- **What costs what** is said beside it: here a net is 9,610 numbers, 1,000 pictures are 64,000. For nets of today's size it is the other way round, but that is not tested here.

## Guesses (16:13; seen before, practice net, back in a known world: turned catch 89, swap 86, catch1k 83, swap1k 90; many 77, 72, 71, 76)
As good as a net for each: 70% (endless memory). With the small memory swap1k better than catch1k when back: 75%. "It works with a small memory": 65%, weakest in many, back in a known world. both better than catch when back: 75%.
