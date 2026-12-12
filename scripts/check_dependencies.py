"""Enforce declared direct workspace dependencies and public cross-package imports."""

import ast
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    projects = {}
    for config in sorted((ROOT / "packages").glob("*/pyproject.toml")):
        project = tomllib.loads(config.read_text())["project"]
        module = project["name"].replace("-", "_")
        projects[module] = (config.parent, project)
    errors = []
    for own_module, (directory, project) in projects.items():
        # These tutorial requirements use >= ranges; this is deliberately not
        # a general PEP 508 parser or a replacement for an import architecture tool.
        declared = {dep.split(">=")[0] for dep in project["dependencies"]}
        for source in (directory / "src").rglob("*.py"):
            for node in ast.walk(ast.parse(source.read_text())):
                imports = []
                if isinstance(node, ast.Import):
                    imports = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    imports = [node.module]
                    if node.module in projects and node.module != own_module:
                        if any(alias.name.startswith("_") for alias in node.names):
                            errors.append(
                                f"{source.name}:{node.lineno}: private cross-package import"
                            )
                for name in imports:
                    target, *parts = name.split(".")
                    if target not in projects or target == own_module:
                        continue
                    dependency = projects[target][1]["name"]
                    if dependency not in declared:
                        errors.append(
                            f"{source.name}:{node.lineno}: undeclared dependency {dependency}"
                        )
                    if any(part.startswith("_") for part in parts):
                        errors.append(f"{source.name}:{node.lineno}: private cross-package import")
    if errors:
        raise SystemExit("\n".join(errors))
    print("Workspace dependencies and public imports: PASS")


if __name__ == "__main__":
    main()
