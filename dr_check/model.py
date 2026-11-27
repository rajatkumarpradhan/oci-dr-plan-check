"""Load and validate a synthetic DR configuration export."""
import json
import os

REQUIRED_TOP = ("primary_region", "standby_region", "systems")
REQUIRED_SYSTEM = ("id", "name", "tier", "standby_enabled", "backups")
REQUIRED_BACKUP = ("kind", "region", "age_days")
TIERS = ("tier1", "tier2", "tier3")
MAX_BACKUP_AGE = {"tier1": 1, "tier2": 7, "tier3": 30}


class LoadError(Exception):
    pass


def load(path):
    if not os.path.exists(path):
        raise LoadError("missing file: %s" % path)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
    except json.JSONDecodeError as exc:
        raise LoadError("bad JSON in %s: %s" % (path, exc))
    if not isinstance(doc, dict):
        raise LoadError("DR export must be a JSON object")
    for field in REQUIRED_TOP:
        if field not in doc:
            raise LoadError("DR export missing section %r" % field)
    if not isinstance(doc["systems"], list):
        raise LoadError("systems must be a list")
    for i, sys_item in enumerate(doc["systems"]):
        for field in REQUIRED_SYSTEM:
            if field not in sys_item:
                raise LoadError("systems[%d] missing field %r" % (i, field))
        if sys_item["tier"] not in TIERS:
            raise LoadError("systems[%d] has unknown tier %r" % (i, sys_item["tier"]))
        for j, backup in enumerate(sys_item["backups"]):
            for field in REQUIRED_BACKUP:
                if field not in backup:
                    raise LoadError("systems[%d].backups[%d] missing field %r"
                                    % (i, j, field))
    return doc


def max_backup_age(tier):
    return MAX_BACKUP_AGE[tier]
