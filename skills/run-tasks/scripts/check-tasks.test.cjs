const assert = require("node:assert/strict");
const { execFileSync, spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const test = require("node:test");

const script = path.join(__dirname, "check-tasks.cjs");

function fixture(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), "factory-check-"));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const git = (...args) => execFileSync("git", args, { cwd, encoding: "utf8", input: "" }).trim();
  git("init", "-q");
  git("config", "user.name", "Test");
  git("config", "user.email", "test@example.invalid");
  const tree = git("mktree");
  const base = git("commit-tree", tree, "-m", "base");
  const a = git("commit-tree", tree, "-p", base, "-m", "first");
  const b = git("commit-tree", tree, "-p", a, "-m", "second");
  git("branch", "feature", b);
  git("branch", "first", a);
  git("branch", "second", b);
  fs.writeFileSync(path.join(cwd, "brief.md"), "**Done when:**\n- C1 Start\n- C2 Stop\n**Not now:** Optional work\n");
  const task = (id, name, sha) => [
    "## T" + id + " · " + name, "Status: accepted", "Kind: change", "Covers: C" + id,
    "Depends on: none", "Review: read", "Done when: Exit is zero.", "Task branch: " + name,
    "Commit: " + sha, "Tree: " + tree,
  ].join("\n");
  const first = task(1, "first", a);
  const second = task(2, "second", b);
  const plan = first + "\n" + second;
  const keys = {
    "Task branch": "taskBranch", Commit: "commit", Tree: "tree", Landed: "landed",
    PR: "pr", "Pending CI": "pendingCi", Evidence: "evidence",
  };
  function write(text) {
    const tasks = {};
    const sections = text.split(/^## /m).map(section => {
      const id = section.match(/^(T\d+) ·/)?.[1];
      return section.replace(/^(Task branch|Commit|Tree|Landed|PR|Pending CI|Evidence):[ \t]*(.*)\n?/gm, (_, name, value) => {
        (tasks[id] ||= {})[keys[name]] = value;
        return "";
      });
    });
    fs.writeFileSync(path.join(cwd, "tasks.md"), "Branch: feature\n" + sections.join("## ") + "\n");
    fs.writeFileSync(path.join(cwd, "state.json"), JSON.stringify({ tasks }));
  }
  function check(text, expected, ...args) {
    write(text);
    const result = spawnSync(process.execPath, [script, "tasks.md", ...args], { cwd, encoding: "utf8" });
    if (expected) {
      assert.equal(result.status, 1, result.stdout);
      assert.match(result.stderr, expected);
    } else {
      assert.equal(result.status, 0, result.stderr);
      return result.stdout.trim();
    }
  }
  function change(name, parent) {
    fs.writeFileSync(path.join(cwd, name), name);
    git("add", name);
    const snapshot = git("write-tree");
    const sha = git("commit-tree", snapshot, "-p", parent, "-m", name);
    git("branch", "-f", name, sha);
    return { sha, snapshot };
  }
  return { check, cwd, git, change, first, second, plan, tree, base, a, b };
}

test("publication follows prerequisites through proofs and waits", (t) => {
  const { check, git, first, second, tree, base, b } = fixture(t);
  const solo = git("commit-tree", tree, "-p", base, "-m", "solo");
  git("branch", "solo", solo);
  const proof = second.replace("change", "proof").replace("none", "T1");
  const wait = proof.replace("T2", "T3").replace("T1", "T2").replace("proof", "wait").split("Task branch:")[0] + "Evidence: approval";
  const last = second.replace("T2", "T4").replace("none", "T3").replaceAll("second", "solo").replace(b, solo);
  check([first, proof, wait, last].join("\n"), /missing prerequisite T1/, "--publish", base, solo, "T4");
  check([first, proof, wait, second.replace("T2", "T4").replace("none", "T3")].join("\n"), null, "--publish", base, b, "T1", "T4");
});

test("publication checks the selected branches without blocking on unrelated drift", (t) => {
  const { check, git, plan, base, a, b } = fixture(t);
  git("branch", "-f", "second", a);
  assert.equal(check(plan, null, "--publish", base, a, "T1"), "OK --publish T1");
  check(plan, /stale branch second/, "--publish", a, b, "T2");
  check(plan, /stale branch second/);
});

test("closure rejects an unrelated landing and accepts an equivalent squash", (t) => {
  const { check, git, change, first, second, tree, a, b, base } = fixture(t);
  const { sha, snapshot } = change("second", a);
  const squash = git("commit-tree", snapshot, "-p", a, "-m", "squashed");
  const landed = (task, commit) => task.replace("accepted", "delivered") + "\nLanded: " + commit;
  const done = target => landed(first, a) + "\n" + landed(second.replace(b, sha).replace(tree, snapshot), target);
  check(done(a), /T2.*landing/, "--close", a);
  check(done(squash), null, "--close", squash);
  const reverted = git("commit-tree", tree, "-p", squash, "-m", "restore base");
  check(done(reverted), /T2.*landing/, "--close", reverted);
});

test("every criterion needs a task, and the plan has no Later section", (t) => {
  const { check, first, plan } = fixture(t);
  check(first, /C2/);
  check(first.replace("C1", "C1, C3"), /C3/);
  check(first + "\n## Later\n- C2 | Run the trial", /Later/);
  check(plan + "\n## Changelog\n- 2026-12-17: T2 added after T1 found a race.");
});

