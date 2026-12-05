"""Lexical + AST census of AuditLog call sites in an extracted tree (read-only).

v2 (2026-12-04), replacing f107-scripts/census_scan.py (v1). Changes vs v1:
- v1 matched AuditLog methods only on a fixed list of receiver names, so it
  missed calls such as ``log.verify_chain()`` behind other names and
  ``AuditLog(...).record_intent(...)`` (receiver is a call). v2 parses each file
  with ``ast`` and reports EVERY attribute call whose attribute name is an
  AuditLog method, regardless of receiver.
- Each row gets a confidence:
    * ``direct``   receiver is ``AuditLog(...)``, a name/attribute assigned from
                   ``AuditLog(...)`` in the same file, or an expression ending in
                   ``.audit`` / named ``audit``/``audit_log``.
    * ``possible-FP`` attribute-name match only (receiver not tied to AuditLog
                   by the rules above; e.g. ObjectionLog also has verify_chain).
  Generic names (``close``, ``conn``) are reported only at ``direct`` confidence,
  since they are shared by many classes.
- v1's file pre-filter (skip files with no "AuditLog"/"audit_log"/".audit."
  text) is removed: every *.py file is parsed.
- A second table lists indirect-driver constructs for the caller census:
  ``Runtime(``, ``MissionRunner(``, ``.run_step(``, ``.preflight(``,
  ``run_one_step(``, ``supervise(``, ``build_throwaway_runtime(``,
  ``run_project(`` and MissionRunner ``.run(`` (``.run(`` reported only when the
  receiver name contains "runner"/"mission"; others are not listed).
r4 (2026-12-04, after independent check R-f107-evidence-verify-1204-r3): the
driver table also lists, in tests as well as production, calls to functions
imported (alias-aware) from census modules (launcher launch_one/serve/
reconcile_terminal, worker work/_work, route_entrypoint main/run_one_step,
bootstrap main, reconciliation_sweep run_one_sweep/main, continuous_cycle
entry points, demo/reflection/memory harness entry points), attribute calls of
those names, and string constants naming a census module for subprocess
launches (``-m core.route_entrypoint``, ``from core.f108_worker import work``).
Usage: python -I census_scan_v2.py <tree-root (01-CORE-ENGINE)> > out.md
"""
import ast
import collections
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
SPECIFIC = ("record_intent", "record_authorization", "record_approval", "record_outcome",
            "reconstruct_step", "reconstruct", "verify_chain", "_append",
            "_verify_chain_locked", "_read_checkpoints", "_checkpoint_orphans",
            "_append_checkpoint")
GENERIC = ("close", "conn", "_conn")
DRIVER_FUNCS = ("Runtime", "MissionRunner", "run_one_step", "supervise",
                "build_throwaway_runtime", "run_project",
                # r5: same-module (unimported) calls of census entry points
                "run_development_integration_harness", "run_one_continuous_cycle",
                "run_continuous_cycle", "run_reflection_cycle", "launch_one",
                "reconcile_terminal", "run_one_sweep",
                # r6: launcher/worker module-entry links
                "serve", "_work")
DRIVER_ATTRS = ("run_step", "preflight", "run_one_step", "supervise", "run_project",
                "launch_one", "reconcile_terminal", "run_one_sweep",
                "run_one_continuous_cycle", "run_continuous_cycle",
                "run_reflection_cycle", "run_development_integration_harness")
# r4: functions in census modules that reach AuditLog paths. A Name call is
# reported when the name was imported from the listed module (alias-aware),
# and an Attribute call when its receiver is an imported alias of that module.
DRIVER_IMPORTS = {
    "core.bootstrap": {"Runtime", "main"},
    "core.mission_runner": {"MissionRunner"},
    "core.route_entrypoint": {"run_one_step", "main"},
    "core.f108_supervision": {"supervise"},
    "core.f108_launcher": {"launch_one", "serve", "reconcile_terminal"},
    "core.f108_worker": {"work", "_work"},
    "core.reconciliation_sweep": {"run_one_sweep", "main"},
    "core.continuous_cycle": {"run_one_continuous_cycle", "run_continuous_cycle"},
    "capabilities.demo_harness": {"run_project", "build_throwaway_runtime", "main"},
    "capabilities.reflection": {"run_reflection_cycle"},
    "capabilities.memory_documents_integration_harness": {"run_development_integration_harness", "main"},
}
# r4: subprocess launches of census modules (string constants)
DRIVER_MODULE_STRINGS = ("core.route_entrypoint", "core.f108_worker", "core.f108_launcher",
                         "core.reconciliation_sweep", "core.bootstrap",
                         "capabilities.demo_harness",
                         "capabilities.memory_documents_integration_harness")


