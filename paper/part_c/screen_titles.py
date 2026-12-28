"""First exclusion reason on bibliographic metadata. Empty means review manually."""

import re


def check(x):
    t = x["title"].lower()
    med = x["source"] in ["MED", "PMC"]
    if not med:
        return "Outside indexed journal sample"
    if not x.get("doi"):
        return "No DOI in metadata"
    if not x.get("pmcid"):
        return "No PMC article identifier in export"
    if re.search(
        r"(erratum|correction|corrigendum|withdraw|retraction|reply to|comments? (on|"
        r"to)|response to|editorial:)",
        t,
    ):
        return "Comment or related publication"
    if "dengue" not in t:
        return "Dengue not named in title"
    if re.search(
        r"clinical|diagnos|sever|hospital|mortality|haemorrhagic|hemorrhagic|serotyp|"
        r"antiviral|vaccine|antibod|mosquito (abundance|classification)|prognos|"
        r"protein|dengue virus (type|infect)|severity|serolog|patient|"
        r"systematic review|scoping review|fatality|bibliometric|review of",
        t,
    ):
        return "Clinical, vector, laboratory or review focus"
    if not re.search(r"forecast|early warning|predict|outbreak detection|nowcast", t):
        return "No forecasting or early-warning term in title"
    if not re.search(
        r"malaysia|bangladesh|penang|selangor|dhaka|probabilistic|transfer|"
        r"multi.country|ensemble|uncertaint|calibrat|explainab|operational|"
        r"early warning system",
        t,
    ):
        return "Outside targeted locations and comparison methods"
    return ""
