"""DR readiness rules over a synthetic DR configuration export."""

from .model import max_backup_age

RANK = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}


class Finding:
    def __init__(self, rule, severity, message):
        self.rule = rule
        self.severity = severity
        self.message = message

    def line(self):
        return "[%-8s] %s %s" % (self.severity, self.rule, self.message)


def check(doc):
    findings = []
    standby_region = doc["standby_region"]
    for sys_item in doc["systems"]:
        name, tier = sys_item["name"], sys_item["tier"]
        backups = sys_item["backups"]

        if tier == "tier1" and not sys_item["standby_enabled"]:
            findings.append(Finding("DRC001", "CRITICAL",
                "tier1 system %r has no standby in %s; a region loss takes it "
                "down with no failover target" % (name, standby_region)))

        if not backups:
            findings.append(Finding("DRC002", "HIGH" if tier != "tier3" else "MEDIUM",
                "%s system %r has no backups at all"
                % (tier, name)))
            continue

        cross_region = [b for b in backups if b["region"] == standby_region]
        if not cross_region:
            findings.append(Finding("DRC003", "HIGH",
                "%s system %r has no backup copy in standby region %s; "
                "region loss destroys the only copies"
                % (tier, name, standby_region)))

        freshest = min(b["age_days"] for b in backups)
        allowed = max_backup_age(tier)
        if freshest > allowed:
            findings.append(Finding("DRC004", "MEDIUM",
                "%s system %r freshest backup is %d day(s) old; %s RPO needs "
                "<= %d" % (tier, name, freshest, tier, allowed)))

        tested = any(b.get("restore_tested") for b in backups)
        if tier == "tier1" and not tested:
            findings.append(Finding("DRC005", "MEDIUM",
                "tier1 system %r has no restore-tested backup; an untested "
                "backup is a hope, not a plan" % name))

    return findings


def sort_key(f):
    return (RANK[f.severity], f.rule, f.message)


def run_all(doc):
    findings = check(doc)
    findings.sort(key=sort_key)
    return findings
