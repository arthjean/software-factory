const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");

const states = ["todo", "blocked", "running", "to review", "accepted", "submitted", "integrated", "delivered"];
const git = (...args) => execFileSync("git", args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
const read = file => fs.readFileSync(file, "utf8").replace(/\r/g, "");
const recordFields = {
  "Task branch": "taskBranch", Commit: "commit", Tree: "tree", Landed: "landed",
  PR: "pr", "Pending CI": "pendingCi", Evidence: "evidence",
};
const recordLine = /^(Task branch|Commit|Tree|Landed|PR|Pending CI|Evidence|Prior evidence):[ \t]*(.*)\n?/gm;
const statePath = file => path.join(path.dirname(file), "state.json");

function readState(file) {
  const target = statePath(file);
  if (!fs.existsSync(target)) return { tasks: {} };
  const state = JSON.parse(read(target));
  requireThat(state && typeof state.tasks === "object" && !Array.isArray(state.tasks), "state.json needs a tasks object");
  return state;
}

function requireThat(condition, message) {
  if (!condition) throw new Error(message);
}

function commit(sha) {
  requireThat(/^(?:[a-f0-9]{40}|[a-f0-9]{64})$/.test(sha), "Expected a full commit ID: " + sha);
  requireThat(git("cat-file", "-t", sha) === "commit", "Invalid commit " + sha);
  return sha;
}

function included(sha, tip) {
  return git("merge-base", sha, tip) === sha;
}

function matchesLanding(reviewed, landed) {
  if (reviewed === landed || included(reviewed, landed)) return true;
  const delta = sha => git("diff-tree", "--root", "--no-commit-id", "--no-renames", "--no-abbrev", "--raw", "-r", "-z", sha);
  const changes = delta(reviewed);
  return changes.length > 0 && changes === delta(landed);
}

function field(text, name, optional = false) {
  const values = [...text.matchAll(new RegExp("^" + name + ":[ \\t]*(.*)$", "gm"))];
  requireThat(values.length <= 1, "Duplicate " + name);
  const value = values[0]?.[1].trim();
  requireThat(value || (optional && !values.length), "Missing " + name);
  return value;
}

function ids(value, prefix) {
  const list = value.split(",").map(id => id.trim());
  requireThat(list.every(id => new RegExp("^" + prefix + "[1-9][0-9]*$").test(id)), "Invalid IDs: " + value);
  return list;
}

function parse(file) {
  const brief = read(path.join(path.dirname(file), "brief.md"));
  const done = brief.split(/^(?:\*\*Done when:\*\*|## Done when)[ \t]*$/m)[1]?.split(/^(?:\*\*|## )/m)[0];
  const criteria = new Set();
  for (const line of (done || "").split("\n").filter(line => line.trim())) {
    const id = line.match(/^- (C[1-9]\d*) .+/)?.[1];
    requireThat(id && !criteria.has(id), "Missing or duplicate criterion ID: " + line);
    criteria.add(id);
  }
  requireThat(criteria.size, "No criteria in brief.md");
  const covered = new Set();
  function cover(value) {
    for (const id of ids(value, "C")) {
      requireThat(criteria.has(id), "Unknown criterion " + id);
      covered.add(id);
    }
  }

  const plan = read(file);
  requireThat(!/^(?:Notes|Review findings|Deviations|Implementation notes):/im.test(plan), "Move notes and review findings to the task commit");
  const misplaced = plan.match(/^(Task branch|Commit|Tree|Landed|PR|Pending CI|Evidence|Prior evidence):/m);
  requireThat(!misplaced, "Move " + misplaced?.[1] + " to state.json (run with --migrate)");
  const state = readState(file);
  const [header, ...sections] = plan.split(/^## /m);
  const branch = field(header, "Branch");
  git("check-ref-format", "refs/heads/" + branch);
  const tasks = new Map();
  for (const section of sections) {
    const heading = section.trimEnd().split("\n")[0];
    requireThat(heading !== "Later", "Turn every Later item into a task: the plan has no Later section");
    if (heading === "Changelog") continue;
    const id = section.match(/^(T[1-9]\d*)\s+· .+/)?.[1];
    requireThat(id, "Invalid task heading: " + section.split("\n")[0]);
    requireThat(!tasks.has(id), "Duplicate task " + id);
    const get = name => field(section, name);
    const kind = get("Kind");
    const status = get("Status");
    requireThat(["change", "proof", "wait"].includes(kind), id + " invalid kind");
    requireThat(states.includes(status), id + " invalid status");
    requireThat(/^(read|trust \(.+\))$/.test(get("Review")), id + " missing oracle or review level");
    get("Done when");
    cover(get("Covers"));
    const deps = get("Depends on");
    const record = state.tasks[id] || {};
    tasks.set(id, { id, kind, status, section, record, deps: deps === "none" ? [] : ids(deps, "T") });
  }
  requireThat(tasks.size, "No tasks");
  for (const id of Object.keys(state.tasks)) requireThat(tasks.has(id), "state.json names unknown task " + id);
  for (const id of criteria) requireThat(covered.has(id), "Uncovered criterion " + id);
  return { tasks, closed: /^\*\*Delivered:\*\*[ \t]*\S/m.test(brief) };
}

function checkGraph(tasks) {
  const active = new Set();
  const visited = new Set();
  function walk(id) {
    requireThat(tasks.has(id), "Unknown dependency " + id);
    requireThat(!active.has(id), "Dependency cycle at " + id);
    if (visited.has(id)) return;
    active.add(id);
    for (const dep of tasks.get(id).deps) walk(dep);
    active.delete(id);
    visited.add(id);
  }
  for (const id of tasks.keys()) walk(id);
  for (const { id, deps, status } of tasks.values()) {
    const minimum = states.indexOf(status) >= states.indexOf("accepted") ? "accepted"
      : ["running", "to review"].includes(status) ? "to review" : "todo";
    for (const dep of deps) {
      requireThat(states.indexOf(tasks.get(dep).status) >= states.indexOf(minimum), id + " waiting for " + dep);
    }
  }
}

function checkRecord(task) {
  const { id, kind, status, section, record } = task;
  const optional = name => record[recordFields[name]];
  const get = name => {
    const value = optional(name);
    requireThat(typeof value === "string" && value.trim(), id + " missing " + name + " in state.json");
    return value.trim();
  };
  if (status === "blocked") field(section, "Blocked");
  if (states.indexOf(status) < states.indexOf("to review")) return;
  if (status === "delivered") requireThat(!optional("Pending CI"), id + " still owes CI");
  if (status === "submitted" || status === "integrated") requireThat(kind === "change", id + " has no shipping change");
  if (status === "submitted") get("PR");
  if (kind === "wait" || (kind === "proof" && optional("Evidence"))) {
    get("Evidence");
    return;
  }
  task.sha = commit(get("Commit"));
  requireThat(git("rev-parse", task.sha + "^{tree}") === get("Tree"), id + " stale tested tree");
  if (kind === "change" && ["integrated", "delivered"].includes(status)) {
    task.landed = commit(get("Landed"));
    requireThat(matchesLanding(task.sha, task.landed), id + " landing does not match the reviewed change");
  } else {
    const branch = get("Task branch");
    git("check-ref-format", "refs/heads/" + branch);
    requireThat(git("rev-parse", "--verify", "refs/heads/" + branch) === task.sha, id + " stale branch " + branch);
  }
}

function prerequisites(tasks, ids) {
  const required = new Set();
  function visit(id) {
    requireThat(tasks.has(id), "Unknown task " + id);
    for (const dep of tasks.get(id).deps) {
      if (required.has(dep)) continue;
      required.add(dep);
      visit(dep);
    }
  }
  ids.forEach(visit);
  return required;
}

function publish(tasks, base, head, ...selection) {
  requireThat(selection.length && included(commit(base), commit(head)), "Missing selection or invalid publication range");
  for (const id of new Set([...selection, ...prerequisites(tasks, selection)])) checkRecord(tasks.get(id));
  const range = git("rev-list", "--reverse", base + ".." + head).split("\n");
  const expected = selection.map(id => {
    const task = tasks.get(id);
    requireThat(task?.kind === "change" && ["accepted", "submitted"].includes(task.status), id + " must be an accepted change");
    return task.sha;
  });
  requireThat(range.join(" ") === expected.join(" "), "Publication range differs from selected commits");
  for (const [index, id] of selection.entries()) {
    const task = tasks.get(id);
    requireThat(git("show", "-s", "--format=%P", task.sha) === (expected[index - 1] || base), id + " unexpected parent");
    for (const dep of prerequisites(tasks, [id])) {
      const prior = tasks.get(dep);
      if (prior.kind === "change" && !selection.slice(0, index).includes(dep)) {
        requireThat(included(prior.landed || prior.sha, base), id + " missing prerequisite " + dep);
      }
    }
  }
}

function migrate(file) {
  const state = readState(file);
  let moved = 0;
  const [header, ...sections] = read(file).split(/^## /m);
  const strip = (text, id) => text.replace(recordLine, (line, name, value) => {
    if (name === "Prior evidence") state.priorEvidence = value.trim();
    else (state.tasks[id] ||= {})[recordFields[name]] = value.trim();
    moved++;
    return "";
  });
  const parts = [strip(header, null)];
  for (const section of sections) parts.push(strip(section, section.match(/^(T[1-9]\d*)\s+·/)?.[1]));
  requireThat(!("null" in state.tasks || "undefined" in state.tasks), "Task fields outside a task");
  fs.writeFileSync(file, parts.join("## "));
  fs.writeFileSync(statePath(file), JSON.stringify(state, null, 2) + "\n");
  console.log("Migrated", moved, "fields to state.json");
}

function main(file, mode, ...args) {
  requireThat(file && (!mode || ["--publish", "--close", "--migrate"].includes(mode)), "Usage: check-tasks.cjs tasks.md [--migrate | --publish base head T1 ... | --close tip]");
  if (mode === "--migrate") return migrate(file);
  const { tasks, closed } = parse(file);
  checkGraph(tasks);
  if (closed && !mode) {
    // Delivery cleanup removes task, proof and feature branches once the brief closes, so a closed
    // plan is checked for completeness only: its Git records were verified by the closure check.
    for (const task of tasks.values()) requireThat(task.status === "delivered", task.id + " has not been delivered");
    console.log("OK closed", tasks.size, "tasks");
    return;
  }
  if (mode === "--publish") {
    publish(tasks, ...args);
    console.log("OK", mode, ...args.slice(2));
    return;
  }
  for (const task of tasks.values()) checkRecord(task);
  if (mode === "--close") {
    requireThat(args.length === 1, "Expected default branch tip");
    const tip = commit(args[0]);
    for (const task of tasks.values()) {
      requireThat(task.status === "delivered", task.id + " has not been delivered");
      if (task.landed) requireThat(included(task.landed, tip), task.id + " missing from default branch");
    }
  }
  console.log("OK", mode || "plan", tasks.size, "tasks");
}

try {
  main(...process.argv.slice(2));
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
