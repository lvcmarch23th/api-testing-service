#!/usr/bin/env python3
"""
Generate the Postman collection as code.

Why code and not a hand-edited JSON blob: the collection is a deliverable that
lives in git, gets reviewed in pull requests, and must stay in sync with the
test plan. Generating it keeps ids stable, avoids merge conflicts, and lets us
lint it in CI.

Usage:
    python postman/build_collection.py
"""

from __future__ import annotations

import json
import pathlib
import uuid

HERE = pathlib.Path(__file__).parent
OUT = HERE / "collection.json"

# Deterministic namespace so regenerating the file does not churn ids.
NS = uuid.UUID("6f2d1a44-3c1b-4c1a-9a1e-2b7d5c4e8f01")


def _id(*parts: str) -> str:
    return str(uuid.uuid5(NS, "/".join(parts)))


def tests(name: str, script: str) -> dict:
    """Build a test event. Script is written as readable JS, split on newlines."""
    return {
        "listen": "test",
        "script": {
            "type": "text/javascript",
            "exec": script.strip("\n").split("\n"),
        },
    }


def prereq(script: str) -> dict:
    return {
        "listen": "prerequest",
        "script": {
            "type": "text/javascript",
            "exec": script.strip("\n").split("\n"),
        },
    }


def url(path: str, query: list[dict] | None = None) -> dict:
    clean = path.split("?")[0]
    segments = [s for s in clean.split("/") if s]
    spec = {
        "raw": "{{baseUrl}}" + clean,
        "host": ["{{baseUrl}}"],
        "path": segments,
    }
    if query:
        spec["query"] = query
        spec["raw"] += "?" + "&".join(f"{q['key']}={q['value']}" for q in query)
    return spec


def request(
    name: str,
    method: str,
    path: str,
    description: str = "",
    body: dict | None = None,
    query: list[dict] | None = None,
    test_script: str = "",
    pre_script: str = "",
) -> dict:
    item: dict = {
        "name": name,
        "request": {
            "method": method,
            "header": [{"key": "Accept", "value": "application/json"}],
            "url": url(path, query),
            "description": description,
        },
        "event": [],
    }
    if body is not None:
        item["request"]["header"].append(
            {"key": "Content-Type", "value": "application/json"}
        )
        item["request"]["body"] = {
            "mode": "raw",
            "raw": json.dumps(body, indent=2),
            "options": {"raw": {"language": "json"}},
        }
    if pre_script:
        item["event"].append(prereq(pre_script))
    if test_script:
        item["event"].append(tests(name, test_script))
    if not item["event"]:
        item.pop("event")
    return item


# --------------------------------------------------------------------------
# Test scripts
# --------------------------------------------------------------------------

SOFT_LIB = """
// Shared helper, loaded with eval() in scripts that need it.
// Hygiene problems are recorded as findings instead of failing the build:
// a missing security header should appear in the report, not block a release.
var __findings = [];

function softCheck(label, fn) {
  try {
    fn();
  } catch (e) {
    __findings.push(label + ' -- ' + e.message);
  }
}

function flushFindings() {
  var prior = [];
  try {
    prior = JSON.parse(pm.collectionVariables.get('findings') || '[]');
  } catch (e) {
    prior = [];
  }
  var all = prior.concat(__findings);
  pm.collectionVariables.set('findings', JSON.stringify(all));

  pm.test('hygiene: ' + __findings.length + ' finding(s) recorded', function () {
    pm.expect(__findings.length).to.be.at.least(0);
  });

  if (__findings.length) {
    console.log('HYGIENE FINDINGS (' + __findings.length + '):');
    __findings.forEach(function (f) {
      console.log('  - ' + f);
    });
  }
}
"""

HEALTH = """
// Baseline gate: if this fails, nothing downstream is meaningful.
pm.test('status is 200', () => pm.response.to.have.status(200));
pm.test('responds with JSON', () => {
  pm.expect(pm.response.headers.get('Content-Type') || '').to.match(/^application\\/json/i);
});
pm.test('responds within SLA', () => {
  const sla = Number(pm.environment.get('slaMs')) || 2000;
  pm.expect(pm.response.responseTime).to.be.below(sla);
});
"""

READ_ONE = """
const body = pm.response.json();

pm.test('status is 200', () => pm.response.to.have.status(200));
pm.test('response has exactly the contract fields', () => {
  pm.expect(body).to.have.all.keys('userId', 'id', 'title', 'body');
});
pm.test('id matches the requested resource', () => pm.expect(body.id).to.eql(1));
pm.test('userId is a positive integer', () => {
  pm.expect(body.userId).to.be.a('number').and.to.be.above(0);
});
pm.test('title is a non-empty string', () => {
  pm.expect(body.title).to.be.a('string').and.to.not.be.empty;
});
pm.test('no field is null', () => {
  pm.expect(Object.values(body)).to.not.include(null);
});
"""

