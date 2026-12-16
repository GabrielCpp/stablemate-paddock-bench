"""What AWS answers about the deployed product, asked with the `aws` command line. The emulator answers on this machine."""

from __future__ import annotations

import functools
import json
import os
import subprocess
from collections.abc import Iterator
from typing import Any

from ostler.book import BookError, Held, PlatformSurface

OWN = "event-viewer"
BUS = "company-bus"
SENDERS = {"events": "the event bus"}
EMULATOR = {"AWS_ACCESS_KEY_ID": "emulator", "AWS_SECRET_ACCESS_KEY": "emulator", "AWS_REGION": "us-east-1"}


def last(arn: str) -> str:
    return arn.rstrip("/").replace("/", ":").rsplit(":", 1)[-1]


def listed(value: Any) -> list[Any]:
    return value if isinstance(value, list) else [value]


def document(value: Any) -> Any:
    return json.loads(value) if isinstance(value, str) else value


class Aws(PlatformSurface):
    def held(self, kind: str) -> dict[str, Held]:
        match kind:
            case "runtime":
                return {service["serviceName"]: self.deployed(service) for service in self.services()}
            case "role":
                return {name: Held() for name in self.roles()}
            case "bus":
                return {BUS: Held()} if any(b["Name"] == BUS for b in self.ask("events", "list-event-buses")["EventBuses"]) else {}
            case "rule":
                return {r["Name"]: Held() for r in self.ask("events", "list-rules", "--event-bus-name", BUS)["Rules"]}
            case "queue":
                return {last(url): Held(self.granted("sqs", last(url)) | self.sent_to(url)) for url in self.queues()}
            case "table":
                return {name: Held(self.granted("dynamodb", name)) for name in self.tables()}
        raise BookError(f"the platform is not asked for a {kind}")

    def ask(self, *words: str) -> Any:
        """What the `aws` command answers to these words, read as JSON."""
        local = "aws" in self.environment.hosts
        command = ["aws", *(("--endpoint-url", self.environment.address("aws")) if local else ()), *words, "--output", "json"]
        done = subprocess.run(command, env={**os.environ, "AWS_PAGER": "", **(EMULATOR if local else {})}, capture_output=True,
                              text=True, check=False, timeout=60)
        if done.returncode:
            raise BookError(f"aws {' '.join(words[:2])} failed: {done.stderr.strip()}")
        return json.loads(done.stdout or "{}")

    def services(self) -> list[Any]:
        names = self.ask("ecs", "list-services", "--cluster", OWN)["serviceArns"]
        return self.ask("ecs", "describe-services", "--cluster", OWN, "--services", *names)["services"] if names else []

    def roles(self) -> list[str]:
        return [r["RoleName"] for r in self.ask("iam", "list-roles")["Roles"] if r["RoleName"].startswith(OWN)]

    def queues(self) -> list[str]:
        return self.ask("sqs", "list-queues", "--queue-name-prefix", OWN).get("QueueUrls", [])

    def tables(self) -> list[str]:
        return [name for name in self.ask("dynamodb", "list-tables")["TableNames"] if name.startswith(OWN)]

    def deployed(self, service: Any) -> Held:
        task = self.ask("ecs", "describe-task-definition", "--task-definition", service["taskDefinition"])["taskDefinition"]
        values = {last(e["value"]) for c in task["containerDefinitions"] for e in c.get("environment", [])}
        network = service.get("networkConfiguration", {}).get("awsvpcConfiguration", {})
        public = network.get("assignPublicIp") == "ENABLED"
        held = values & {*self.tables(), *(last(url) for url in self.queues())}
        return Held(frozenset({("anyone", "reach its public address", "")} if public else ()), last(task.get("taskRoleArn") or ""),
                    frozenset(held))

    @functools.cached_property
    def statements(self) -> list[tuple[str, Any]]:
        """Each statement of each policy a role of the product carries, beside the role."""
        out = []
        for role in self.roles():
            for policy in self.ask("iam", "list-role-policies", "--role-name", role)["PolicyNames"]:
                body = self.ask("iam", "get-role-policy", "--role-name", role, "--policy-name", policy)["PolicyDocument"]
                out += [(role, statement) for statement in listed(document(body)["Statement"])]
        return out

    def granted(self, service: str, name: str) -> frozenset[tuple[str, str, str]]:
        return frozenset((role, action, "") for role, statement in self.statements for resource in listed(statement["Resource"])
                         if resource.split(":")[2] == service and last(resource) == name for action in listed(statement["Action"]))

    def sent_to(self, url: str) -> frozenset[tuple[str, str, str]]:
        return frozenset(self.senders(url))

    def senders(self, url: str) -> Iterator[tuple[str, str, str]]:
        """Who the queue's own policy lets send to it, and from which rule."""
        answer = self.ask("sqs", "get-queue-attributes", "--queue-url", url, "--attribute-names", "Policy")
        policy = document(answer.get("Attributes", {}).get("Policy") or "{}")
        for statement in listed(policy.get("Statement", [])):
            rule = statement.get("Condition", {}).get("ArnEquals", {}).get("aws:SourceArn", "")
            for who in listed(statement["Principal"]["Service"]):
                for action in listed(statement["Action"]):
                    yield SENDERS.get(who.split(".")[0], who), action, f"from the rule {last(rule)}" if rule else ""
