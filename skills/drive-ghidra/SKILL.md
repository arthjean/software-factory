---
name: drive-ghidra
description: "Drives Ghidra from the terminal to reverse engineer compiled code: import, decompile, rename, recover types, emulate, patch, and compare binaries, with the work saved in a Ghidra project. Use when the user asks to analyze, decompile, or reverse a binary, firmware image, library, or malware sample with Ghidra, to read or annotate a .gpr project, to find what changed between two builds, to carry names from one build to another, or to write or fix a Ghidra, PyGhidra, or analyzeHeadless script. Not for debugging a program whose source is at hand."
---

# Drive Ghidra

Leave the user a Ghidra project that reads well and conclusions that were checked, not only an answer in the chat. Ghidra hides many failures: a run can lose its edits, skip a script, or stop halfway and still report success. The session tool below turns those into errors.

## Work in one session

Each `analyzeHeadless` call restarts Java and reloads the project. `scripts/ghidra_session.py` keeps the project open instead, so a query takes under a second and Python variables survive from one call to the next. It finds Ghidra 12 or later and a suitable JDK, and on first use builds its own Python environment (from the packages shipped with Ghidra, or from PyPI when they lack one for this Python).

```bash
python <skill>/scripts/ghidra_session.py doctor                     # which Ghidra, JDK, and Python
python <skill>/scripts/ghidra_session.py start work/demo --create   # work/demo.gpr
python <skill>/scripts/ghidra_session.py run -c "p = load(r'C:/bin/app.exe'); print(len(list(p.getFunctionManager().getFunctions(True))))"
python <skill>/scripts/ghidra_session.py run explore.py arg1        # or "-" for stdin
python <skill>/scripts/ghidra_session.py stop --save
```

- `run` prints the value of the last expression, like a Python prompt. It exits 1 with the traceback when the code fails, and 3 when it is still going after `--wait` seconds (100 by default, set before the script name): collect it with `wait`, or stop it with `cancel`.
- `stop` refuses to drop unsaved changes. Close the session when you finish: it holds the project's lock.
- Read the output of `doctor` before the first `start`: with several versions installed, the newest public release wins over a development build. Pass `--install DIR` to `start`, or set `GHIDRA_INSTALL_DIR`, to choose, since the project then belongs to that version.

The code you send sees Ghidra's Java API (`from ghidra... import ...`), `args`, `monitor`, `project`, `install`, and these helpers, which raise where Ghidra stays silent:

| Helper | Does |
|---|---|
| `load(file, name, folder, language, compiler, loader, loader_args, analyze=True)` | imports, analyzes, saves, returns the program |
| `program("/app.exe")`, `files()` | opens a program and keeps it open; lists the project |
| `decompile(f)`, `high(f)`, `results(f)` | C text, `HighFunction`, full `DecompileResults` |
| `function(x)` | the function at an address or with a name |
| `rename(f, {"uVar1": "count", "param_1": ("lic", datatype)})` | renames and retypes decompiler variables, inside a `tx` |
| `tx(p)` | `with tx(p):` around every edit; rolled back on an exception |
| `analyze(p, timeout)`, `save()` | runs analysis to the end; writes to the project |

With several programs open, pass the program to the helpers that take one.

Read [`references/recipes.md`](references/recipes.md) before you recover a structure, set a signature, load raw firmware, emulate, patch, or compare two programs: it holds code that was run against Ghidra 12.3. Read [`references/headless.md`](references/headless.md) when the user needs an `analyzeHeadless` command, a batch or CI job, a `GhidraScript` file, a shared server project, or the debugger.

## Done

- The names, types, and comments are saved in the project, and the C you quote was decompiled after the last edit. Reopening with `start --view` shows what was really saved.
- A claim about what code computes was checked by running it: emulate the function, or replay the algorithm on a known input. The decompiler output is a reading, and the assembly decides when they disagree.
- The answer separates what you checked from what you inferred, and gives an address for each key function.

## Gotchas

- **Types before names.** One correct structure on a parameter clarifies every function it reaches, so recover structures and signatures first, then rename what remains.
- **Renaming one variable renumbers the others.** `uVar3` can become `uVar2` after the first rename. Pass every rename of a function to one `rename` call. When one variable stands for two unrelated values, split it first (see the recipes).
- **A signed or unsigned mistake shows as a cast.** Check the instruction (`JA` and `SETA` are unsigned, `JG` and `SETG` signed) before typing a field.
- **Opening a project in a newer Ghidra can lock out the older one.** `analyzeHeadless -process` upgrades each program without asking, even with no script. The session refuses until you pass `upgrade=True`.
- **The project may be open in the user's window.** The lock then blocks every other writer. `start --view` reads the last saved state beside it, so it misses what the user has not saved.
- **Constants from read-only memory are folded.** If a global is patched at run time but its block is not writable in the memory map, the decompiler shows its initial value as fact and removes the branches it rules out.
- **`git-bash` rewrites arguments that start with `/`.** `/lic.exe` becomes `C:/Program Files/Git/lic.exe`. Put project paths inside the code, or set `MSYS_NO_PATHCONV=1`.
- **A script named `ghidra.py` or `java.py` hides the package of that name.**
- **JPype, the Python to Java bridge.** Java bytes are signed (`x & 0xff`), and `JArray(JByte)(n)` needs a Python `int(n)`. An inner class is an attribute: `from ghidra.pcode.exec_ import PcodeExecutorStatePiece`, then `PcodeExecutorStatePiece.Reason`. A package named like a Python keyword takes a trailing underscore. When an overload is ambiguous, pass the exact Java type: an `Address` instead of an `int`, a `str` instead of a `Path`.
- **Older habits.** `pyghidra.open_program`, `EmulatorHelper`, and the `CodeUnit.PLATE_COMMENT` constants are deprecated: use this session or `pyghidra.open_project`, `PcodeEmulator`, and `CommentType.PLATE`. Python 2 Jython scripts need an extension that is not installed by default.

## Wait for a yes

- Running the target, or a patched copy of it, when the user has not said it is safe. Emulation needs no permission.
- `upgrade=True` on a project the user made. Offer a copy of the `.gpr` file and `.rep` folder.
- Replacing names, types, or comments the user wrote (`SourceType.USER_DEFINED`), or saving a patch into their program.
- Checking in to a shared Ghidra Server, or searching remote symbol servers, which tells them what is being analyzed.
- Closing the user's Ghidra or deleting a `.lock` file. A lock left by a crash clears itself on the next open.
