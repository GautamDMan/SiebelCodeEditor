"""eScript checks, using the rule engine from EscriptSifAnalyser (the sifa package)."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from sifa.analysis.metrics import compute_metrics
from sifa.analysis.rule_help import RULE_HELP
from sifa.analysis.rules import analyze_script
from sifa.analysis.scope import build_scopes
from sifa.model.core import Model
from sifa.palette import SEV_ORDER

from ..auth.sessions import connected

router = APIRouter(prefix="/api")


class Scripts(BaseModel):
    scripts: dict[str, str]  # all methods of one object, so (declarations) is seen


@router.post("/analyze", dependencies=[Depends(connected)])
def analyze(v: Scripts):
    items = [{"name": n, "code": c or "", "parent": 0, "browser": False}
             for n, c in v.scripts.items()]
    build_scopes(items)
    result = {}
    for s in items:
        found = [(sev, rule, line, tip)
                 for sev, rule, _f, line, tip in analyze_script(s["code"], False, **s["scope"])]
        for mt in compute_metrics(s["code"]):
            found += [(sev, rule, mt["line"], tip)
                      for sev, rule, tip in Model._metric_findings(mt)]
        found.sort(key=lambda f: (SEV_ORDER[f[0]], f[2]))
        result[s["name"]] = [
            {"sev": sev, "rule": rule, "line": line, "tip": tip,
             "why": RULE_HELP.get(rule, {}).get("why", ""),
             "fix": RULE_HELP.get(rule, {}).get("fix", "")}
            for sev, rule, line, tip in found]
    return result