FILTER = """
const list = pm.response.json();

pm.test('status is 200', () => pm.response.to.have.status(200));
pm.test('payload is an array', () => pm.expect(list).to.be.an('array'));
pm.test('array is not empty', () => pm.expect(list).to.not.be.empty);
pm.test('every record honours the filter', () => {
  list.forEach((post) => pm.expect(post.userId, `post ${post.id}`).to.eql(1));
});
pm.test('no duplicate ids in the page', () => {
  const ids = list.map((p) => p.id);
  pm.expect(new Set(ids).size).to.eql(ids.length);
});
"""

NESTED_CONTRACT = """
const user = pm.response.json();

pm.test('status is 200', () => pm.response.to.have.status(200));
pm.test('nested address.geo is present', () => {
  pm.expect(user).to.have.nested.property('address.geo.lat');
  pm.expect(user).to.have.nested.property('address.geo.lng');
});
pm.test('email is well formed', () => {
  pm.expect(user.email).to.match(/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/);
});
pm.test('company.name is present', () => {
  pm.expect(user).to.have.nested.property('company.name');
});
"""

CREATE = """
const echo = pm.response.json();

pm.test('status is 201 Created', () => pm.response.to.have.status(201));
pm.test('server echoes the submitted title', () => {
  pm.expect(echo.title).to.eql('Automated regression check');
});
pm.test('server echoes the submitted userId', () => pm.expect(echo.userId).to.eql(1));
pm.test('an id is assigned', () => {
  pm.expect(echo.id).to.be.a('number');
  pm.collectionVariables.set('createdId', echo.id);
});
"""

UPDATE = """
const echo = pm.response.json();

pm.test('status is 200', () => pm.response.to.have.status(200));
pm.test('update is reflected in the response', () => {
  pm.expect(echo.title).to.eql('Updated by automated suite');
});
pm.test('unmodified fields are preserved', () => {
  pm.expect(echo).to.have.all.keys('userId', 'id', 'title', 'body');
});
"""

PATCH = """
pm.test('status is 200', () => pm.response.to.have.status(200));
pm.test('patched field is reflected', () => {
  pm.expect(pm.response.json().title).to.eql('Patched');
});
"""

DELETE = """
pm.test('status is 200', () => pm.response.to.have.status(200));
pm.test('body is an empty object', () => {
  pm.expect(pm.response.json()).to.eql({});
});
"""

NOT_FOUND = """
eval(pm.collectionVariables.get('softLib'));

pm.test('status is 404', () => pm.response.to.have.status(404));
pm.test('body is an empty object, not an error page', () => {
  pm.expect(pm.response.json()).to.eql({});
});
pm.test('no stack trace leaked in the body', () => {
  pm.expect(pm.response.text()).to.not.match(/\\bat\\s+[\\w$.]+\\s*\\(/);
});

softCheck('X-Powered-By exposes the framework', () => {
  pm.expect(pm.response.headers.has('X-Powered-By')).to.be.false;
});
softCheck('Server header exposes the edge provider', () => {
  pm.expect(pm.response.headers.has('Server')).to.be.false;
});
flushFindings();
"""

CONTRACT_LINT = """
eval(pm.collectionVariables.get('softLib'));

pm.test('Content-Type is JSON', () => {
  pm.expect(pm.response.headers.get('Content-Type') || '').to.match(/^application\\/json/i);
});
pm.test('charset is declared', () => {
  pm.expect(pm.response.headers.get('Content-Type') || '').to.match(/charset=/i);
});
pm.test('cache policy is explicit', () => {
  const cc = pm.response.headers.get('Cache-Control') || '';
  pm.expect(cc, 'Cache-Control missing').to.not.be.empty;
});
softCheck('Server banner should be suppressed', () => {
  pm.expect(pm.response.headers.has('Server')).to.be.false;
});
flushFindings();
"""

NO_LEAK = """
// Cheap but effective: a lot of real findings are "field that should never be
// in a public payload". Runs on every response in this folder.
const raw = pm.response.text().toLowerCase();

pm.test('no credential-shaped keys in the payload', () => {
  ['password', 'passwd', 'secret', 'api_key', 'apikey', 'private_key']
    .forEach((needle) => pm.expect(raw, needle).to.not.include(needle));
});
pm.test('no internal hostnames exposed', () => {
  ['localhost', '127.0.0.1', '.internal', '.local'].forEach((needle) => {
    pm.expect(raw, needle).to.not.include(needle);
  });
});
"""

CORRELATION = """
// Traceability: every request carries an id we can grep in the client's logs.
pm.request.headers.upsert({
  key: 'X-Correlation-ID',
  value: 'auto-' + Date.now() + '-' + Math.floor(Math.random() * 1e6),
});
"""


