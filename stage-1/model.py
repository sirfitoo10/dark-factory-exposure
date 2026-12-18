"""In-memory data model and persistence for the Exposure track (stage 1).

Entities: team, deployment, token, release, advisory, scan, change,
exposure, plan.  A single Store instance holds everything and can be
serialized via export_state() / import_state().
"""

import json
import uuid


def _new_id(prefix):
    return "%s-%s" % (prefix, uuid.uuid4().hex[:12])


class Team:
    def __init__(self, name, owner):
        self.name = name
        self.owner = str        self.deployments = {}  # name -> Deployment

    def to_dict(self):
        return {
            "name": self.name,
            "owner": self.owner,
            "deployments": {n: d.to_dict() for n, d in self.deployments.items()},
        }

    @classmethod
    def from_dict(cls, d):
        t = cls(d["name"], d["owner"])
        for n, dd in d.get("deployments", {}).items():
            t.deployments[n] = Deployment.from_dict(dd)
        return t

class Deployment:
    def __init__(self, name, team, env, region, image, replicas):
        self.name = name
        self.team = team
        self.env = env
        self.region = region
        self.image = image
        self.replicas = int(replicas)

    def to_dict(self):
        return {
            "name": self.name,
            "team": self.team,
            "env": self.env,
            "region": self.region,
            "image": self.image,            "replicas": self.replicas,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["name"], d["team"], d["env"], d["region"], d["image"], d["replicas"])


class Token:
    def __init__(self, name, team, scopes, created_day):
        self.name = name
        self.team = team
        self.scopes = list(scopes)
        self.created_day = int(created_day)
        self.revoked = False

    def to_dict(self):
        return {            "name": self.name,
            "team": self.team,
            "scopes": self.scopes,
            "created_day": self.created_day,
            "revoked": self.revoked,
        }

    @classmethod
    def from_dict(cls, d):
        t = cls(d["name"], d["team"], d["scopes"], d["created_day"])
        t.revoked = d.get("revoked", False)
        return t


class Release:
    def __init__(self, name, version, image, day):
        self.name = name        self.version = version
        self.image = image
        self.day = int(day)

    def to_dict(self):
        return {
            "name": self.name,
            "version": self.version,
            "image": self.image,
            "day": self.day,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["name"], d["version"], d["image"], d["day"])


class Advisory:
    def __init__(self, id, cve, package, severity, fixed_in, day):        self.id = id
        self.cve = cve
        self.package = package
        self.severity = severity
        self.fixed_in = fixed_in
        self.day = int(day)
        self.exploited_day = None

    def to_dict(self):
        return {
            "id": self.id,
            "cve": self.cve,
            "package": self.package,
            "severity": self.severity,
            "fixed_in": self.fixed_in,
            "day": self.day,
            "exploited_day": self.exploited_day,
        }

    @classmethod
    def from_dict(cls, d):
        a = cls(d["id"], d["cve"], d["package"], d["severity"], d["fixed_in"], d["day"])
        a.exploited_day = d.get("exploited_day")
        return a


class Scan:
    def __init__(self, id, deployment_id, day, findings):
        self.id = id
        self.deployment_id = deployment_id
        self.day = int(day)
        self.findings = list(findings)

    def to_dict(self):
        return {
            "id": self.id,
            "deployment_id": self.deployment_id,
            "day": self.day,
            "findings": self.findings,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["deployment_id"], d["day"], d["findings"])


class Change:
    def __init__(self, id, deployment_id, day, package, from_version, to_version):
        self.id = id
        self.deployment_id = deployment_id
        self.day = int(day)
        self.package = package
        self.from_version = from_version
        self.to_version = to_version

    def to_dict(self):
        return {
            "id": self.id,
            "deployment_id": self.deployment_id,
            "day": self.day,
            "package": self.package,
            "from_version": self.from_version,
            "to_version": self.to_version,
        }

    @classmethod
    def from_dict(cls, d):        return cls(d["id"], d["deployment_id"], d["day"], d["package"], d["from_version"], d["to_version"])


