# ForBeginners validation report

Review date: 12 December 2026. Baseline: `main` at `0ba4ba720fb7e807aa09832b07f97e72248a587a`. This is a template sandbox, not a numbered course.

This report distinguishes completed checks from blocked work. It does not certify the template as production-ready. Azure account, tenant, subscription, environment and resource-group identifiers are deliberately excluded.

## Executive summary

- Corrected expired README guidance, current-product terminology, workshop/course routes, site navigation and canonical URL.
- Fixed reproducible root-script defects: incorrect customiser paths, truncated Bicep output, unsafe regeneration and loss of state after failed or ambiguous teardown.
- Reconciled the two Python dependency manifests without migrating SDK generations or duplicating the open aiohttp PR.
- Five isolated script regression tests pass. Bash/PowerShell parse checks pass. Bicep compiles with existing warnings, and an isolated Azure provision preview succeeds without creating the disposable resource group.
- Six frozen-branch previews also pass in isolated copies without creating their disposable resource groups. Full deployment, application verification/redeployment/cleanup, container builds, strict MkDocs builds, complete security scanners and per-PR runtime checks remain outstanding. Do not interpret previews or import checks as end-to-end validation.

## Inventory and upstream drift

The [complete 450-file baseline inventory](VALIDATION_INVENTORY.csv) records path, type, runtime, dependency source, dedicated-test evidence, last commit date and size. It describes the reviewed main snapshot before this update, including subsequently removed OS metadata.

The [upstream blob comparison](VALIDATION_UPSTREAM_DRIFT.csv) maps `.azd-setup/` to upstream root at `abf8f3dabb2c30c004e9851dde0dc10f98aee6b3` (8 October 2026). Of 203 vendored files, 127 are identical, 39 differ and 37 are local-only; upstream has 29 additional files. This is a content comparison, not a claim that every difference is an error.

| Area | Contents / important distinction |
|---|---|
| Root | README, SECURITY, SUPPORT, Code of Conduct, MIT licence, ignore rules, MkDocs configuration and development requirements |
| `.azd-setup/` | Actual azure.yaml, infrastructure, app, hooks, nested container, inherited guidance and tests |
| `.devcontainer/` | Root Python 3.12 Bullseye environment, Azure CLI/azd floating features, Node feature major 1, documentation dependency post-create command |
| Nested container / application | Python 3.11 Bullseye development image versus Python 3.13.8 Bookworm app image and Node 22; not proven equivalent |
| `.github/` | Baseline root CodeQL configuration; new pinned read-only validation workflow and manual Pages workflow |
| Root `scripts/` | Bash auth, regeneration, additional models and teardown tools; new isolated regression tests |
| `docs/` | Six Markdown pages plus logo, CSS and HTML override; now explicitly mapped in nav |
| Data | Contoso placeholder, Skillable workshop notes, Zava source/derived catalogue; remove tracked OS metadata |

| Intentional or unresolved difference | Evidence / action |
|---|---|
| Vendored template 1.0.4 versus upstream 2.5.0 | Workshop wrapper is intentional; a wholesale SDK/API migration is not part of this fix |
| azd >= 1.14.0 | Matches upstream's declared template minimum; newer Foundry extension flow has a separate >= 1.37.0 prerequisite |
| Model/environment defaults | Raw Bicep, azd parameter overrides and regeneration choices differ; the deployment guide now distinguishes them |
| SDK generation | Retain Azure AI Projects 1.0.0b11 and Agents 1.0.0; upstream now uses newer Projects APIs that require migration work |
| Dependency install paths | Align pyproject with requirements, including direct dotenv and OpenTelemetry API imports; do not silently select a newer SDK through an unbounded editable install |
| Data and root workshop tooling | Zava/Skillable and MkDocs wrapper are local workshop additions, not upstream starter features |

### Data provenance

Baseline data-directory totals include documentation and generators, not just model grounding data.

| Data | Files | Bytes | Source / licence |
|---|---:|---:|---|
| Contoso | 1 | 470 | Placeholder links to `nitya/contoso-outdoors`; upstream licence endpoint reports MIT |
| Skillable | 3 | 9,020 | Repository workshop notes; no separate upstream dataset licence declared |
| Zava | 217 | 601,370 | Attributed Microsoft Zava dataset; upstream MIT licence verified; local derived/curated files documented |

The Zava README now links the upstream licence and explains derived-data and untrusted-content boundaries. The byte-level derivation and provenance of every embedded template sample file have not been independently established.

### Site page map

