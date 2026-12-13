# ForBeginners validation report

Review date: 12 December 2026. Baseline: `main` at `0ba4ba720fb7e807aa09832b07f97e72248a587a`. This is a template sandbox, not a numbered course.

This report distinguishes completed checks from blocked work. It does not certify the template as production-ready. Azure account, tenant, subscription, environment and resource-group identifiers are deliberately excluded.

## Executive summary

- Corrected expired README guidance, current-product terminology, workshop/course routes, site navigation and canonical URL.
- Fixed reproducible root-script defects: incorrect customiser paths, truncated Bicep output, unsafe regeneration and loss of state after failed or ambiguous teardown.
- Migrated to current Foundry versioned agents and conversations/Responses, retaining File Search and optional Azure AI Search. Versioned chat and embedding defaults meet the verified eight-month retirement horizon; live grounding and compatibility still need deployment proof.
- Six isolated script regressions and 14 migrated-runtime tests pass. Linux dependency checks and Gunicorn configuration pass. Windows/Linux app/test environment audits and the 29-package site dependency closure report zero known OSV advisory instances after targeted updates. The current site builds strictly; rendering and search work in the browser.
- Six frozen-branch site builds and six isolated provision previews pass. Reachable-history and changed-worktree Gitleaks scans report no findings. Remote workshop validation and Python 3.11/3.13 backend jobs pass, as does Python CodeQL. JavaScript CodeQL source discovery, full deployment/cleanup, container builds and npm checks remain blocked or outstanding; previews and offline tests are not end-to-end proof.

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
| Vendored template 1.0.4 versus upstream 2.5.0 | Workshop wrapper and origin metadata remain; a separately approved bounded SDK/API migration is now included to avoid the classic service retirement |
| azd >= 1.14.0 | Matches upstream's declared template minimum; newer Foundry extension flow has a separate >= 1.37.0 prerequisite |
| Model/environment defaults | Raw Bicep, azd parameter overrides and regeneration choices differ; the deployment guide now distinguishes them |
| SDK generation | Migrated to Azure AI Projects 2.3.0 and OpenAI 2.54.0; versioned agents and conversations/Responses replace classic assistants/threads/runs; inherited evaluation examples are explicitly unmigrated |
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
| [42](https://github.com/microsoft/ForBeginners/pull/42) | aiohttp 3.13.3 to 3.14.1 | Dependabot | CLA success; CodeQL neutral; no branch-specific functional build evidence | Clean against main; three-way merge simulation conflicts with this update's reconciled manifests | Medium | Proposed 3.14.1 is superseded by this update's audited 3.14.4; maintainer reconciliation needed, no merge/closure approved |
| [43](https://github.com/microsoft/ForBeginners/pull/43) | Vite 6.4.1 to 6.4.3 | Dependabot | CLA success; CodeQL neutral; no frontend build evidence | Mergeable/clean at review | Medium pending build | Leave open; frozen-lockfile install, typecheck, frontend and affected template checks required |

Both have existing dependency/language labels, no assignee, no submitted reviews/comments and no linked closing issue. They were inactive for 178 and 165 days respectively at review. Staleness is not a reason to close them.

PR 42 is a minor update with documented upstream behavioural changes; its proposed version is below the security-fixed 3.14.4 selected and audited here. PR 43 is a patch update that also refreshes transitive lockfile entries. Release notes were inspected. A local `git merge-tree --write-tree` simulation of PR 42 against this update conflicts; no branch or worktree was merged and no install was attempted from that conflicted result. PR 43's frontend install/build remains blocked on private npm routing. No comments, reviews, labels, merges, closures or rejections were posted.

## Validation results

Statuses below apply to the stated check only, not the whole platform.

| Area | Status | Command / evidence | Limitations |
|---|---|---|---|
| Root script safeguards | Working | `python -m unittest discover -s scripts/tests -v`: six tests pass, including upstream identity-authentication preservation | Local temporary fixtures and CLI/jq doubles; no live auth/logout/deletion |
| Bash syntax / lint | Working with lower-severity findings | `bash -n` on ten scripts; ShellCheck error-severity check exits 0 after targeted corrections | Eight style/information/warning findings remain; not complete runtime validation; LF checkout rules added |
| PowerShell syntax and model-quota tests | Working | AST parsing: seven files, zero syntax errors; existing Pester suite: 11 passed, zero failed | Quota tests mock both CLIs; not a live hook/deployment test |
| PowerShell static analysis | Works with findings | PSScriptAnalyzer 1.25.0: 71 warnings, six informational records, no error-severity records | Existing global variables, Write-Host, encoding and whitespace findings are not rewritten wholesale |
| Python dependency paths / migrated runtime | Working for isolated checks | Windows Python 3.13.14 and Linux Python 3.13.18 installs pass `pip check` and 14 runtime tests; Linux Gunicorn configuration passes; hosted Python 3.11/3.13 jobs also pass | Local Linux checks use a cached official Python container with read-only source, ephemeral executable venv/cache and no Azure credentials; not the complete application image or a live agent test |
| Optional embedding generation / Search helpers | Working offline after fixes | Inherited suite now runs 11 tests: eight pass, three explicitly classic live tests stay skipped; chunk sizes 2/4, current async embeddings calls, batch/document boundaries, CSV rows and invalid configuration are checked; 14 runtime tests still pass | Tokenizer and service calls are mocked; optional NLTK/data installation and live generation are not certified; bundled vectors are unchanged |
| MkDocs configuration and browser | Working | Six pages map to nav; relative paths resolve; images/styles load; search returns four matching documents for `sandbox`; no horizontal overflow in checked desktop view | Actual site pages contain no code fences, so code-copy interaction is not applicable; local HTTP server stopped after checks |
| MkDocs strict build / dependencies | Working | Material 9.8.2, PyMdown Extensions 13.1.2; `python -m mkdocs build --strict`: exit 0; OSV-backed pip-audit of the 29-package documented dependency closure: zero known advisory instances after fixing six | Validation-tool dependencies are excluded from that closure; new Material prints an end-of-life notice for 5 May 2027, requiring future maintainer planning |
| Bicep | Works with existing warnings | Final `az bicep build --file .azd-setup/infra/main.bicep --stdout`: exit 0, 73 diagnostic lines | Existing nullability, dashboard schema and linter warnings remain; no API-version-wide audit |
| Azure preflight | Working: read-only scope check | Approved identities reverified privately in both CLIs; selected model/version pairs listed in Sweden Central | Availability listing is not quota, permission or deployment success |
| Provision preview | Working: isolated copies only | azd 1.40.2, Sweden Central, `azd provision --preview --no-prompt`: original main 35.6 seconds; final migrated-model snapshot 88.1 seconds; both exit 0 | No up, deployed endpoint, grounded answer, tracing test or redeployment |
| Azure cleanup | Not applicable to preview | Unique disposable resource group absent before and after preview | No `azd down` was needed/run; no claim about pre-existing resources elsewhere |
| Dev containers / application image | Blocked | Docker daemon and cached official Node container run; Node probe reports 26.15.0 | Neither host nor container has a selected private npm route; no public fallback, image build or post-create claim; application Node 22 not validated by that probe |
| Site publishing | Configuration added, not deployed | Manual pinned workflow builds an artifact and deploys only from main | Maintainer must switch Pages source from legacy gh-pages to GitHub Actions and review environment protection |
| CodeQL | Python passes; JavaScript blocked | At implementation revision `957400de89c3fb20ed99473b3ed3d622db0517d3`, Python analysis succeeds but JavaScript/TypeScript finalisation fails with exit 32: no processable source; aggregate CodeQL success does not erase the failed language job | Logs show generated default-setup configuration and only the site HTML override being extracted, not the hidden-directory frontend; checked-in custom config use is not established; settings read returned 403, so maintainers must review source discovery/setup |
| Workshop/backend CI | Working at recorded revision | [Validate workshop run](https://github.com/microsoft/ForBeginners/actions/runs/49042168960) succeeds at `957400de89c3fb20ed99473b3ed3d622db0517d3`: docs/scripts, Python 3.11 and 3.13 dependency checks, 14 tests and Gunicorn configuration | Remote evidence is for that implementation revision; later report-only changes are not represented as a new completed run; no frontend/container/live service check |
| Full-history / changed-tree secret scan | Working for stated scope | Official Gitleaks 8.30.1 release archive checksum verified; `gitleaks git --log-opts=--all --redact=100` and `gitleaks dir . --redact=100`: zero findings, exit 0 | Scanner results do not prove that no secret exists; no real secret identified for rotation |
| Python / npm dependency audits | Python remediated; npm blocked | Baseline app/test environment had 103 advisory instances across five components; after compatible runtime updates and locally patching pip, Windows and Linux installed environments each re-audit with zero known OSV advisory instances | Counts are not distinct CVEs or proof of exploitability; local validation pip is not an app requirement; no npm audit, image/OS audit or full-repository clean claim |
| IaC security scan | Works with findings and coverage gaps | Checkov 3.4.14 baseline and final changed Bicep: each one passed, four failed, three parser gaps; 103 resources in final summary | Hardening/SLA findings are not exploit determinations; raw findings retained privately; parser gaps limit coverage |
| Frozen branches | Working: six builds and six previews | Six event/release/model snapshots: strict site build and provision preview exit 0; disposable groups absent afterward | Historical parked build requires public-CDN package assets and is blocked by private-only routing; it has no azure.yaml; no branch modified |
| Open PRs | Not run | Read-only diff inventory complete | Per-PR install, build, application and affected template checks remain outstanding |

The six root-script regressions cover preservation of the Bicep resource tail, customisation rerun behaviour, refusal to overwrite a template, failed cleanup state, ambiguous environments and upstream identity authentication. The 14 offline runtime tests cover current agent creation, File Search versus configured Azure AI Search, citations/stream shapes, conversations and rejection of classic assistant references. The inherited Search helper suite had three errors caused by unavailable tokenizer setup and broken fixture paths; its mocks/fixtures are repaired and now exercise the current embeddings client rather than the obsolete `.embed` API. These checks do not prove live service behaviour.

The [hosted follow-up validation](https://github.com/microsoft/ForBeginners/actions/runs/49043634191) succeeds at `ca101ed8843b8c6c276e3029dd258f06b2188aff`: docs/scripts pass, and Python 3.11 and 3.13 each run 14 successful runtime tests plus nine Search tests (six successful, three explicit classic live skips). [Python CodeQL](https://github.com/microsoft/ForBeginners/actions/runs/49043630278/job/150855646430) also succeeds; [JavaScript CodeQL](https://github.com/microsoft/ForBeginners/actions/runs/49043630278/job/150855646697) still reports no processable source.

A subsequent boundary regression reproduces incorrect text/vector pairing on record 2,001. The helper now slices text and source references with each embedding batch. The extended offline case spans two Markdown files and checks every output vector, text and title, including the first record of the second batch; the same nine-test suite passes after the fix. The [boundary-fix hosted run](https://github.com/microsoft/ForBeginners/actions/runs/49044281926) succeeds on `1d0c3b3404ed81768447cac750f046acbb788380` for docs/scripts and Python 3.11/3.13, including this regression. [Python CodeQL](https://github.com/microsoft/ForBeginners/actions/runs/49044278546/job/150857755214) succeeds; [JavaScript](https://github.com/microsoft/ForBeginners/actions/runs/49044278546/job/150857756087) remains unsuccessful. Subsequent report-only changes are not represented as a new completed implementation run.

### Expanded internal path and anchor coverage

Combined-head workflow run `49046974151`, at `7b023210bb7d4374c7af779250281f4fd9f1b5b2`, passes docs/scripts and Python 3.11/3.13. Each backend job runs 14 successful runtime tests and 11 Search tests (eight successful, three explicit classic live skips). This includes the follow-up that keeps chunks within source documents and replaces the blocking Search delay with an asynchronous sleep.

The 25-document follow-up initially finds 73 unique per-document rendered internal references: 70 pass, one points to an absent deployment anchor, and two point to missing files. The missing `.env` destination is an intentionally ignored local file, not a template that should be added to Git. Link instead to its configuration instructions. The template's infrastructure entry point is `infra/main.bicep`, not `infra/resources.bicep`; its hosting module, service name and port reference are corrected too.

The local development guide also uses an obsolete embeddings path and incorrectly says redeployment forces agent recreation. The current startup first resolves an existing version and creates one only when needed. The corrected guide distinguishes File Search vector stores from existing Azure AI Search indexes, avoids recommending deletion of a working agent, and warns that running `gunicorn.conf.py` can create live resources rather than merely check configuration. These statements are checked against source and the existing offline runtime coverage, not a new live deployment.

After correction, [VALIDATION_INTERNAL_LINKS.csv](VALIDATION_INTERNAL_LINKS.csv) records 76 valid internal references, including images, paths and applicable heading fragments. Filename spelling is compared with directory entries before path resolution can normalise it: the checker rejects `readme.md` although this Windows filesystem accepts it as `README.md`. Site fragments use the built MkDocs HTML; repository Markdown fragments use GitHub-style heading slugs. The final ledger includes this report's new evidence link.

### Expanded external-link coverage

The 13 December follow-up covers 25 Markdown files: root documents, all site pages, inherited template guides, the template README/next-steps page and the root script guide. Rendered Markdown contains 103 distinct HTTP(S) targets. One is a local development example and was not requested; 102 are public targets. The baseline combines 74 previously recorded HTTP checks with 28 newly checked targets, rather than claiming that every URL was freshly requested.

Two inherited CI/CD example files return HTTP404. Replace them with the current official azd GitHub Actions and Azure Pipelines guides. Three Azure role links return HTTP200 but their fragments no longer exist on the role-index page; the privileged-role reference contains the verified replacement anchors. These five link defects are fixed without changing pipeline behaviour or account permissions.

After correction, all 102 public targets have recorded HTTP200 results. Five external fragments are verified in the returned HTML. The sixth, the repository's `scripts/README.md#clean-up`, exists in this PR but not yet on main; its remote anchor depends on merging the reviewed script guide. Keep that forward reference rather than pointing learners at the old teardown instructions. Final per-URL evidence and source paths are in [VALIDATION_LINKS.csv](VALIDATION_LINKS.csv); the baseline is retained separately. This check installs no packages and creates no Azure resources.

### CodeQL configuration gate

The read-only repository-property response returned no `github-codeql-config-file` value. GitHub now documents [applying a custom configuration to default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/manage-your-configuration/edit-default-setup) using that [repository property](https://docs.github.com/en/code-security/concepts/code-scanning/repository-properties). A default-to-advanced transition is therefore not necessarily needed.

After review, a maintainer can apply the checked-in source paths through this property on this repository only, without an organisation-wide default, then rerun both languages and verify frontend file extraction. A pinned public configuration reference is `remote=microsoft/ForBeginners@ce2d973956bee93e2f11468086d505274e921ac1:.github/codeql/codeql-config.yml`, using GitHub's documented `remote=OWNER/REPOSITORY@REF:FILEPATH` format. This is a proposed maintainer action, not an applied or proven fix. No property, language selection or other setting was changed.

### Model lifecycle and migration boundaries

The verification date is 12 December 2026; the required eight-month horizon ends on 12 August 2027. The [official retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) and regional catalogue supplied published dates, rather than an assumption that an unspecified date is safe.

| Model / version | Published retirement | Decision |
|---|---|---|
| GPT-5.4-mini `2026-03-17` | 21 September 2027 | Selected chat default; beyond the horizon |
| text-embedding-3-small version `1` | 9 February 2028 | Retained embedding default with 100 dimensions matching bundled vectors |
| GPT-4o-mini `2024-07-18`, GPT-4.1 variants `2025-04-14`, GPT-4o `2024-11-20` | 14 April 2027 | Removed from active model defaults/examples because they fail the horizon |
| o3-mini / o4-mini | 19 November 2026 | Removed retired optional deployment examples |
| model-router `2025-05-19` | 27 January 2027 | Removed short-horizon optional deployment example |

Selected model versions were listed in Sweden Central, and the [agent capability table](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) supports the retained grounding tools. Neither observation proves available quota or a working deployment. Classic Agents retires on 31 March 2027, prompting the approved [current API migration](https://learn.microsoft.com/azure/foundry/agents/how-to/migrate), not just a model-pin change.

The azd parameters use GlobalStandard capacities 80 chat / 50 embeddings; raw Bicep defaults are 30 / 30. Regeneration uses 100 / 50 and enables Search, tracing and content recording; the checked-in defaults disable these options. Regeneration now preserves upstream identity authentication. The runtime needs Foundry User access, uses versioned agents and conversations/Responses, rejects classic agent IDs and starts fresh conversations for classic thread cookies. Existing agent references must be `name:version`. Classic evaluation/red-teaming material remains a marked compatibility boundary; automatic classic evaluation calls were removed. Live identity, grounding, streaming and tracing remain unverified.

### External links

The initial root/site URL pass followed redirects and returned HTTP 200 for 36 URLs, including nine proposed chapter/workshop routes. Eleven redirects were recorded. A subsequent pass over the edited root/site/deployment/data guidance checked 27 distinct Markdown URL targets, all HTTP 200. Rendered-site internal links and anchors were also checked: 124 targets, zero failures, accounting for the `/ForBeginners/` Pages base. The migration-guide pass identified and corrected one invalid evaluation URL; the final pass checked 48 distinct targets, all HTTP 200, with 33 redirects. These checks do not certify every fragment, JS-rendered page, inherited template document or subsequent target change.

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
| aitour26-demos | 1 / 18 | AI Tour demos, inferred | Strict build passes; preview passes: 39.2 seconds |
| for-release-1.0.4 | 0 / 18 | Release snapshot, inferred | Strict build passes; preview passes: 86.5 seconds |
| models-for-beginners | 0 / 13 | Companion-course variant, inferred | Strict build passes; preview passes: 23.5 seconds |
| msbuild26-hosted | 0 / 2 | Build hosted workshop, inferred | Strict build passes; preview passes: 23.5 seconds |
| msignite25-lab516 | 0 / 25 | Ignite LAB516; matching Skillable note exists | Strict build passes; preview passes: 24.0 seconds |
| msignite25-prel13 | 34 / 25 | Ignite PREL13; matching Skillable note exists | Strict build passes; preview passes: 40.2 seconds |
| parked-v1/pre-Aug-2025 | 0 / 46 | Historical snapshot, inferred | No azure.yaml; preview not applicable; markmap/CDN strict-build blocker |
| gh-pages | No common ancestor | Published site | Pages API reports built; freshness unverified |
| alert-autofix-10 | 0 / 3 | Automated-fix branch | Not run |
| copilot/fix-codeql-workflow-failure | 0 / 4 | Merged fix branch | Not run |
| fix/s360-quota-command-injection | 0 / 1 | Merged fix branch | Not re-reported |
| Dependabot aiohttp branch | 1 / 2 | PR 42 | Not applied |
| Dependabot Vite branch | 1 / 2 | PR 43 | Not applied |

Frozen-branch previews used azd 1.40.2 in Sweden Central and temporary private snapshots, not branch checkouts or edits. Each uniquely scoped resource group was verified absent before and after the preview. Six strict builds used Material 9.6.20 with zero MkDocs warnings. No application deployment or teardown was run.

The parked snapshot contains MkDocs configuration and requirements but no azd project. Its first strict build failed because the declared markmap plugin was absent. After private installation of plugin 2.5.2, source inspection confirmed that its actual markmap blocks trigger public CDN package-asset downloads. The retry was stopped before those downloads; no private route was guessed and the frozen branch was not edited.

## Findings and disposition

These are report priorities/classifications, not newly created GitHub labels. Existing relevant labels include bug, documentation, enhancement, dependencies, python and javascript; no new labels were created.

| ID | Path / area | Finding | Category | Severity | Decision / current state | Linked issue or PR |
|---|---|---|---|---|---|---|
| C1 | README | Expired date and conflicting issue policy | Content error | Medium | Fixed without claiming stability | None |
| C2 | Root/site prose | Legacy branding and typo | Content error | Low | Updated current-product references in edited guidance; inherited corpus not comprehensively rewritten | None |
| C3/C5 | README/site | Missing chapter routes; sparse/duplicate headings | Content completeness | Medium | Focused sandbox explanations and deep links added | None |
| C4 | MkDocs | Wrong canonical URL, empty feature, duplicate pin | Docs site/config | Medium | Config corrected; strict build and browser rendering/search pass | None |
| C6 | Deployment guidance | Incomplete lifecycle/cost/security notes | Content error | Medium | Canonical root and template deployment guides revised; wider inherited pages require follow-up audit | None |
| C7 | Python manifests | Different constraints per install path | Template drift | Medium | Aligned current SDK and fixed runtime pins; isolated Windows/Linux checks and audits pass | PR 42 context; 3.14.1 superseded |
| C8 | Root scripts | Wrong root path, truncated Bicep output, unsafe regeneration/cleanup failure handling | Bug | Medium | Minimal corrections and six isolated regressions; preserve upstream identity authentication | None |
| C9/S2 | CI/CodeQL | Missing root validation/site pipeline; incomplete analysis coverage | CI/validation | Medium | Pinned validation workflow passes remotely; Python CodeQL passes, JavaScript source-discovery/setup requires maintainer action | None |
| C10 | Zava | OS metadata and limited provenance explanation | Data hygiene | Low | Metadata removed; licence/trust guidance added | None |
| C11 | Upstream | Intentional drift not documented | Template drift | Medium | Baseline/customisations recorded; separately approved bounded current API migration implemented and tested offline | None |
| M1 | Models / agent API | Retired or short-horizon defaults; classic service retires before required horizon | Template drift | High | Replace active model examples and migrate current agent API; published lifecycle dates pass, live service validation pending | None; user-approved scope expansion |
| M2 | Search / embedding helpers and tests | Obsolete client API, incorrect batch/document boundaries and blocking Search delay | Bug / template drift | Medium | Current async embeddings API, deployment name, aligned batch/document slices and asynchronous delay; no implicit downloads; repaired offline coverage including 2,001 records and two source files; CI step | None; directly coupled migration follow-up |
| L1 | Inherited next-steps / Azure account guides | Two pipeline examples return HTTP404; three role-reference fragments are absent | Broken link | Low | Fix five destinations using verified official azd and privileged-role references | None; content-validation follow-up |
| L2 | Inherited local-development / feature / next-steps guides | Three internal destinations fail; data paths and forced agent-recreation guidance disagree with source | Content error | Medium | Fix links and paths, clarify live initialisation and version/index reuse, and record exact-case internal-link evidence | None; content-validation follow-up |
| S1 | Dependencies | Existing alert backlog | Security maintenance | High, inherited ratings | Site closure and Windows/Linux app/test audits rechecked with zero known OSV advisory instances after compatible updates; npm still blocked | PR 42 superseded pin; PR 43 untested |

No finding has yet been confirmed to require an upstream issue. Do not file speculative reports against the upstream starter or companion course.

## Public-safe security summary

A bounded read-only security review established no new high-confidence exploitable application vulnerability. This is not equivalent to a full security assessment or a clean scan.

The additional migration review likewise reported no new high-confidence exploitable vulnerability:

| # | Severity | File | Lines | Vulnerability | Confidence |
|---|----------|------|-------|---------------|------------|
| None | N/A | N/A | N/A | No new high-confidence exploitable finding in the bounded migration review | N/A |

| ID | Area | Finding | Severity | CVE or CWE | Mitigation | Disclosure route |
|---|---|---|---|---|---|---|
| S1 | Dependencies | 109 open Dependabot alert instances: 36 high, 49 medium, 24 low; not necessarily distinct vulnerabilities | High, upstream ratings | CWE-1395; individual CVEs not independently assessed | Review private queue, prioritise reachability, validate updates | Maintainer security queue; MSRC if an exploitable product issue is established |
| S2 | CodeQL | JavaScript finalisation fails with no processable source; Python analysis succeeds at recorded implementation revision | Validation gap | N/A | Maintainer must fix source discovery/setup and verify both languages; aggregate success is insufficient | Maintainer workflow/setup review |

Dependabot alerts/security updates, CodeQL default setup, secret scanning and push protection are enabled. Default Actions token permissions are read-only. Alert metadata showed zero open/ten fixed CodeQL alerts and no secret alerts returned; none of those counts establishes successful full coverage. Private vulnerability reporting and AI secret detection are disabled optional settings, not proven vulnerabilities.

Ignore rules now cover `.azure/`, `.env*` with explicit sample exceptions and publishing profiles. No secrets or exploitable details are included here. Gitleaks scanned reachable history and the changed worktree with no findings; no real secret was identified for rotation and no advisory was created.

The documented-site dependency closure now has zero known OSV advisory instances after six were remediated. Updated Windows/Linux app/test environments also report zero after compatible aiohttp, Starlette/FastAPI, OpenTelemetry and setuptools updates and a local validation-pip update. Dependency advisory counts are not new exploitable-code findings, nor a claim that the entire repository is vulnerability-free. Checkov found four baseline hardening/SLA failures and three parser gaps; those require contextual maintainer review, not an automatic production-readiness claim.

A separate private remediation ledger records the 53 distinct baseline application/test advisories, their CVE aliases, affected and fixed versions, validated installed versions and severity from the GitHub Advisory Database. Raw advisory records are not included in this public report; remaining repository alert counts still refer to default-branch state, not an automatically cleared backlog.

Follow [SECURITY.md](SECURITY.md) and [MSRC](https://msrc.microsoft.com/create-report) for private disclosure.

## Azure cost and cleanup record

No application deployment or chargeable resource creation was attempted. The isolated main preview, final migrated-model preview (88.1 seconds) and six frozen-branch previews succeeded; each uniquely named disposable resource group was verified absent before and afterward. Region: Sweden Central; azd: 1.40.2. No live endpoint, agent response, monitoring, redeployment or teardown duration exists to report.

The next Azure stage must use only the approved identity and newly dedicated disposable scope, preview before up, record each step's duration, then run `azd down --force --purge` and verify no resources remain in that scope. Do not publish identifying account or environment details.

## Remaining maintainer actions

Keep the separate maintainer action list outside this public report. The requested PR is published. No merge, close, reject, comment, issue/advisory or settings mutation was performed.

Before calling the eight-phase task complete: establish a private npm route for frontend/container checks and npm audit; complete live validation of the implemented model/SDK migration and per-PR checks; complete an approved end-to-end deployment/verification/redeployment/cleanup; restore successful JavaScript CodeQL coverage and review Pages settings. Keep the published PR's limitations explicit and create only approved issues/advisories; no Agent assessment block is generated.
