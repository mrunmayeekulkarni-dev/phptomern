"""Starter skeletons. Business logic is left for you to port."""
import re


def route_path(file_path):
    path = re.sub(r"(?i)\.php$", "", file_path)
    return re.sub(r"(?i)[^a-z0-9/]+", "-", path).strip("-/")


def _handler(file, method, source, params):
    lines = [f"router.{method}('/{route_path(file.path)}', async (req, res) => {{"]
    if params:
        names = ", ".join(f"'{p}': {p.replace('-', '_')}" for p in params)
        lines.append(f"  const {{ {names} }} = req.{source};")
    lines += [f"  // TODO: port query: {q}" for q in file.queries]
    lines += ["  res.status(501).json({ error: 'Not implemented' });", "});"]
    return "\n".join(lines)


def express_route(file):
    handlers = []
    if file.body_params:
        handlers.append(_handler(file, "post", "body", file.body_params))
    if file.query_params or not file.body_params:
        handlers.append(_handler(file, "get", "query", file.query_params))
    return "\n\n".join(
        ["import { Router } from 'express';\nconst router = Router();", *handlers, "export default router;"]
    )


def react_component(file):
    name = "Page" + "".join(w[:1].upper() + w[1:] for w in re.split(r"[-/]", route_path(file.path)))
    inputs = [f'      <input name="{i}" />' for i in file.form_inputs]
    body = ["    <form>", *inputs, "    </form>"] if inputs else ["    <main />"]
    return "\n".join([f"export default function {name}() {{", "  return (", *body, "  );", "}"])