| Page | Navigation / course route |
|---|---|
| `docs/index.md` | Home; prerequisites/new-to-azd route and interactive workshop |
| `docs/guide/index.md` | Workshop overview; sandbox versus full course |
| `docs/guide/01-Introduction/index.md` | Getting started; Chapter 1 and distinct Foundry extension prerequisites |
| `docs/guide/02-Exploration/index.md` | Template exploration; Chapters 3, 4 and 6 |
| `docs/guide/03-Development/index.md` | Application development; Chapters 2, 3 and 7 |
| `docs/guide/04-Customization/index.md` | Customisation/next steps; Chapters 4 and 8, workshop wrap-up |

## Existing issue and PR triage

All open issues and issues closed since 13 September 2026 were queried. Both sets were empty. Three older closed policy issues fall outside the requested window and require no action.

| # | Title | Area | Category | Severity | Status | Duplicate of / belongs in | Recommended action |
|---|---|---|---|---|---|---|---|
| None | No matching issues | N/A | N/A | N/A | Empty queue | N/A | Do not create duplicates or reopen old policy records |

| # | Title | Type | CI observed | Conflicts | Risk | Recommended action |
|---|---|---|---|---|---|---|
| [42](https://github.com/microsoft/ForBeginners/pull/42) | aiohttp 3.13.3 to 3.14.1 | Dependabot | CLA success; CodeQL neutral; no functional build evidence | Mergeable/clean at review | Medium | Leave open; affected Python/runtime/template checks required; coordinate manifest reconciliation |
| [43](https://github.com/microsoft/ForBeginners/pull/43) | Vite 6.4.1 to 6.4.3 | Dependabot | CLA success; CodeQL neutral; no frontend build evidence | Mergeable/clean at review | Medium pending build | Leave open; frozen-lockfile install, typecheck, frontend and affected template checks required |

Both have existing dependency/language labels, no assignee, no submitted reviews/comments and no linked closing issue. They were inactive for 178 and 165 days respectively at review. Staleness is not a reason to close them.

PR 42 is a minor update with documented upstream behavioural changes; PR 43 is a patch update that also refreshes transitive lockfile entries. Release notes were inspected, but neither PR was applied or functionally retested. No comments, reviews, labels, merges, closures or rejections were posted.

## Validation results

Statuses below apply to the stated check only, not the whole platform.

| Area | Status | Command / evidence | Limitations |
|---|---|---|---|
| Root script safeguards | Working | `python -m unittest discover -s scripts/tests -v`: five tests pass | Local temporary fixtures and CLI/jq doubles; no live auth/logout/deletion |
| Bash syntax | Working | `bash -n` on ten scripts | Not ShellCheck or complete runtime validation |
| PowerShell syntax and model-quota tests | Working | AST parsing: seven files, zero syntax errors; existing Pester suite: 11 passed, zero failed | Quota tests mock both CLIs; not a live hook/deployment test |
| PowerShell static analysis | Works with findings | PSScriptAnalyzer 1.25.0: 71 warnings, six informational records, no error-severity records | Existing global variables, Write-Host, encoding and whitespace findings are not rewritten wholesale |
| Python dependency paths | Working for resolution/import checks | Isolated Python 3.13.14 install and `pip check`; 17 matching direct declarations; API modules and SDK symbols import | Transitive dependencies are not locked; Windows cannot import Unix-only Gunicorn worker dependency `fcntl`; no live agent/API test |
| MkDocs configuration | Working: static checks only | All six pages map to nav; relative paths resolve; empty feature entry and duplicate requirement removed | Strict build/serve/browser checks await documentation tooling |
| MkDocs strict build | Blocked | `python -m mkdocs --version`: module missing in parent environment | Package configuration is being arranged privately; do not claim a build passed |
| Bicep | Works with existing warnings | `az bicep build --file .azd-setup/infra/main.bicep --stdout`: exit 0 | Existing nullability, dashboard schema and linter warnings remain; no API-version-wide audit or PSRule/Checkov run |
| Azure preflight | Working: read-only scope check | Requested identities matched in both CLIs; four documented model/version pairs listed in Sweden Central | Availability listing is not quota, permission or deployment success |
| Provision preview | Working: isolated copy only | azd 1.40.2, Sweden Central, `azd provision --preview --no-prompt`: exit 0, 35.6 seconds; resource plan observed | No up, deployed endpoint, grounded answer, tracing test or redeployment |
| Azure cleanup | Not applicable to preview | Unique disposable resource group absent before and after preview | No `azd down` was needed/run; no claim about pre-existing resources elsewhere |
| Dev containers | Not run | Docker daemon available; configurations inspected | No build or post-create verification |
| Site publishing | Configuration added, not deployed | Manual pinned workflow builds an artifact and deploys only from main | Maintainer must switch Pages source from legacy gh-pages to GitHub Actions and review environment protection |
| CodeQL | Blocked on remote analysis/settings | Broadened stored config to Python/scripts/frontend; dynamic default setup observed | Config use and successful current-head analysis not established; settings query returned 403; do not add conflicting advanced workflow blindly |
| Full-history secret scan / dependency audits | Not run | Existing alert metadata reviewed | gitleaks/trufflehog, pip-audit/npm audit and IaC security scanner not completed |
| Frozen branches | Working: six isolated previews only | Six event/release/model snapshots: `azd provision --preview --no-prompt` exits 0; disposable groups absent afterward | Historical parked branch has no azure.yaml; strict site builds remain outstanding; no branch modified |
| Open PRs | Not run | Read-only diff inventory complete | Per-PR install, build, application and affected template checks remain outstanding |

The regression tests reproduce and cover preservation of the Bicep resource tail, customisation rerun behaviour, refusal to overwrite a template, preservation of failed cleanup state, and refusal to choose among multiple environments.

### External links

The initial root/site URL pass followed redirects and returned HTTP 200 for 36 URLs, including nine proposed chapter/workshop routes. Eleven redirects were recorded. A subsequent pass over the edited root/site/deployment/data guidance checked 27 distinct Markdown URL targets, all HTTP 200. This does not certify every fragment, JS-rendered page, inherited template document or subsequent target change.

The added learning routes point to the real chapter files on companion-course main:

- [Chapter 1: Foundation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-01-foundation/README.md)
- [Chapter 2: AI-First Development](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-02-ai-development/README.md)
- [Chapter 3: Configuration and Authentication](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-03-configuration/README.md)
- [Chapter 4: Infrastructure and Deployment](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-04-infrastructure/README.md)
- [Chapter 6: Pre-Deployment Validation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-06-pre-deployment/README.md)
- [Chapter 7: Troubleshooting and Debugging](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-07-troubleshooting/README.md)
- [Chapter 8: Production and Enterprise Patterns](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-08-production/README.md)
- [Interactive workshop](https://github.com/microsoft/AZD-for-beginners/blob/main/workshop/README.md)
- [Workshop wrap-up](https://github.com/microsoft/AZD-for-beginners/blob/main/workshop/docs/instructions/7-Wrap-up.md)

## Branch status

Counts compare remote branch snapshots to the reviewed main commit. Purposes marked inferred require maintainer confirmation. All listed branches were left unchanged.

| Branch | Ahead / behind main | Purpose | Build / preview |
|---|---|---|---|
| main | 0 / 0 | Default | Main-snapshot checks above |
| aitour26-demos | 1 / 18 | AI Tour demos, inferred | Preview passes: 39.2 seconds; strict build not run |
| for-release-1.0.4 | 0 / 18 | Release snapshot, inferred | Preview passes: 86.5 seconds; strict build not run |
| models-for-beginners | 0 / 13 | Companion-course variant, inferred | Preview passes: 23.5 seconds; strict build not run |
| msbuild26-hosted | 0 / 2 | Build hosted workshop, inferred | Preview passes: 23.5 seconds; strict build not run |
| msignite25-lab516 | 0 / 25 | Ignite LAB516; matching Skillable note exists | Preview passes: 24.0 seconds; strict build not run |
| msignite25-prel13 | 34 / 25 | Ignite PREL13; matching Skillable note exists | Preview passes: 40.2 seconds; strict build not run |
| parked-v1/pre-Aug-2025 | 0 / 46 | Historical snapshot, inferred | No azure.yaml in snapshot; preview not applicable; strict build not run |
| gh-pages | No common ancestor | Published site | Pages API reports built; freshness unverified |
| alert-autofix-10 | 0 / 3 | Automated-fix branch | Not run |
| copilot/fix-codeql-workflow-failure | 0 / 4 | Merged fix branch | Not run |
| fix/s360-quota-command-injection | 0 / 1 | Merged fix branch | Not re-reported |
| Dependabot aiohttp branch | 1 / 2 | PR 42 | Not applied |
| Dependabot Vite branch | 1 / 2 | PR 43 | Not applied |

Frozen-branch previews used azd 1.40.2 in Sweden Central and temporary private snapshots, not branch checkouts or edits. Each uniquely scoped resource group was verified absent before and after the preview. No application deployment or teardown was run. The parked snapshot contains MkDocs configuration and requirements but no azd project.

## Findings and disposition

These are report priorities/classifications, not newly created GitHub labels. Existing relevant labels include bug, documentation, enhancement, dependencies, python and javascript; no new labels were created.

| ID | Path / area | Finding | Category | Severity | Decision / current state | Linked issue or PR |
|---|---|---|---|---|---|---|
| C1 | README | Expired date and conflicting issue policy | Content error | Medium | Fixed without claiming stability | None |
| C2 | Root/site prose | Legacy branding and typo | Content error | Low | Updated current-product references in edited guidance; inherited corpus not comprehensively rewritten | None |
| C3/C5 | README/site | Missing chapter routes; sparse/duplicate headings | Content completeness | Medium | Focused sandbox explanations and deep links added | None |
| C4 | MkDocs | Wrong canonical URL, empty feature, duplicate pin | Docs site/config | Medium | Config corrected; strict build still outstanding | None |
| C6 | Deployment guidance | Incomplete lifecycle/cost/security notes | Content error | Medium | Canonical root and template deployment guides revised; wider inherited pages require follow-up audit | None |
| C7 | Python manifests | Different constraints per install path | Template drift | Medium | Reconciled, preserving existing SDK generation and aiohttp version | PR 42 context |
| C8 | Root scripts | Wrong root path, truncated Bicep output, unsafe regeneration/cleanup failure handling | Bug | Medium | Minimal corrections and five isolated regressions | None |
| C9/S2 | CI/CodeQL | Missing root validation/site pipeline; incomplete successful analysis evidence | CI/validation | Medium | Pinned workflows/config added; maintainer settings and successful remote run outstanding | None |
| C10 | Zava | OS metadata and limited provenance explanation | Data hygiene | Low | Metadata removed; licence/trust guidance added | None |
| C11 | Upstream | Intentional drift not documented | Template drift | Medium | Baseline and known customisations recorded; no speculative migration | None |
| S1 | Dependencies | Existing alert backlog | Security maintenance | High, inherited ratings | Private alert review and validated updates still required; no new public vulnerability issue | PRs 42/43 are related, not a complete remediation |

No finding has yet been confirmed to require an upstream issue. Do not file speculative reports against the upstream starter or companion course.

## Public-safe security summary

A bounded read-only security review established no new high-confidence exploitable application vulnerability. This is not equivalent to a full security assessment or a clean scan.

| ID | Area | Finding | Severity | CVE or CWE | Mitigation | Disclosure route |
|---|---|---|---|---|---|---|
| S1 | Dependencies | 109 open Dependabot alert instances: 36 high, 49 medium, 24 low; not necessarily distinct vulnerabilities | High, upstream ratings | CWE-1395; individual CVEs not independently assessed | Review private queue, prioritise reachability, validate updates | Maintainer security queue; MSRC if an exploitable product issue is established |
| S2 | CodeQL | Current-head JS/TS execution error; successful Python analysis at that exact head not observed | Validation gap | N/A | Diagnose analysis and verify both languages | Maintainer workflow review |

Dependabot alerts/security updates, CodeQL default setup, secret scanning and push protection are enabled. Default Actions token permissions are read-only. Alert metadata showed zero open/ten fixed CodeQL alerts and no secret alerts returned; none of those counts establishes successful full coverage. Private vulnerability reporting and AI secret detection are disabled optional settings, not proven vulnerabilities.

Ignore rules now cover `.azure/`, `.env*` with explicit sample exceptions and publishing profiles. No secrets or exploitable details are included here. No real secret was identified for rotation and no advisory was created. Full-history scanning remains outstanding: a non-shallow clone with 59 reachable commits is not evidence that those commits were scanned.

Follow [SECURITY.md](SECURITY.md) and [MSRC](https://msrc.microsoft.com/create-report) for private disclosure.

## Azure cost and cleanup record

No application deployment or chargeable resource creation was attempted. The isolated main preview and six frozen-branch previews succeeded; each uniquely named disposable resource group was verified absent before and afterward. Region: Sweden Central; azd: 1.40.2. No live endpoint, agent response, monitoring, redeployment or teardown duration exists to report.

The next Azure stage must use only the approved identity and newly dedicated disposable scope, preview before up, record each step's duration, then run `azd down --force --purge` and verify no resources remain in that scope. Do not publish identifying account or environment details.

## Remaining maintainer actions

Keep the separate maintainer action list outside this public report. No merge, close, reject, comment, issue/advisory or settings mutation was performed.

Before calling the eight-phase task complete: establish missing local tooling through the privately approved configuration; run strict MkDocs/browser/container checks, full scanners, frozen-branch site builds and per-PR checks; complete an approved end-to-end deployment/verification/redeployment/cleanup; confirm successful CI/CodeQL and review Pages settings. Create only approved issues/advisories and publish the requested PR with explicit limitations and no Agent assessment block.