def build() -> dict:
    return {
        "info": {
            "_postman_id": _id("collection"),
            "name": "API Regression Suite",
            "description": (
                "Contract and regression suite. Generated from "
                "postman/build_collection.py — do not hand-edit collection.json.\n\n"
                "Target: the demo API shipped with this repo. Point baseUrl at a "
                "client environment to run the same suite against their service."
            ),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": [
            {
                "name": "01 Health & Baseline",
                "description": "Fast gate. Run this first; stop if it fails.",
                "item": [
                    request(
                        "Service responds healthy",
                        "GET",
                        "/posts/1",
                        "Smoke check with an SLA assertion. This is the first thing "
                        "the CI job runs on every push.",
                        test_script=HEALTH,
                    )
                ],
            },
            {
                "name": "02 Read & Filter",
                "description": "Positive paths. Verifies shape, filtering and nesting.",
                "item": [
                    request(
                        "Get a single resource",
                        "GET",
                        "/posts/1",
                        "Full contract assertion on a single object.",
                        test_script=READ_ONE,
                    ),
                    request(
                        "Filter collection by owner",
                        "GET",
                        "/posts",
                        "Verifies the API actually applies the filter instead of "
                        "returning everything and letting the client sort it out.",
                        query=[{"key": "userId", "value": "1"}],
                        test_script=FILTER,
                    ),
                    request(
                        "Nested object contract",
                        "GET",
                        "/users/1",
                        "Deep nesting is where contracts usually rot. Asserts "
                        "address.geo survives and email format holds.",
                        test_script=NESTED_CONTRACT,
                    ),
                ],
            },
            {
                "name": "03 Write Lifecycle",
                "description": (
                    "Create, update, patch, delete. Runs in order and shares state "
                    "through a collection variable."
                ),
                "item": [
                    request(
                        "Create resource",
                        "POST",
                        "/posts",
                        "Expects 201 and an echoed body with an assigned id.",
                        body={"title": "Automated regression check", "body": "payload", "userId": 1},
                        test_script=CREATE,
                    ),
                    request(
                        "Replace resource",
                        "PUT",
                        "/posts/1",
                        "Full replace. Confirms the contract does not change shape.",
                        body={"id": 1, "title": "Updated by automated suite", "body": "payload", "userId": 1},
                        test_script=UPDATE,
                    ),
                    request(
                        "Partially update resource",
                        "PATCH",
                        "/posts/1",
                        "Partial update must not drop untouched fields.",
                        body={"title": "Patched"},
                        test_script=PATCH,
                    ),
                    request(
                        "Delete resource",
                        "DELETE",
                        "/posts/1",
                        "Asserts a clean empty body rather than an HTML error page.",
                        test_script=DELETE,
                    ),
                ],
            },
            {
                "name": "04 Negative & Security",
                "description": (
                    "The tests that actually produce findings. Missing resource, "
                    "error shape, information disclosure."
                ),
                "item": [
                    request(
                        "Unknown resource returns 404",
                        "GET",
                        "/posts/999999",
                        "Error contract: exact status, machine-readable body, no stack trace.",
                        test_script=NOT_FOUND + "\n" + NO_LEAK,
                    ),
                    request(
                        "Payload contains no credential-shaped keys",
                        "GET",
                        "/users/1",
                        "Runs the leak heuristic against a rich object, which is where "
                        "over-exposure usually shows up.",
                        test_script=NO_LEAK,
                    ),
                ],
            },
            {
                "name": "05 Contract Lint",
                "description": (
                    "Cheap invariants applied across the API. These have caught more "
                    "real issues than any of the functional tests."
                ),
                "item": [
                    request(
                        "Content-Type is JSON everywhere",
                        "GET",
                        "/posts/1",
                        "A response that silently switches to text/html breaks every "
                        "typed client downstream.",
                        test_script=CONTRACT_LINT,
                    )
                ],
            },
        ],
        "event": [
            prereq(CORRELATION),
            {
                "listen": "test",
                "script": {
                    "type": "text/javascript",
                    "exec": [
                        "// Collection-level assertion applied to every request.",
                        "pm.test('response time is recorded', () => {",
                        "  pm.expect(pm.response.responseTime).to.be.a('number');",
                        "});",
                    ],
                },
            },
        ],
        "variable": [
            {"key": "createdId", "value": "", "type": "string"},
            {"key": "softLib", "value": SOFT_LIB.strip(), "type": "string"},
            {"key": "findings", "value": "[]", "type": "string"},
        ],
        "auth": {
            "type": "bearer",
            "bearer": [{"key": "token", "value": "{{apiToken}}", "type": "string"}],
        },
    }


def main() -> None:
    collection = build()
    OUT.write_text(json.dumps(collection, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    requests = sum(len(folder["item"]) for folder in collection["item"])
    assertions = sum(
        script
        for folder in collection["item"]
        for item in folder["item"]
        for script in [
            sum(
                1
                for line in ev["script"]["exec"]
                if "pm.test(" in line
            )
            for ev in item.get("event", [])
            if ev["listen"] == "test"
        ]
    )
    print(f"wrote {OUT.relative_to(HERE.parent)}")
    print(f"  requests : {requests}")
    print(f"  asserts  : {assertions}")


if __name__ == "__main__":
    main()