class Exposure:
    def __init__(self, id, deployment_id, package, version, advisory_id, severity, day):
        self.id = id
        self.deployment_id = deployment_id
        self.package = package
        self.version = version
        self.advisory_id = advisory_id
        self.severity = severity
        self.day = int(day)

    def to_dict(self):        return {
            "id": self.id,
            "deployment_id": self.deployment_id,
            "package": self.package,
            "version": self.version,
            "advisory_id": self.advisory_id,
            "severity": self.severity,
            "day": self.day,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["deployment_id"], d["package"], d["version"], d["advisory_id"], d["severity"], d["day"])


class Plan:
    def __init__(self, id, deployment_id, day, actions, idempotency_key):
        self.id = id
        self.deployment_id = deployment_id
        self.day = int(day)
        self.actions = list(actions)
        self.idempotency_key = idempotency_key

    def to_dict(self):
        return {
            "id": self.id,
            "deployment_id": self.deployment_id,
            "day": self.day,
            "actions": self.actions,
            "idempotency_key": self.idempotency_key
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["deployment_id"], d["day"], d["actions"], d["idempotency_key"])


class Store:
    def __init__(self):
        self.teams = {}
        self.deployments = {}
        self.tokens = {}
        self.releases = {}
        self.advisories = {}
        self.scans = {}
        self.changes = {}
        self.exposures = {}
        self.plans = {}
        # (idempotency_key -> plan_id) for plans
        self.plan_idempotency = {}

    # ---- teams ----
    def add_team(self, team_id, name):
        if team_id in self.teams:
            raise ValueError("team exists")
        t = Team(team_id, name)
        self.teams[team_id] = t
        return t

    def get_team(self, team_id):
        return self.teams.get(team_id)

    # ---- deployments ----
    def add_deployment(self, deployment_id, team_id, environment, base_release_id=None):
        if deployment_id in self.deployments:
            raise ValueError("deployment exists")
        d = Deployment(deployment_id, team_id, environment, base_release_id)
        self.deployments[deployment_id] = d
        return d

    def get_deployment(self, deployment_id):
        return self.deployments.get(deployment_id)

    # ---- tokens ----
    def add_token(self, token_id, deployment_id, team_id, scopes, expires_day):
        if token_id in self.tokens:
            raise ValueError("token exists")
        t = Token(token_id, deployment_id, team_id, scopes, expires_day)
        self.tokens[token_id] = t
        return t

    def get_token(self, token_id):
        return self.tokens.get(token_id)

    # ---- releases ----
    def add_release(self, release_id, team_id, image, base_release_id=None):
        if release_id in self.releases:
            raise ValueError("release exists")
        r = Release(release_id, team_id, image, base_release_id)
        self.releases[release_id] = r
        return r

    def get_release(self, release_id):
        return self.releases.get(release_id)

    # ---- advisories ----
    def add_advisory(self, advisory_id, image, cve, severity, fix_release_id=None):
        if advisory_id in self.advisories:
            raise ValueError("advisory exists")
        a = Advisory(advisory_id, image, cve,                    severity, fix_release_id)
        self.advisories[advisory_id] = a
        return a

    def get_advisory(self, advisory_id):
        return self.advisories.get(advisory_id)

    def mark_exploited(self, advisory_id, day):
        a = self.advisories.get(advisory_id)
        if a is None:
            raise KeyError(advisory_id)
        a.exploited_day = day
        return a

    # ---- scans ----
    def add_scan(self, scan_id, deployment_id, image, findings, day):
        if scan_id in self.scans:
            raise ValueError("scan exists")
        s = Scan(scan_id, deployment_id, image, findings, day)
        self.scans[scan_id] = s
        return s

    def get_scan(self, scan_id):
        return self.scans.get(scan_id)

    # ---- changes ----
    def add_change(self, change_id, deployment_id, from_release_id, to_release_id, day):
        if change_id in self.changes:
            raise ValueError("change exists")
        c = Change(change_id, deployment_id, from_release_id, to_release_id, day)
        self.changes[change_id] = c
        return c

    def get_change(self, change_id):
        return self.changes.get(change_id)

    # ---- exposures ----
    def compute_exposures(self):
        """Return list of exposure dicts for deployments whose current release
        has an exploited advisory."""
        out = []
        for dep in self._