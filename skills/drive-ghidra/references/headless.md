# analyzeHeadless, scripts, servers, and the debugger

Reference for [`drive-ghidra`](../SKILL.md). "Run" marks what was observed on Ghidra 12.3 DEV (commit fbc7c88784) on Windows; "read" marks what comes from its source only.

## Contents

- [Exit code 0 does not mean success](#exit-code-0-does-not-mean-success)
- [Options that surprise](#options-that-surprise)
- [Windows and Git Bash](#windows-and-git-bash)
- [Java and scripts](#java-and-scripts)
- [Shared projects](#shared-projects)
- [Debugger](#debugger)

## Exit code 0 does not mean success

| What happened | Exit | Line in the log |
|---|---|---|
| Script threw, or did not compile | 0 | `REPORT SCRIPT ERROR` |
| Import failed, or the file is already in the project | 0 | `REPORT: Import failed` |
| Analysis timed out | 0 | `Analysis timed out`; the partial program is saved, then `Import succeeded` |
| Program saved by a newer Ghidra | 0 | `created with a newer version` |
| Script or program not found, project locked, bad path | 1 | `Abort due to` |

All run. The project is still saved after a script error, with the edits made before it. A job that must be trusted captures the log, fails on `^ERROR`, and has its last script write a result file that the caller then checks for.

## Options that surprise

- `-readOnly` still takes the project lock, so it fails beside an open window (run).
- `-process` runs analysis again unless `-noanalysis` is given (read). Post-scripts that change the program trigger one more pass (read).
- `-overwrite` is needed to import a file that is already in the project (run).
- `-recursive` descends into containers such as zip files. For a folder the default depth is 0, so archives inside it stay closed unless a depth is given (read).
- A raw binary needs `-processor`, and `-loader BinaryLoader` to stop another loader from claiming it. Loader options use their command-line names, `-loader-baseAddr`, not the names in the window. An unknown one is skipped with a warning (run through the API).
- Two processes cannot share one project. For parallel work give each its own project; five at once ran without trouble (run).
- `-deleteProject` only removes a project that this command created (read).

## Windows and Git Bash

- The `.bat` launcher drops everything after an empty argument: `one "" two` arrives as `one` (run). It mangles `!` in arguments (read).
- Git Bash turns `/folder` into `C:/Program Files/Git/folder` (run). Set `MSYS_NO_PATHCONV=1`.
- With no JDK found, the `.bat` launcher can stop at a question on stdin (read). Set `JAVA_HOME` to a JDK that meets `application.java.min` in `Ghidra/application.properties`, and redirect stdin from `/dev/null`.

## Java and scripts

- `analyzeHeadless` cannot run a `.py` script: `Ghidra was not started with PyGhidra` (run). Use a Java script, or `support/pyghidraRun -H` with the same arguments. `pyghidraRun` asks questions on stdin until PyGhidra is installed in an active virtual environment (read).
- The public class of a Java script has the same name as its file.
- `askString` and the other `ask` methods read the script arguments in order when there are any, and otherwise `<ScriptName>.properties` (read).
- `GHIDRA_HEADLESS_MAXMEM=8G` raises the heap from its default of 2 GB (read).
- `pyghidra.ghidra_script(path, project, program, args)` runs an existing script, Java included, from the session and returns its output (run).
- Many shipped scripts refuse to run without a window. Look for `isRunningHeadless` in the source before you rely on one.

## Shared projects

Read only, not run.

- `analyzeHeadless ghidra://host/repo/folder` commits to the server by default. Add `-readOnly` to prevent it.
- `-p` asks for the password on the console, and on stdin when there is none, so an unattended run hangs. Use a key with `-keystore`.
- A commit needs an exclusive checkout; a file checked out otherwise is skipped with an error in the log.

## Debugger

Read only, not run. Ghidra's debugger needs its window: `TraceRmiPlugin` and `FlatDebuggerAPI` both work through an open tool. From a terminal, use `gdb`, `lldb`, or `cdb`, and map addresses yourself:

```text
runtime address = static address - program.getImageBase() + address where the module was loaded
```
