#!/usr/bin/env python3
"""Keep one Ghidra project open in a background JVM and run Python against it.

    ghidra_session.py doctor                              show the Ghidra, JDK and Python it would use
    ghidra_session.py start DIR/NAME [--create]           open a local project (DIR/NAME.gpr) for writing
    ghidra_session.py start DIR/NAME --view               read its last saved state, without taking its lock
    ghidra_session.py run script.py [ARG...]              run a file in the session (use - for stdin)
    ghidra_session.py run -c "CODE"                       run a one-liner
    ghidra_session.py wait                                keep waiting for a run that outlived --wait
    ghidra_session.py cancel                              cancel the Ghidra operation in progress
    ghidra_session.py status                              list sessions, running code and unsaved programs
    ghidra_session.py stop [--save | --discard]           close the project and release its lock

Needs only the Python standard library: it builds its own virtual environment from the
PyGhidra packages shipped with Ghidra. Options of `run` go before the script name.
Exit codes: 0 done, 1 failed, 2 usage, 3 still running.
"""
import argparse
import ast
import contextlib
import glob
import hashlib
import http.server
import io
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

WINDOWS = os.name == "nt"
IDLE_LIMIT = 4 * 3600
OUTPUT_LIMIT = 40000


def fail(message, code=1):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(code)


def home():
    base = os.environ.get("GHIDRA_SESSION_HOME")
    if not base:
        cache = os.environ.get("LOCALAPPDATA") if WINDOWS else os.environ.get("XDG_CACHE_HOME")
        base = Path(cache or Path.home() / ".cache") / "ghidra-session"
    path = Path(base)
    (path / "sessions").mkdir(parents=True, exist_ok=True)
    return path


# ---------------------------------------------------------------- discovery

def properties(install):
    text = (Path(install) / "Ghidra" / "application.properties").read_text(encoding="utf-8")
    return dict(line.split("=", 1) for line in text.splitlines() if "=" in line)


def version_key(install):
    try:
        numbers = [int(n) for n in re.findall(r"\d+", properties(install)["application.version"])]
    except (OSError, KeyError):
        numbers = []
    return numbers


def is_install(path):
    # A source checkout has application.properties too, but no support/LaunchSupport.jar.
    return (Path(path) / "Ghidra" / "application.properties").is_file() and \
        (Path(path) / "support" / "LaunchSupport.jar").is_file()


def find_installs():
    user = Path.home()
    patterns = [user / "ghidra*", user / "*" / "ghidra_*", "/opt/ghidra*", "/usr/share/ghidra",
                "/usr/local/ghidra*", "/Applications/ghidra*", "/opt/homebrew/Cellar/ghidra/*/libexec",
                "/usr/local/Cellar/ghidra/*/libexec"]
    for root in filter(None, map(os.environ.get, ("LOCALAPPDATA", "ProgramFiles"))):
        patterns += [Path(root) / "ghidra_*", Path(root) / "*" / "ghidra_*",
                     Path(root) / "*" / "*" / "ghidra_*"]
    if WINDOWS:
        patterns += ["C:/ghidra*", "C:/*/ghidra_*"]
    found = {str(Path(p).resolve()) for pattern in patterns for p in glob.glob(str(pattern))
             if is_install(p)}
    return sorted(found, key=version_key, reverse=True)


def find_install(explicit):
    chosen = explicit or os.environ.get("GHIDRA_INSTALL_DIR")
    if chosen:
        if not is_install(chosen):
            fail(f"{chosen} is not an installed Ghidra (a source checkout does not count)")
        return str(Path(chosen).resolve())
    installs = find_installs()
    if not installs:
        fail("no Ghidra found; pass --install DIR or set GHIDRA_INSTALL_DIR")
    releases = [i for i in installs if properties(i).get("application.release.name") == "PUBLIC"]
    return (releases or installs)[0]


def java_major(java_home):
    try:
        text = (Path(java_home) / "release").read_text(encoding="utf-8")
        match = re.search(r'JAVA_VERSION="(?:1\.)?(\d+)', text)
        compiler = Path(java_home) / "bin" / ("javac.exe" if WINDOWS else "javac")
        return int(match.group(1)) if match and compiler.exists() else 0
    except OSError:
        return 0


