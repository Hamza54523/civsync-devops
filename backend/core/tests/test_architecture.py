"""
Architecture test: PROVES the layer rules are followed in the code.

It reads every Python file of every CivSync module and checks its imports:

  Layer 2  <module>/api/       may NOT import Layer 4 (<module>.data) or the database (django.db)
  Layer 3  <module>/services/  may NOT import Layer 2 (<module>.api) or REST framework
  Layer 4  <module>/data/      may NOT import Layer 2 or Layer 3

So a request can only travel down one layer at a time: api -> services -> data.
`domain.py` (shared names such as roles) and core.exceptions / core.security_log
(cross-cutting) may be imported by any layer.
If someone breaks a rule, this test fails and names the file and the import.
"""
import ast
from pathlib import Path

from django.test import SimpleTestCase

BACKEND = Path(__file__).resolve().parents[2]
MODULES = ["accounts", "catalog", "reports", "core"]
RULES = {
    "api": ["{app}.data", "django.db", "data"],
    "services": ["{app}.api", "rest_framework", "api"],
    "data": ["{app}.api", "{app}.services", "rest_framework", "api", "services"],
}


def imports_of(path: Path, package: str) -> list[str]:
    """All modules imported by a file, with relative imports made absolute."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = package.split(".")[: len(package.split(".")) - node.level + 1]
                base = ".".join(parts + ([base] if base else []))
            names.append(base)
            names += [f"{base}.{alias.name}" for alias in node.names]
    return names


def is_forbidden(name: str, forbidden: str, apps: list[str]) -> bool:
    if forbidden in ("api", "services", "data"):
        # the same layer folder of ANY CivSync module, e.g. "catalog.data"
        return any(name == f"{a}.{forbidden}" or name.startswith(f"{a}.{forbidden}.") for a in apps)
    return name == forbidden or name.startswith(forbidden + ".")


class LayerRulesTest(SimpleTestCase):
    def test_every_layer_only_uses_the_layer_below(self):
        violations = []
        for app in MODULES:
            for layer, rules in RULES.items():
                folder = BACKEND / app / layer
                if not folder.exists():
                    continue
                for file in folder.rglob("*.py"):
                    package = ".".join(file.relative_to(BACKEND).with_suffix("").parts[:-1])
                    for name in imports_of(file, package):
                        for rule in rules:
                            if is_forbidden(name, rule.format(app=app), MODULES):
                                violations.append(f"{file.relative_to(BACKEND)} imports {name} (forbidden in Layer '{layer}')")
        violations = sorted(set(violations))
        self.assertEqual(violations, [], "\n" + "\n".join(violations))

    def test_each_module_has_the_three_code_layers(self):
        for app in ["accounts", "catalog", "reports"]:
            for layer in ("api", "services", "data"):
                self.assertTrue((BACKEND / app / layer).is_dir(), f"{app}/{layer}/ is missing")