test("task records live in state.json, and --migrate moves them there", (t) => {
  const { check, plan } = fixture(t);
  const cwd = process.cwd();
  check(plan);
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "factory-migrate-"));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  fs.writeFileSync(path.join(dir, "brief.md"), "**Done when:**\n- C1 Start\n");
  fs.writeFileSync(path.join(dir, "tasks.md"), [
    "Branch: feature", "Prior evidence: abc", "## T1 · first", "Status: to review", "Kind: change",
    "Covers: C1", "Depends on: none", "Review: read", "Done when: Exit is zero.",
    "Task branch: first", "Commit: 1234", "Tree: 5678", "Pending CI: macOS", "",
  ].join("\n"));
  const run = (...args) => spawnSync(process.execPath, [script, "tasks.md", ...args], { cwd: dir, encoding: "utf8" });
  assert.match(run().stderr, /Move Prior evidence to state.json/);
  assert.equal(run("--migrate").status, 0);
  const state = JSON.parse(fs.readFileSync(path.join(dir, "state.json"), "utf8"));
  assert.deepEqual(state, { tasks: { T1: { taskBranch: "first", commit: "1234", tree: "5678", pendingCi: "macOS" } }, priorEvidence: "abc" });
  assert.doesNotMatch(fs.readFileSync(path.join(dir, "tasks.md"), "utf8"), /Commit|Prior evidence/);
  assert.equal(process.cwd(), cwd);
});

test("rejects duplicate IDs, cycles, unknown or unaccepted prerequisites", (t) => {
  const { check, plan, first, second } = fixture(t);
  check(plan.replace("T2", "T1"), /Duplicate.*T1/);
  check(plan.replace("none", "T9"), /T9/);
  check(plan.replace("none", "T2").replace("none", "T1"), /cycle/i);
  check(first.replace("accepted", "to review") + "\n" + second.replace("none", "T1"), /T1/);
  check(plan + "\nReview findings: a long discussion", /commit/i);
});

test("selective delivery rejects a hidden predecessor even with identical trees", (t) => {
  const { check, plan, base, a, b } = fixture(t);
  check(plan, /range/i, "--publish", base, b, "T2");
  check(plan, null, "--publish", a, b, "T2");
  check(plan, null, "--publish", base, b, "T1", "T2");
  check(plan.replace("accepted", "to review"), /accepted/i, "--publish", base, a, "T1");
  check(plan.replace("Kind: change", "Kind: proof"), /change/i, "--publish", base, a, "T1");
});

test("checks the tested snapshot and branch tip", (t) => {
  const { check, git, plan, tree, b } = fixture(t);
  check(plan.replace(tree, b), /tree/i);
  git("branch", "-f", "first", b);
  check(plan, /first/);
});

test("a stale candidate cannot advance a moved default branch", (t) => {
  const { check, git, plan, tree, base, b } = fixture(t);
  const newBase = git("commit-tree", tree, "-p", base, "-m", "remote update");
  check(plan, /range/i, "--publish", newBase, b, "T1", "T2");
});

test("a selected change needs its actual prerequisites on the target", (t) => {
  const { check, git, first, second, tree, base, b } = fixture(t);
  const standalone = git("commit-tree", tree, "-p", base, "-m", "second alone");
  git("branch", "-f", "second", standalone);
  const plan = first + "\n" + second.replace("none", "T1").replace(b, standalone);
  check(plan, /prerequisite T1/i, "--publish", base, standalone, "T2");
});

test("closure requires integration on the default branch and resolved CI", (t) => {
  const { check, first, second, a, b } = fixture(t);
  const landed = (task, sha) => task.replace("accepted", "delivered") + "\nLanded: " + sha;
  const done = landed(first, a) + "\n" + landed(second, b);
  check(done, null, "--close", b);
  check(done, /default/i, "--close", a);
  check(done + "\nPending CI: macOS", /CI/);
});

test("a confirmed wait and a recorded proof need no shipping commit", (t) => {
  const { check, first, b } = fixture(t);
  const wait = ["## T2 · Wait", "Kind: wait", "Status: delivered", "Covers: C2", "Depends on: T1", "Review: read", "Done when: Upstream confirms."].join("\n");
  const done = first.replace("change", "proof").replace("accepted", "delivered") + "\n" + wait;
  check(done, /Evidence/);
  check(done + "\nEvidence: upstream #18", null, "--close", b);
});

test("a closed brief needs no Git records once cleanup removed them", (t) => {
  const { check, cwd, first, second, a, b } = fixture(t);
  const gone = "f".repeat(40);
  const landed = (task, sha) => task.replace("accepted", "delivered").replace(sha, gone) + "\nLanded: " + gone;
  const done = landed(first, a) + "\n" + landed(second, b);
  check(done, /object|Invalid commit/i);
  fs.appendFileSync(path.join(cwd, "brief.md"), "**Delivered:** 2026-12-20, landed on main\n");
  assert.match(check(done), /closed/);
  check(first + "\n" + landed(second, b), /T1 has not been delivered/);
});