def find_java(install, explicit):
    needed = int(properties(install).get("application.java.min") or 21)
    override = ""
    launch = Path(install) / "support" / "launch.properties"
    if launch.exists():
        match = re.search(r"^JAVA_HOME_OVERRIDE=(.+)$", launch.read_text(encoding="utf-8"), re.M)
        override = match.group(1).strip() if match else ""
    patterns = [explicit, os.environ.get("JAVA_HOME"), override,
                Path(install).parent / "jdk*", Path(install) / "jdk*",
                Path.home() / ".jdks" / "*", Path.home() / ".gradle" / "jdks" / "*",
                "/usr/lib/jvm/*", "/Library/Java/JavaVirtualMachines/*/Contents/Home",
                "/opt/homebrew/opt/openjdk*/libexec/openjdk.jdk/Contents/Home"]
    if WINDOWS:
        root = os.environ.get("ProgramFiles", "C:/Program Files")
        patterns += [f"{root}/{vendor}/*jdk*" for vendor in
                     ("Java", "Eclipse Adoptium", "Microsoft", "Zulu", "Amazon Corretto", "BellSoft")]
    for pattern in filter(None, patterns):
        for candidate in sorted(glob.glob(str(pattern)), reverse=True):
            if java_major(candidate) >= needed:
                return str(Path(candidate).resolve())
    fail(f"no JDK {needed} or later found for {install}; pass --java DIR")


def venv_python(install, base_python):
    wheels = Path(install) / "Ghidra" / "Features" / "PyGhidra" / "pypkg" / "dist"
    packages = sorted(wheels.glob("pyghidra-*.whl"))
    if not packages:
        fail(f"no PyGhidra package in {wheels}; this tool needs Ghidra 12.0 or later")
    version = packages[-1].name.split("-")[1]
    tag = subprocess.check_output(
        [base_python, "-c", "import sys;print('%d.%d' % sys.version_info[:2])"], text=True).strip()
    env = home() / f"venv-pyghidra{version}-py{tag}"
    python = env / ("Scripts/python.exe" if WINDOWS else "bin/python")
    if (env / "ready").exists():
        return str(python)
    print(f"preparing {env} (once)", file=sys.stderr)
    subprocess.run([base_python, "-m", "venv", "--clear", str(env)], check=True)
    pip = [str(python), "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
           "-f", str(wheels), f"pyghidra=={version}"]
    offline = subprocess.run(pip + ["--no-index"], capture_output=True, text=True)
    if offline.returncode:
        # Ghidra ships JPype wheels for some Python versions only; others need a compiler or PyPI.
        print("the packages shipped with Ghidra did not install, trying PyPI", file=sys.stderr)
        online = subprocess.run(pip, capture_output=True, text=True)
        if online.returncode:
            fail(f"could not install PyGhidra with Python {tag}; pass --python with a version that "
                 f"has a jpype1 wheel in {wheels}\n{online.stderr[-1500:]}")
    (env / "ready").touch()
    return str(python)


# ---------------------------------------------------------------- client

def project_id(text):
    path = Path(text).expanduser()
    if path.suffix == ".gpr":
        path = path.with_suffix("")
    return path.parent.resolve() / path.name


def state_file(project, view):
    key = f"{os.path.normcase(str(project))}|{'view' if view else 'write'}"
    return home() / "sessions" / (hashlib.sha256(key.encode()).hexdigest()[:16] + ".json")