def area(rel):
    return "test" if rel.startswith("tests/") or "/tests/" in rel else "production/harness"


def src(node, text):
    s = ast.get_source_segment(text, node) or ""
    return " ".join(s.split())


def is_auditlog_call(n):
    return isinstance(n, ast.Call) and (
        (isinstance(n.func, ast.Name) and n.func.id == "AuditLog")
        or (isinstance(n.func, ast.Attribute) and n.func.attr == "AuditLog"))


rows, drivers, parse_fail, objuse = [], [], [], []
for p in sorted(root.rglob("*.py")):
    rel = p.relative_to(root).as_posix()
    if "__pycache__" in rel or rel == "core/audit_log.py":
        continue
    try:
        text = p.read_text(encoding="utf-8")
        tree = ast.parse(text)
    except (UnicodeDecodeError, SyntaxError) as exc:
        parse_fail.append((rel, repr(exc)))
        continue
    lines = text.splitlines()
    # names / attribute targets bound to AuditLog(...) anywhere in the file
    bound = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None and is_auditlog_call(n.value):
            tgts = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in tgts:
                bound.add(src(t, text))
        if isinstance(n, ast.withitem) and is_auditlog_call(n.context_expr) and n.optional_vars is not None:
            bound.add(src(n.optional_vars, text))
    # r4: alias maps for driver imports
    imported_funcs = {}   # local name -> "module.func"
    module_aliases = {}   # local name -> module
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module in DRIVER_IMPORTS:
            for a in n.names:
                if a.name in DRIVER_IMPORTS[n.module]:
                    imported_funcs[a.asname or a.name] = f"{n.module}.{a.name}"
        elif isinstance(n, ast.ImportFrom) and n.module in ("core", "capabilities"):
            for a in n.names:
                full = f"{n.module}.{a.name}"
                if full in DRIVER_IMPORTS:
                    module_aliases[a.asname or a.name] = full
        elif isinstance(n, ast.Import):
            for a in n.names:
                if a.name in DRIVER_IMPORTS:
                    module_aliases[a.asname or a.name] = a.name
        elif isinstance(n, (ast.List, ast.Tuple)):
            # "-m", "<census module>" inside one list/tuple = subprocess launch
            el = n.elts
            for i in range(1, len(el)):
                if (isinstance(el[i - 1], ast.Constant) and el[i - 1].value == "-m"
                        and isinstance(el[i], ast.Constant) and el[i].value in DRIVER_MODULE_STRINGS):
                    drivers.append((rel, el[i].lineno, "subprocess -m " + el[i].value, "",
                                    lines[el[i].lineno - 1].strip()))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            v = n.value
            for m in DRIVER_MODULE_STRINGS:
                if (f"from {m} import" in v) or (f"import {m}" in v):
                    drivers.append((rel, n.lineno, "subprocess -c code " + m, "",
                                    lines[n.lineno - 1].strip()))
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name) and f.id in imported_funcs and f.id not in DRIVER_FUNCS:
                drivers.append((rel, n.lineno, imported_funcs[f.id] + "(", "",
                                lines[n.lineno - 1].strip()))
            elif (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                  and f.value.id in module_aliases
                  and f.attr in DRIVER_IMPORTS[module_aliases[f.value.id]]
                  and f.attr not in DRIVER_ATTRS and f.attr not in ("Runtime", "MissionRunner")):
                drivers.append((rel, n.lineno, module_aliases[f.value.id] + "." + f.attr + "(",
                                f.value.id, lines[n.lineno - 1].strip()))
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            mod = getattr(n, "module", None) or ""
            names = [a.name for a in n.names]
            if mod == "core.audit_log" or "core.audit_log" in names or (mod == "core" and "audit_log" in names):
                rows.append((rel, n.lineno, "import", "direct", lines[n.lineno - 1].strip()))
        if not isinstance(n, ast.Call):
            continue
        if is_auditlog_call(n):
            rows.append((rel, n.lineno, "AuditLog()", "direct", lines[n.lineno - 1].strip()))
        f = n.func
        if isinstance(f, ast.Attribute):
            recv = f.value
            rtxt = src(recv, text)
            tied = (is_auditlog_call(recv) or rtxt in bound
                    or rtxt.endswith(".audit") or rtxt in ("audit", "audit_log")
                    or rtxt.endswith(".audit_log"))
            # .conn.execute(...) style: report the conn access
            if f.attr in SPECIFIC:
                rows.append((rel, n.lineno, f.attr, "direct" if tied else "possible-FP",
                             lines[n.lineno - 1].strip()))
            elif f.attr in GENERIC and tied:
                rows.append((rel, n.lineno, f.attr, "direct", lines[n.lineno - 1].strip()))
            if f.attr in DRIVER_ATTRS:
                drivers.append((rel, n.lineno, "." + f.attr + "(", rtxt, lines[n.lineno - 1].strip()))
            elif f.attr == "run" and any(k in rtxt.lower() for k in ("runner", "mission")):
                drivers.append((rel, n.lineno, ".run(", rtxt, lines[n.lineno - 1].strip()))
            elif f.attr in ("Runtime", "MissionRunner"):
                drivers.append((rel, n.lineno, f.attr + "(", rtxt, lines[n.lineno - 1].strip()))
        elif isinstance(f, ast.Name) and f.id in DRIVER_FUNCS:
            drivers.append((rel, n.lineno, f.id + "(", "", lines[n.lineno - 1].strip()))
    # r6 (a): every call inside an `if __name__ == "__main__":` block, for
    # files that are census modules or already have a driver/AuditLog row
    modname = rel[:-3].replace("/", ".")
    relevant = (modname in DRIVER_IMPORTS or modname in DRIVER_MODULE_STRINGS
                or any(r[0] == rel for r in drivers) or any(r[0] == rel for r in rows))
    for n in (ast.walk(tree) if relevant else ()):
        if (isinstance(n, ast.If) and isinstance(n.test, ast.Compare)
                and isinstance(n.test.left, ast.Name) and n.test.left.id == "__name__"):
            for c in ast.walk(n):
                if isinstance(c, ast.Call) and isinstance(c.func, (ast.Name, ast.Attribute)):
                    fn = c.func.id if isinstance(c.func, ast.Name) else c.func.attr
                    if fn not in ("SystemExit", "exit"):
                        drivers.append((rel, c.lineno, "__main__ -> " + fn + "(", "",
                                        lines[c.lineno - 1].strip()))
    # r6 (b): wrapper functions -- a def/lambda in this file whose body makes a
    # driver call (any driver-function name, imported driver, or driver attr).
    # Calls of the wrapper by name, or as `<anything>.<wrapper>()`, are listed.
    driver_names = set(DRIVER_FUNCS) | set(imported_funcs) | {"serve", "_work", "work"}
    wrappers = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for c in ast.walk(n):
                if c is n or not isinstance(c, ast.Call):
                    continue
                f = c.func
                hit = ((isinstance(f, ast.Name) and f.id in driver_names)
                       or (isinstance(f, ast.Attribute) and f.attr in DRIVER_ATTRS))
                if hit and n.name not in driver_names and not n.name.startswith("test_"):
                    wrappers.setdefault(n.name, (n.lineno, src(f, text)))
                    break
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            fn = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else None)
            if fn in wrappers and n.lineno != wrappers[fn][0]:
                drivers.append((rel, n.lineno, f"wrapper {fn}() [def :{wrappers[fn][0]} -> {wrappers[fn][1]}(]",
                                src(f.value, text) if isinstance(f, ast.Attribute) else "",
                                lines[n.lineno - 1].strip()))
    # r6 (c): non-call references to driver functions (bindings such as
    # pytest.mark.parametrize lists, monkeypatch.setattr values, `run=run`)
    called = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    ref_names = ((set(DRIVER_FUNCS) | set(imported_funcs) | set(wrappers))
                 - {"Runtime", "MissionRunner"})  # type annotations would flood
    for n in ast.walk(tree):
        if (isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in ref_names
                and id(n) not in called):
            drivers.append((rel, n.lineno, "reference " + n.id, "", lines[n.lineno - 1].strip()))
    # attribute (non-call) accesses of .audit.conn used as property
    for n in ast.walk(tree):
        if (isinstance(n, ast.Attribute) and n.attr == "conn" and isinstance(n.ctx, ast.Load)):
            rtxt = src(n.value, text)
            if rtxt.endswith(".audit") or rtxt in bound:
                rows.append((rel, n.lineno, "conn", "direct", lines[n.lineno - 1].strip()))
    # r7 (a): AuditLog helpers -- a def in this file whose body constructs
    # AuditLog or calls an AuditLog-specific method (any receiver). Direct
    # calls of such helpers are listed as "AuditLog-helper call".
    audit_helpers = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("test_"):
            for c in ast.walk(n):
                if c is n or not isinstance(c, ast.Call):
                    continue
                if is_auditlog_call(c) or (isinstance(c.func, ast.Attribute) and c.func.attr in SPECIFIC):
                    audit_helpers.setdefault(n.name, n.lineno)
                    break
    # transitive within the file: a def that calls an AuditLog helper by name
    changed = True
    while changed:
        changed = False
        for n in ast.walk(tree):
            if (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and not n.name.startswith("test_") and n.name not in audit_helpers):
                if any(isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
                       and c.func.id in audit_helpers for c in ast.walk(n) if c is not n):
                    audit_helpers[n.name] = n.lineno
                    changed = True
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            fn = f.id if isinstance(f, ast.Name) else None
            if fn in audit_helpers and n.lineno != audit_helpers[fn]:
                drivers.append((rel, n.lineno, f"AuditLog-helper call {fn}() [def :{audit_helpers[fn]}]",
                                "", lines[n.lineno - 1].strip()))
    # r7 (b): helper-invocation edges -- callables handed to an executor or a
    # thread/process: X.submit(fn, ...), X.map(fn, ...), X.apply_async(fn, ...),
    # X.run_in_executor(ex, fn, ...), Thread(target=fn), Process(target=fn).
    # "resolved" = fn is a same-file AuditLog helper, driver wrapper, driver
    # function, or an AuditLog/driver method; otherwise "unresolved" (listed
    # only in files that have a direct AuditLog or driver row).
    has_rows = any(r[0] == rel for r in rows) or any(r[0] == rel for r in drivers)
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        fname = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
        target = None
        if fname in ("submit", "map", "apply_async", "apply") and n.args:
            target = n.args[0]
        elif fname == "run_in_executor" and len(n.args) >= 2:
            target = n.args[1]
        elif fname in ("Thread", "Process", "Timer"):
            for kw in n.keywords:
                if kw.arg == "target":
                    target = kw.value
        if target is None:
            continue
        ttxt = src(target, text)
        tname = target.id if isinstance(target, ast.Name) else (
            target.attr if isinstance(target, ast.Attribute) else "")
        resolved = (tname in audit_helpers or tname in wrappers or tname in driver_names
                    or tname in SPECIFIC or tname in DRIVER_ATTRS)
        if resolved or has_rows:
            tag = "resolved" if resolved else "unresolved"
            drivers.append((rel, n.lineno, f"helper-invocation {fname}(target={ttxt}) [{tag}]", "",
                            lines[n.lineno - 1].strip()))

    # r8: AuditLog OBJECT tracking. For every AuditLog(...) construction, the
    # bound name (or attribute target) is followed within its enclosing scope
    # (including nested closures) from the construction line until the name is
    # rebound, and EVERY use is reported: attribute access or call (public and
    # private: conn, db_path, checkpoint_path, _checkpoint_lock, _append_lock,
    # _append_checkpoint, _hash, ...), being passed as an argument, returned,
    # aliased, stored in a container (and later container[...] uses), and
    # bound methods (``orig = log._append_checkpoint``) with their later calls.
    # Also: every ``<expr>.audit.<attr>`` use (Runtime.audit) and every
    # ``AuditLog.<attr>`` class-attribute use.
    parent = {}
    for n in ast.walk(tree):
        for ch in ast.iter_child_nodes(n):
            parent[ch] = n

    def scope_of(node):
        p = parent.get(node)
        while p is not None and not isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef,
                                                    ast.Lambda, ast.ClassDef, ast.Module)):
            p = parent.get(p)
        return p if p is not None else tree

    def stmt_line(node):
        return lines[node.lineno - 1].strip() if hasattr(node, "lineno") else ""

    def report_use(ctor_line, label, node, what):
        objuse.append((rel, node.lineno, ctor_line, label, what, stmt_line(node)))

    def follow_name(name, scope, start, ctor_line, label, depth=0):
        """Report uses of `name` inside `scope` from line `start` until rebound."""
        rebinds = sorted(t.lineno for t in ast.walk(scope)
                         if isinstance(t, ast.Name) and t.id == name
                         and isinstance(t.ctx, ast.Store) and t.lineno > start)
        stop = rebinds[0] if rebinds else 10 ** 9
        for u in ast.walk(scope):
            if not (isinstance(u, ast.Name) and u.id == name and isinstance(u.ctx, ast.Load)
                    and start <= u.lineno < stop):
                continue
            classify(u, ctor_line, label, scope, depth)

    def classify(u, ctor_line, label, scope, depth):
        p = parent.get(u)
        if isinstance(p, ast.Attribute) and p.value is u:
            gp = parent.get(p)
            if isinstance(gp, ast.Call) and gp.func is p:
                report_use(ctor_line, label, u, f"call .{p.attr}()")
            elif isinstance(p.ctx, (ast.Store, ast.Del)):
                report_use(ctor_line, label, u, f"assigns .{p.attr} (instance attribute replaced)")
            else:
                report_use(ctor_line, label, u, f"attr .{p.attr}")
                if (isinstance(gp, ast.Assign) and gp.value is p and len(gp.targets) == 1
                        and isinstance(gp.targets[0], ast.Name) and depth < 3):
                    alias = gp.targets[0].id
                    report_use(ctor_line, label, u, f"bound method .{p.attr} -> {alias}")
                    for c in ast.walk(scope):
                        if (isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
                                and c.func.id == alias and c.lineno >= gp.lineno):
                            report_use(ctor_line, label, c, f"call of bound method {alias}() (= .{p.attr})")
        elif isinstance(p, ast.Call) and (u in p.args or any(k.value is u for k in p.keywords)):
            fn = src(p.func, text)
            report_use(ctor_line, label, u, f"passed to {fn}(...)")
            # same-file helper: follow the receiving parameter inside it
            if isinstance(p.func, ast.Name) and u in p.args and depth < 3:
                idx = p.args.index(u)
                for d in ast.walk(tree):
                    if (isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef))
                            and d.name == p.func.id and idx < len(d.args.args)):
                        pname = d.args.args[idx].arg
                        follow_name(pname, d, d.lineno, ctor_line,
                                    f"{label} -> param {pname} of {d.name}", depth + 1)
            # submitted to a pool with the object as a later positional argument
            if (isinstance(p.func, ast.Attribute) and p.func.attr in ("submit", "apply_async")
                    and p.args and isinstance(p.args[0], ast.Name) and u in p.args[1:] and depth < 3):
                idx = p.args.index(u) - 1
                for d in ast.walk(tree):
                    if (isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef))
                            and d.name == p.args[0].id and idx < len(d.args.args)):
                        pname = d.args.args[idx].arg
                        follow_name(pname, d, d.lineno, ctor_line,
                                    f"{label} -> param {pname} of {d.name} (via submit)", depth + 1)
            if (isinstance(p.func, ast.Attribute) and p.func.attr in ("append", "add", "put")
                    and isinstance(p.func.value, ast.Name) and depth < 3):
                cont = p.func.value.id
                # the container usually lives in an enclosing function (closure
                # appends to an outer list): search the outermost enclosing def
                outer = scope
                q = parent.get(outer)
                while q is not None:
                    if isinstance(q, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        outer = q
                    q = parent.get(q)
                for c in ast.walk(outer):
                    if (isinstance(c, ast.Subscript) and isinstance(c.value, ast.Name)
                            and c.value.id == cont and isinstance(parent.get(c), ast.Attribute)):
                        report_use(ctor_line, label, c,
                                   f"container {cont}[...].{parent[c].attr}")
        elif isinstance(p, (ast.Return, ast.Yield, ast.YieldFrom)):
            report_use(ctor_line, label, u, "returned/yielded")
        elif isinstance(p, ast.Assign) and p.value is u and depth < 3:
            for t in p.targets:
                if isinstance(t, ast.Name):
                    report_use(ctor_line, label, u, f"aliased to {t.id}")
                    follow_name(t.id, scope, p.lineno, ctor_line, label, depth + 1)
        elif isinstance(p, ast.Starred) or isinstance(p, (ast.List, ast.Tuple, ast.Dict)):
            report_use(ctor_line, label, u, "stored in literal container")
        else:
            report_use(ctor_line, label, u, f"other use ({type(p).__name__})")

    for n in ast.walk(tree):
        if not is_auditlog_call(n):
            continue
        ctor_line = n.lineno
        p = parent.get(n)
        scope = scope_of(n)
        if isinstance(p, ast.Assign) and p.value is n:
            for t in p.targets:
                label = src(t, text)
                report_use(ctor_line, label, n, f"construct -> {label}")
                if isinstance(t, ast.Name):
                    follow_name(t.id, scope, ctor_line, ctor_line, label)
                elif isinstance(t, ast.Attribute):
                    # attribute target (self.audit): every later `<same expr>.<attr>`
                    # in the enclosing class/module; Runtime.audit uses elsewhere
                    # are covered by the `.audit.<attr>` rule below.
                    cls = scope
                    while cls is not None and not isinstance(cls, (ast.ClassDef, ast.Module)):
                        cls = parent.get(cls)
                    for a in ast.walk(cls or tree):
                        if (isinstance(a, ast.Attribute) and isinstance(a.value, ast.Attribute)
                                and src(a.value, text) == label and a.lineno != ctor_line):
                            gp = parent.get(a)
                            kind = "call" if isinstance(gp, ast.Call) and gp.func is a else "attr"
                            report_use(ctor_line, label, a, f"{kind} .{a.attr}")
        elif isinstance(p, ast.withitem) and p.optional_vars is not None:
            label = src(p.optional_vars, text)
            report_use(ctor_line, label, n, f"construct (with) -> {label}")
            if isinstance(p.optional_vars, ast.Name):
                follow_name(p.optional_vars.id, scope, ctor_line, ctor_line, label)
        elif isinstance(p, ast.Attribute):
            gp = parent.get(p)
            kind = "call" if isinstance(gp, ast.Call) and gp.func is p else "attr"
            report_use(ctor_line, "<unbound>", n, f"construct + immediate {kind} .{p.attr}")
        elif isinstance(p, ast.Call):
            report_use(ctor_line, "<unbound>", n, f"construct passed to {src(p.func, text)}(...)")
        elif isinstance(p, (ast.Return, ast.Yield)):
            report_use(ctor_line, "<unbound>", n, "construct returned/yielded")
        else:
            report_use(ctor_line, "<unbound>", n, f"construct in {type(p).__name__}")
    # r8: pytest fixtures that yield/return an AuditLog -> every test function
    # in the same file taking the fixture name as a parameter: follow that
    # parameter (all attribute accesses/calls, passing-on, aliasing).
    fixture_ctor = {}
    for r in objuse:
        if r[0] == rel and r[4] in ("returned/yielded", "construct returned/yielded"):
            fdef = None
            for n in ast.walk(tree):
                if (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and n.lineno <= r[1] <= getattr(n, "end_lineno", n.lineno)):
                    if fdef is None or n.lineno > fdef.lineno:
                        fdef = n
            if fdef is not None and any("fixture" in src(dc, text) for dc in fdef.decorator_list):
                fixture_ctor[fdef.name] = r[2]
    for fname, cl in fixture_ctor.items():
        for n in ast.walk(tree):
            if (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and any(a.arg == fname for a in n.args.args + n.args.kwonlyargs)):
                follow_name(fname, n, n.lineno, cl, f"fixture {fname} -> param in {n.name}")
    for a in ast.walk(tree):
        if isinstance(a, ast.Attribute):
            vt = src(a.value, text)
            if vt.endswith(".audit") and not (rel == "core/bootstrap.py" and vt == "self.audit"):
                gp = parent.get(a)
                kind = "call" if isinstance(gp, ast.Call) and gp.func is a else "attr"
                objuse.append((rel, a.lineno, "-", vt, f"Runtime.audit {kind} .{a.attr}", stmt_line(a)))
            if isinstance(a.value, ast.Name) and a.value.id == "AuditLog":
                gp = parent.get(a)
                kind = "call" if isinstance(gp, ast.Call) and gp.func is a else "attr"
                objuse.append((rel, a.lineno, "-", "AuditLog (class)", f"class {kind} .{a.attr}", stmt_line(a)))

rows = sorted(set(rows), key=lambda r: (area(r[0]) != "production/harness", r[0], r[1], r[2]))
objuse = sorted(set(objuse), key=lambda r: (area(r[0]) != "production/harness", r[0], r[2] if isinstance(r[2], int) else 0, r[1], r[4]))
drivers = sorted(set(drivers), key=lambda r: (area(r[0]) != "production/harness", r[0], r[1], r[2]))


def esc(s):
    s = s.replace("|", "\\|").replace("`", "'")
    return s if len(s) <= 140 else s[:137] + "..."


print("## AuditLog method / constructor / import sites")
print()
print("| Area | Site | Kind | Confidence | Expression |")
print("|---|---|---|---|---|")
for rel, i, kind, conf, s in rows:
    print(f"| {area(rel)} | `{rel}:{i}` | {kind} | {conf} | `{esc(s)}` |")
print()
print("Counts by area / kind / confidence:")
print()
cnt = collections.Counter((area(r[0]), r[2], r[3]) for r in rows)
for (a, k, c), n in sorted(cnt.items()):
    print(f"- {a} / {k} / {c}: {n}")
for conf in ("direct", "any"):
    fset = collections.defaultdict(set)
    for r in rows:
        if conf == "any" or r[3] == conf:
            fset[area(r[0])].add(r[0])
    for a, s in sorted(fset.items()):
        print(f"- distinct files ({a}, confidence={conf}): {len(s)}")
print()
print("## Indirect-driver constructs, production and tests (Runtime / MissionRunner / run_step / preflight / run / supervise / run_one_step / launcher / worker / harness entry points / subprocess module strings)")
print()
print("| Area | Site | Construct | Receiver | Expression |")
print("|---|---|---|---|---|")
for rel, i, kind, rtxt, s in drivers:
    print(f"| {area(rel)} | `{rel}:{i}` | `{kind}` | `{esc(rtxt)}` | `{esc(s)}` |")
print()
print("## AuditLog object uses (r8): every construction and every use of the constructed object")
print()
print("Construction line `-` = a use not tied to one construction (`<expr>.audit.<attr>` on a Runtime, or `AuditLog.<attr>` on the class).")
print()
print("| Area | Site | From construction at | Bound as | Use | Expression |")
print("|---|---|---|---|---|---|")
for rel, i, cl, label, what, s in objuse:
    print(f"| {area(rel)} | `{rel}:{i}` | {cl} | `{esc(label)}` | {esc(what)} | `{esc(s)}` |")
print()
ctors = sorted({(r[0], r[2]) for r in objuse if isinstance(r[2], int)})
print(f"Constructions found: {len(ctors)}")
print()
for rel, cl in ctors:
    n_uses = sum(1 for r in objuse if r[0] == rel and r[2] == cl and not r[4].startswith("construct"))
    print(f"- `{rel}:{cl}`: {n_uses} tracked uses")
print()
if parse_fail:
    print("Files that failed to parse (not scanned):")
    for rel, e in parse_fail:
        print(f"- `{rel}`: {e}")
else:
    print("All *.py files parsed (excluding __pycache__ and core/audit_log.py).")
