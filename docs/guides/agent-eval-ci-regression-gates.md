# Catching a missing retry in CI with a list of tool names

Suppose a feed refresh times out. Your agent calls `fetch`, waits, and returns a cached answer. A snapshot of that answer might look fine. The trace tells a different story. The second `fetch` never happened.

For a workflow with a fixed retry contract, I want a small test that reports the missing step. We maintain [AgentEval Core](https://github.com/rxlee123/agent-eval-core), an MIT Python package for comparing ordered tool names offline. It runs without a provider account. Start in a fresh Core checkout with Python 3.10+ and a POSIX shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install . pytest
python -m pytest -q
agent-eval-core run -o starter-report.json
python - <<'PY'
import json
from pathlib import Path
report = json.loads(Path('starter-report.json').read_text())
print(report['passed'], 'of', report['total'])
PY
```

Our Python 3.14.4 run passed **26 package tests** and **10 of 10 starter cases**. Those cases ship with synthetic observations. They confirm the runner works with its own fixtures. To test a change in your agent, supply a separate observation file from that build.

## Start with a failing observation

```sh
cat > suite.json <<'JSON'
{"cases":[
  {"id":"retry","prompt":"Refresh after timeout","expect":["fetch","wait","fetch"]},
  {"id":"cache-hit","prompt":"Use fresh cached data","expect":[]}
]}
JSON
printf '%s\n' '{"retry":["fetch","wait"],"cache-hit":[]}' > observed.json
status=0
agent-eval-core run suite.json --observed observed.json -o candidate.json || status=$?
test "$status" -eq 1
python - <<'PY'
import json
from pathlib import Path
report = json.loads(Path('candidate.json').read_text())
for row in report['results']:
    if not row['passed']:
        print(row['id'], row['expected'], row['actual'])
PY
```

The failing row shows `retry ['fetch', 'wait', 'fetch'] ['fetch', 'wait']`. Exact list equality preserves both order and repetition. A set would discard the repeated call and accept this regression. The empty list in `cache-hit` explicitly requires zero calls. Omitting that ID altogether means a missing observation and returns status 2.

## Connect the exporter

Here is a synthetic replacement for the trace collector. In a real workflow, collect events at the point where the harness dispatches each call. Keep the evaluation case ID attached throughout the run. Initialize an empty sequence only for a case that actually completed. Otherwise a skipped case might appear to have correctly made zero calls.

```sh
python - <<'PY'
import json
from pathlib import Path
completed = {
    'retry': [{'name':'fetch'}, {'name':'wait'}, {'name':'fetch'}],
    'cache-hit': []
}
observed = {key: [event['name'] for event in events]
            for key, events in completed.items()}
Path('observed.json').write_text(json.dumps(observed), encoding='utf-8')
PY
agent-eval-core run suite.json --observed observed.json -o candidate.json
```

This time the command exits 0. Core compares the lists and never invokes a tool or interprets the prompt. The report includes case IDs and sequences of names. Keep arguments, user messages and raw results out of the export.

## Make the exit code count

After installing Core and exporting fresh observations in CI, use the final command directly as a required step. For GitHub Actions the step can be as small as this.

```yaml
- name: Check recorded tool order
  run: agent-eval-core run suite.json --observed observed.json -o candidate.json
```

Keep the expected-failure wrapper in the tutorial only. CI should stop on either 1 (a mismatch) or 2 (bad input or execution error). Retain the JSON on mismatch for diagnosis. Use a clean workspace so a failed export cannot leave yesterday’s passing trace behind.

Exact order is appropriate when the order is part of the contract. Two independent lookups running concurrently may finish in either order. For that workflow, split the checks by independent branch or design an assertion that permits both outcomes. Even a perfect sequence says nothing about the correctness of the arguments or the returned answer.

**Disclosure.** We maintain this free MIT project and sell the [AgentEval CI Pro Kit](https://rxlee3.gumroad.com/l/zslfej) and the [$39 Complete 5-in-1 Suite Bundle](https://rxlee3.gumroad.com/l/qklfjg). The examples require no purchase. [Compare editions](https://rxlee123.github.io/). Written with AI assistance.