def call(state, path, body=None, timeout=30):
    request = urllib.request.Request(
        f"http://127.0.0.1:{state['port']}{path}", data=json.dumps(body or {}).encode(),
        headers={"Authorization": state["token"], "Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        return json.load(error)


def live_sessions():
    sessions = []
    for file in (home() / "sessions").glob("*.json"):
        try:
            state = json.loads(file.read_text(encoding="utf-8"))
            state["status"] = call(state, "/status", timeout=10)
            sessions.append(state)
        except (urllib.error.URLError, ConnectionError, ValueError):
            file.unlink(missing_ok=True)
        except OSError:
            pass
    return sessions


def pick_session(project, view=False):
    sessions = [s for s in live_sessions() if s["view"] or not view]
    if project:
        wanted = os.path.normcase(str(project_id(project)))
        sessions = [s for s in sessions if os.path.normcase(s["project"]) == wanted]
    if not sessions:
        fail("no session is open; run: ghidra_session.py start DIR/NAME")
    if len({s["project"] for s in sessions}) == 1:
        sessions.sort(key=lambda s: s["view"])  # the writable session unless --view was given
    elif len(sessions) > 1:
        fail("several sessions are open, choose one with --project:\n" +
             "\n".join(f"  {s['project']}{' (view)' if s['view'] else ''}" for s in sessions))
    return sessions[0]


def follow(state, wait):
    deadline = time.time() + wait
    delay = 0.05
    while True:
        job = call(state, "/job")
        if job.get("error"):
            fail(job["error"])
        if job["done"]:
            break
        if time.time() > deadline:
            print(f"still running after {wait}s; collect it with: ghidra_session.py wait", file=sys.stderr)
            sys.exit(3)
        time.sleep(delay)
        delay = min(delay * 1.5, 1)
    text = job["output"]
    if len(text) > OUTPUT_LIMIT:
        handle, name = tempfile.mkstemp(prefix="ghidra-output-", suffix=".txt")
        with os.fdopen(handle, "w", encoding="utf-8") as full:
            full.write(text)
        text = text[:OUTPUT_LIMIT] + f"\n... cut at {OUTPUT_LIMIT} characters, full output: {name}\n"
    sys.stdout.write(text)
    sys.exit(0 if job["ok"] else 1)


def command_doctor(args):
    install = find_install(args.install)
    info = properties(install)
    print(f"ghidra  {install}  ({info['application.version']} {info['application.release.name']})")
    for other in find_installs():
        if other != install:
            print(f"        also installed: {other}")
    print(f"java    {find_java(install, args.java)}")
    print(f"python  {args.python}")


def command_start(args):
    project = project_id(args.project)
    exists = Path(f"{project}.gpr").exists()
    if not exists and (args.view or not args.create):
        fail(f"{project}.gpr does not exist" + ("" if args.view else "; add --create to make it"))
    file = state_file(project, args.view)
    for state in live_sessions():
        if state["project"] == str(project) and state["view"] == args.view:
            print(f"already open: {project}")
            return
    install = find_install(args.install)
    java = find_java(install, args.java)
    python = venv_python(install, args.python)
    project.parent.mkdir(parents=True, exist_ok=True)
    log = file.with_suffix(".log")
    config = {"project": str(project), "view": args.view, "create": not exists, "install": install,
              "java": java, "heap": args.heap, "state": str(file), "log": str(log)}
    options = {"creationflags": 0x08000000 | 0x00000200} if WINDOWS else {"start_new_session": True}
    with open(log, "w", encoding="utf-8") as output:
        process = subprocess.Popen([python, "-X", "utf8", __file__, "_serve", json.dumps(config)],
                                   stdin=subprocess.DEVNULL, stdout=output, stderr=output, **options)
    deadline = time.time() + 180
    while not file.exists():
        if process.poll() is not None or time.time() > deadline:
            if process.poll() is None:
                process.kill()
            text = log.read_text(encoding="utf-8", errors="replace")
            if "LockException" in text:
                fail(f"{project} is open in another Ghidra (window, headless run or session). Ask for it "
                     "to be closed, or read its last saved state with --view. Leave the lock file alone.")
            fail(f"Ghidra did not start; log {log}:\n{text[-3000:]}")
        time.sleep(0.2)
    info = properties(install)
    print(f"open: {project}{' (view, read-only)' if args.view else ''}\n"
          f"ghidra {info['application.version']} {info['application.release.name']} at {install}")


def command_run(args):
    late = [a for a in args.args if a.split("=")[0] in ("--wait", "--project", "--view")]
    if late:
        fail(f"put {late[0]} before the script name", 2)
    if args.code is not None:
        name, code, rest = "<command>", args.code, ([args.file] if args.file else []) + args.args
    elif args.file in (None, "-"):
        name, code, rest = "<stdin>", sys.stdin.buffer.read().decode("utf-8-sig"), args.args
    else:
        name, rest = str(Path(args.file).resolve()), args.args
        code = Path(args.file).read_text(encoding="utf-8-sig")
    state = pick_session(args.project, args.view)
    reply = call(state, "/run", {"name": name, "code": code, "args": rest, "cwd": os.getcwd()})
    if reply.get("error"):
        fail(reply["error"])
    follow(state, args.wait)


def command_status(_args):
    sessions = live_sessions()
    if not sessions:
        print("no session is open")
    for state in sessions:
        status = state["status"]
        print(f"{state['project']}{' (view)' if state['view'] else ''}  ghidra {state['install']}\n"
              f"  running: {status['running'] or 'nothing'}\n"
              f"  unsaved: {', '.join(status['unsaved']) or 'nothing'}\n  log: {state['log']}")


def command_stop(args):
    state = pick_session(args.project, args.view)
    reply = call(state, "/stop", {"save": args.save, "discard": args.discard}, timeout=600)
    if reply.get("error"):
        fail(reply["error"])
    file = Path(state["state"])
    deadline = time.time() + 60
    while file.exists() and time.time() < deadline:
        time.sleep(0.1)
    print(f"closed: {state['project']}")


# ---------------------------------------------------------------- server

class Session:
    def __init__(self, config):
        import pyghidra
        launcher = pyghidra.HeadlessPyGhidraLauncher(install_dir=Path(config["install"]))
        launcher.java_home = Path(config["java"])
        if config["heap"]:
            launcher.add_vmargs(f"-Xmx{config['heap']}")
        launcher.start()
        from java.lang import Object
        self.pyghidra = pyghidra
        self.view = config["view"]
        self.consumer = Object()
        self.programs = {}
        self.decompilers = {}
        self.monitor = None
        self.job = None
        self.used = time.time()
        project = Path(config["project"])
        if self.view:
            from ghidra.framework.data import DefaultProjectData
            from ghidra.framework.model import ProjectLocator
            # Not writable: no lock is taken, so this can sit beside an open Ghidra window.
            self.project = None
            self.data = DefaultProjectData(
                ProjectLocator(str(project.parent), project.name), False, False)
        else:
            self.project = pyghidra.open_project(str(project.parent), project.name,
                                                 create=config["create"])
            self.data = self.project.getProjectData()
        self.names = {"__name__": "__main__", "pyghidra": pyghidra, "project": self.project,
                      "install": config["install"],
                      "files": self.files, "load": self.load, "program": self.program,
                      "analyze": self.analyze, "function": self.function, "high": self.high,
                      "decompile": self.decompile, "results": self.results,
                      "rename": self.rename, "tx": self.tx, "save": self.save}

    # Helpers visible to the code sent by `run`.

    def files(self, start="/"):
        """Paths of every file in the project."""
        found = []

        def walk(folder):
            found.extend(str(f.getPathname()) for f in folder.getFiles())
            for child in folder.getFolders():
                walk(child)
        walk(self.data.getFolder(start))
        return found

    def program(self, path=None, upgrade=False):
        """Open a program and keep it open. The path may be omitted when only one is open."""
        from ghidra.util.exception import VersionException
        if path is None:
            if len(self.programs) != 1:
                which = f"several are open: {list(self.programs)}" if self.programs else \
                    f"none is open: {self.files()}"
                raise ValueError(f"say which program, {which}")
            return next(iter(self.programs.values()))
        path = "/" + path.strip("/")
        if path not in self.programs:
            file = self.data.getFile(path)
            if file is None:
                raise FileNotFoundError(f"{path} is not in the project: {self.files()}")
            try:
                if self.view:
                    opened = file.getReadOnlyDomainObject(self.consumer, -1, self.new_monitor())
                else:
                    opened = file.getDomainObject(self.consumer, upgrade, False, self.new_monitor())
            except VersionException as error:
                if not error.isUpgradable():
                    raise RuntimeError(f"{path} was saved by a newer Ghidra") from None
                raise RuntimeError(
                    f"{path} was saved by an older Ghidra. Upgrading is permanent: the older version can no "
                    "longer open it. Use that version (--install), or work on a copy of the project "
                    "with program(path, upgrade=True)") from None
            self.programs[path] = opened
        return self.programs[path]

    def load(self, file, name=None, folder="/", language=None, compiler=None, loader=None,
             loader_args=None, analyze=True):
        """Import a file, analyze it, save it and return the open program."""
        if self.view:
            raise RuntimeError("this session is a read-only view")
        if loader_args:
            self.check_loader_args(str(file), loader, loader_args)
        builder = self.pyghidra.program_loader().project(self.project).source(str(file)) \
            .projectFolderPath(folder).name(name or Path(str(file)).name) \
            .monitor(self.new_monitor())
        if language:
            builder = builder.language(language)
        if compiler:
            builder = builder.compiler(compiler)
        if loader:
            builder = builder.loaders(loader)
        for key, value in (loader_args or {}).items():
            builder = builder.addLoaderArg(key, str(value))
        with builder.load() as results:
            results.save(self.new_monitor())
            path = str(results.getPrimary().getSavedDomainFile().getPathname())
        opened = self.program(path)
        if analyze:
            self.analyze(opened)
            self.save(opened)
        return opened

    def check_loader_args(self, file, loader, loader_args):
        # Ghidra only logs a warning for an option it does not know, then imports without it.
        from ghidra.app.util.bin import FileByteProvider
        from ghidra.app.util.opinion import LoaderService
        from java.io import File
        from java.nio.file import AccessMode
        provider = FileByteProvider(File(file), None, AccessMode.READ)
        try:
            for entry in LoaderService.getAllSupportedLoadSpecs(provider).entrySet():
                candidate = entry.getKey()
                if loader and loader not in (str(candidate.getClass().getSimpleName()), candidate.getName()):
                    continue
                options = candidate.getDefaultOptions(provider, next(iter(entry.getValue())), None, False, False)
                known = {str(o.getArg()).lower(): str(o.getName()) for o in options if o.getArg()}
                unknown = [key for key in loader_args if key.lower() not in known]
                if unknown:
                    raise ValueError(f"{candidate.getName()} has no option {unknown}; it accepts {known}")
                return
        finally:
            provider.close()

    def analyze(self, program, timeout=None):
        """Run auto-analysis to the end. Raises when it was cut short. Does not save."""
        from ghidra.program.util import GhidraProgramUtilities
        monitor = self.new_monitor()
        timer = threading.Timer(timeout, monitor.cancel) if timeout else None
        started = time.time()
        if timer:
            timer.daemon = True
            timer.start()
        try:
            GhidraProgramUtilities.resetAnalysisFlags(program)
            self.pyghidra.analyze(program, monitor)
        finally:
            if timer:
                timer.cancel()
        self.new_monitor()  # pyghidra.analyze cancels the one it was given, even on success
        if not GhidraProgramUtilities.isAnalyzed(program):
            raise TimeoutError(f"analysis stopped after {time.time() - started:.0f}s: results are partial")

    def function(self, where, program=None):
        """A Function from a Function, a name, or an address (text or integer) inside it."""
        if hasattr(where, "getEntryPoint"):
            return where
        program = program or self.program()
        manager = program.getFunctionManager()
        if isinstance(where, str):
            named = [f for f in manager.getFunctions(True) if where in (f.getName(), f.getName(True))]
            if len(named) > 1:
                raise ValueError(f"{where} names several functions: {[str(f.getEntryPoint()) for f in named]}")
            if named:
                return named[0]
            address = program.getAddressFactory().getAddress(where.removeprefix("0x"))
        elif isinstance(where, int):
            address = program.getAddressFactory().getDefaultAddressSpace().getAddress(where)
        else:
            address = where
        found = manager.getFunctionContaining(address) if address else None
        if found is None:
            raise LookupError(f"no function at or named {where}")
        return found

    def results(self, where, program=None, timeout=60):
        """Completed DecompileResults, or an exception with the reason."""
        from ghidra.app.decompiler import DecompileOptions, DecompInterface
        function = self.function(where, program)
        owner = function.getProgram()
        key = int(owner.getUniqueProgramID())
        interface = self.decompilers.get(key)
        if interface is None:
            interface = DecompInterface()
            options = DecompileOptions()
            options.grabFromProgram(owner)
            interface.setOptions(options)
            if not interface.openProgram(owner):
                raise RuntimeError(f"decompiler did not start: {interface.getLastMessage()}")
            self.decompilers[key] = interface
        result = interface.decompileFunction(function, timeout, self.monitor or self.new_monitor())
        if not result.decompileCompleted():
            self.decompilers.pop(key).dispose()
            raise RuntimeError(f"{function} did not decompile: {result.getErrorMessage() or 'no reason given'}")
        return result

    def decompile(self, where, program=None, timeout=60):
        """C text of a function, as the program is now, edits included."""
        return str(self.results(where, program, timeout).getDecompiledFunction().getC())

    def high(self, where, program=None, timeout=60):
        """HighFunction (symbols, tokens, p-code) of the function as the program is now."""
        return self.results(where, program, timeout).getHighFunction()

    def rename(self, where, names, program=None):
        """Rename or retype decompiler variables: {"uVar1": "count", "param_1": ("lic", datatype)}."""
        from ghidra.program.model.pcode import HighFunctionDBUtil
        from ghidra.program.model.symbol import SourceType
        # One snapshot for all: each rename renumbers the remaining automatic names.
        symbols = {str(s.getName()): s for s in self.high(where, program).getLocalSymbolMap().getSymbols()}
        missing = [old for old in names if old not in symbols]
        if missing:
            raise LookupError(f"no variable {missing}; there are {list(symbols)}")
        for old, new in names.items():
            name, datatype = new if isinstance(new, tuple) else (new, None)
            HighFunctionDBUtil.updateDBVariable(symbols[old], name, datatype, SourceType.USER_DEFINED)

    def tx(self, program=None, description="edit"):
        """Transaction for a `with` block: kept on success, rolled back on an exception."""
        if self.view:
            raise RuntimeError("this session is a read-only view")
        return self.pyghidra.transaction(program or self.program(), description)

    def save(self, program=None):
        """Write one program, or all of them, to the project."""
        for path, opened in self.programs.items():
            if (program is None or opened == program) and opened.isChanged():
                opened.save("ghidra-session", self.new_monitor())
                if opened.isChanged():
                    raise RuntimeError(f"{path} was not saved")

    # Plumbing.

    def new_monitor(self):
        from ghidra.util.task import TaskMonitorAdapter
        self.monitor = TaskMonitorAdapter(True)
        self.names["monitor"] = self.monitor
        return self.monitor

    def unsaved(self):
        return [] if self.view else [p for p, opened in self.programs.items() if opened.isChanged()]

    def running(self):
        return self.job["name"] if self.job and not self.job["done"] else None

    def run(self, request):
        output = io.StringIO()
        job = {"name": request["name"], "done": False, "ok": False, "buffer": output}
        self.job = job
        self.new_monitor()

        def work():
            try:
                os.chdir(request["cwd"])
                self.names["args"] = request["args"]
                tree = ast.parse(request["code"], request["name"])
                last = None
                if tree.body and isinstance(tree.body[-1], ast.Expr):
                    last = ast.Expression(tree.body.pop().value)
                # Running the caller's code is the purpose of this tool. Only a local process that can
                # read the owner-only state file knows the token that lets a request get here.
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    exec(compile(tree, request["name"], "exec"), self.names)
                    if last is not None:
                        value = eval(compile(last, request["name"], "eval"), self.names)
                        if value is not None:
                            print(value)
                job["ok"] = True
            except SystemExit as error:
                job["ok"] = error.code in (None, 0)
                if isinstance(error.code, str):
                    output.write(error.code + "\n")
            except BaseException as error:  # a Java exception is not always an Exception
                kept = error.__traceback__.tb_next if error.__traceback__ else None
                output.write("".join(traceback.format_exception(type(error), error, kept)))
                if hasattr(error, "stacktrace"):
                    output.write("\n".join(str(error.stacktrace()).splitlines()[:12]) + "\n")
            finally:
                self.used = time.time()
                job["done"] = True
        threading.Thread(target=work, daemon=True).start()

    def close(self):
        for interface in self.decompilers.values():
            interface.dispose()
        for opened in self.programs.values():
            opened.release(self.consumer)
        (self.data if self.view else self.project).close()


def serve(config):
    session = Session(config)
    token = secrets.token_hex(32)
    state = Path(config["state"])

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            if not secrets.compare_digest(self.headers.get("Authorization", ""), token):
                return self.reply({"error": "wrong token"}, 403)
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            if self.path == "/status":
                return self.reply({"running": session.running(), "unsaved": session.unsaved()})
            if self.path == "/job":
                job = session.job
                if job is None:
                    return self.reply({"error": "nothing has run in this session"})
                return self.reply({"done": job["done"], "ok": job["ok"], "output": job["buffer"].getvalue()})
            if self.path == "/cancel":
                session.monitor and session.monitor.cancel()
                return self.reply({})
            if session.running():
                return self.reply({"error": f"busy with {session.running()}; use wait or cancel"})
            if self.path == "/run":
                session.run(body)
                return self.reply({})
            if self.path == "/stop":
                if body.get("save"):
                    session.save()
                if session.unsaved() and not body.get("discard"):
                    return self.reply({"error": f"unsaved changes in {', '.join(session.unsaved())}; "
                                                "stop with --save or --discard"})
                self.reply({})
                threading.Thread(target=server.shutdown, daemon=True).start()
                return None
            return self.reply({"error": "unknown request"}, 404)

        def reply(self, data, code=200):
            payload = json.dumps(data).encode()
            self.send_response(code)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)

    def idle():
        while True:
            time.sleep(60)
            if time.time() - session.used > IDLE_LIMIT and not session.running() and not session.unsaved():
                server.shutdown()
                return
    threading.Thread(target=idle, daemon=True).start()
    record = dict(config, port=server.server_port, token=token, pid=os.getpid())
    draft = state.with_suffix(".tmp")
    with os.fdopen(os.open(draft, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as handle:
        json.dump(record, handle)
    draft.replace(state)
    try:
        server.serve_forever()
        session.close()
    finally:
        state.unlink(missing_ok=True)
        sys.stdout.flush()
        os._exit(0)  # JVM threads would otherwise keep the process alive


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "_serve":
        return serve(json.loads(sys.argv[2]))
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name, function):
        command = commands.add_parser(name)
        command.set_defaults(function=function)
        return command
    doctor, start = add("doctor", command_doctor), add("start", command_start)
    for command in (doctor, start):
        command.add_argument("--install", help="Ghidra folder (default: the newest release found)")
        command.add_argument("--java", help="JDK folder")
        command.add_argument("--python", default=sys.executable, help="Python for the environment")
    start.add_argument("project", help="DIR/NAME or DIR/NAME.gpr")
    start.add_argument("--create", action="store_true", help="create the project when it is missing")
    start.add_argument("--view", action="store_true", help="read-only, does not take the lock")
    start.add_argument("--heap", help="Java heap, such as 8g (default: a quarter of the memory)")
    run = add("run", command_run)
    run.add_argument("-c", dest="code", help="code to run")
    run.add_argument("file", nargs="?", help="script, or - for stdin")
    run.add_argument("args", nargs=argparse.REMAINDER, help="available as the list `args`")
    wait = add("wait", lambda a: follow(pick_session(a.project, a.view), a.wait))
    for command in (run, wait):
        command.add_argument("--wait", type=int, default=100, help="seconds before giving control back")
    cancel = add("cancel", lambda a: call(pick_session(a.project, a.view), "/cancel") and None)
    add("status", command_status)
    stop = add("stop", command_stop)
    stop.add_argument("--save", action="store_true", help="save every changed program first")
    stop.add_argument("--discard", action="store_true", help="drop unsaved changes")
    for command in (run, wait, cancel, stop):
        command.add_argument("--project", help="needed when several projects are open")
        command.add_argument("--view", action="store_true", help="the read-only session of that project")
    args = parser.parse_args()
    args.function(args)


if __name__ == "__main__":
    main()
