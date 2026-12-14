# AgentEval Core

Did your agent retry the lookup in the right order? Compare expected and recorded tool names offline in Python 3.10+. MIT, zero runtime dependencies, no account required.

> **GitHub Action (CI)** · `uses: rxlee123/agent-eval-action@v1`<br>
> [Copy the workflow for baseline and candidate files](https://github.com/rxlee123/agent-eval-action) · [AgentEval Pro Kit · $19](https://rxlee3.gumroad.com/l/zslfej)

```sh
python -m pip install .
agent-eval-core run -o current.json
```

That checks the 10 bundled examples against synthetic observations. Use `python -m agent_eval_core run` directly from a checkout for an offline demo. Install pytest separately to run `python -m pytest -q`.

## Check your agent

Save this as `suite.json`.

```json
{"cases":[{"id":"retry","prompt":"Refresh the feed after a timeout","expect":["fetch","wait","fetch"]}]}
```

Export your agent's ordered tool names to `observed.json`.

```json
{"retry":["fetch","wait"]}
```

Run `agent-eval-core run suite.json --observed observed.json`. A missing retry returns exit 1 with the expected and actual sequences in JSON. Append `"fetch"` to the observed sequence and rerun for exit 0. Invalid input returns 2. Supply all and only the expected IDs. IDs use ASCII letters, digits, dots and hyphens. Without `--observed`, put an `actual` list in each case. An empty list means no calls. Core never invokes your agent or executes a tool.

The included `.github/workflows/agent-eval-core.yml` runs the demo on pull requests. Replace the example invocation with your own trace export and check before relying on it as a release gate.

Before comparing pass rates, use the [Agent Eval Power Calculator](https://gist.github.com/rxlee123/4bc55aa1eb02680cf772154713ea29e0) to estimate how many independent samples each version needs.

Prefer a browser? Try the [AI Agent Eval Sample-Size & CI Cost Planner](https://rxlee123.github.io/tools/agent-eval-suite-planner.html).

## Choose what you need

| Capability | Free Core | AgentEval CI Pro Kit · $19 USD |
| --- | --- | --- |
| MIT source, Python 3.10+, offline replay | Yes | Yes |
| Included synthetic cases | 10 | 40 |
| Sequence checks | Exact | Exact and ordered subset |
| Input | JSON name lists | JSON or limited YAML suites, full traces, HTTP |
| Argument and output schema subset, regex, concept groups | — | Yes |
| Token, USD and latency gates, baseline comparison | — | Yes |
| Reports | JSON | JSON, standalone HTML, JUnit, Markdown |
| Automation | GitHub Actions | GitHub Actions, Dockerfile, playbook |

[Get the Pro Kit](https://rxlee3.gumroad.com/l/zslfej) if you need those checks. The packages install independently. For migration, wrap `expect` in `{"exact": [...]}` and replace observed names with trace objects including arguments, output and metrics. Both editions allow commercial use and redistribution under [MIT](LICENSE). Provider charges are separate.

## Engineering Guide

[Catch a missing retry with an ordered tool trace](docs/guides/agent-eval-ci-regression-gates.md)

## Try it without installing anything

Try the same checks in your browser with the free [Agent & Prompt Eval Diff](https://rxlee123.github.io/tools/agent-eval-diff.html) page — no install, no upload, no account. It loads a local fixture you can edit and copies a ready-to-paste CI gate when you are done.

## Run it as an MCP server

The packaged stdio server [`agent-ci-mcp-server`](https://github.com/rxlee123/agent-ci-mcp-server) is published in the [Official MCP Registry](https://registry.modelcontextprotocol.io/) as `io.github.rxlee123/agent-ci-mcp-server` and to GitHub Container Registry, so any MCP client can start it with:

```sh
docker run -i --rm ghcr.io/rxlee123/agent-ci-mcp-server:1.0.3
```

Point Claude Desktop, Cursor or another MCP client at that command, or copy the `mcpServers` snippet from the [servers section](https://rxlee123.github.io/#servers) of the storefront. Free tool coverage is the same as this core; the Pro kit adds the reporting layer.

## Related tools

Other MIT cores:

- [llm-cost-core](https://github.com/rxlee123/llm-cost-core)
- [mcp-guard-core](https://github.com/rxlee123/mcp-guard-core)
- [mcp-server-starter-core](https://github.com/rxlee123/mcp-server-starter-core)
- [rag-eval-core](https://github.com/rxlee123/rag-eval-core)

[Compare all five kits](https://rxlee123.github.io/) or [buy the Complete 5-in-1 Suite Bundle for $39](https://rxlee3.gumroad.com/l/qklfjg).

The [7-in-1 All-Access Suite ($49)](https://rxlee3.gumroad.com/l/memccg) adds AgentTrace and PromptDiff. Save $80 compared with buying all seven kits separately.

[Free browser tool](https://rxlee123.github.io/tools/agent-eval-diff.html) · [All free tools](https://rxlee123.github.io/tools/) · [Fixed-scope RannyX Engineering Studio services](https://rxlee123.github.io/#services)
