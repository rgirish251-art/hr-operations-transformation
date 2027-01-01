# HR Operations Transformation | Service Desk & Workflow Redesign

**Girish Ramachandran | Operations Strategy · Process Excellence · Program Management · AI-Assisted Business Analytics**

> Independent portfolio demonstration of HR service-delivery design. I developed the business-side approach to process mapping, workflow design, operational governance and KPI definition in an earlier case exercise. For this standalone demonstration, I use newly generated synthetic tickets and generic service categories. No organisation's actual data, policies, assignment materials or internal systems are reproduced. All workflows are proposed, not deployed.

## Executive summary

A service desk can appear busy and still deliver poorly. Raw ticket volume tells us where demand sits; it does not tell us where requests spend time, where decisions are blocked, or who owns the next action.

My approach was to diagnose the current state before designing the future state: separate intake, analyst processing, requester clarification and approval delays; make the owner and SLA clock explicit at every stage; standardise work without removing essential HR controls; and give management a scorecard that supports both daily recovery decisions and longer-term improvement.

This independent demonstration models **3,600 HR service requests over 12 months**. Workforce changes represent only **20.83% of intake but 52.44% of summed resolved-ticket lead time**. In this simulated scenario, approval delays are the largest individual component of that service's turnaround time. This points to redesigning approvals and handoffs before automatically adding analyst capacity.

**Deliverables:** current-state diagnostic, target-state Jira-style workflow, intake and permission model, service-level and quality framework, automation backlog, Risk and Control Self-Assessment (RCSA), management information dashboard and rollout/UAT plan.

## 1. Current-state diagnosis

The synthetic scenario represents a shared HR service desk supporting employee records, policy and benefits queries, and workforce changes. Assume a legacy process with loosely structured submissions, team-level queues, clarification loops and approval decisions that are not consistently visible. These are scenario assumptions, not findings about a real employer.

### Baseline pipeline analysis

| Service category | Received | % of intake | Resolved | Mean lead time (days) | Median (days) | P90 (days) | Std. dev. (days) | % of summed resolved lead time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Employee records | 1,500 | 41.67% | 1,496 | 0.92 | 0.75 | 1.79 | 0.63 | 19.52% |
| Policy and benefits | 1,350 | 37.50% | 1,344 | 1.46 | 1.22 | 2.79 | 0.95 | 28.03% |
| Workforce changes | 750 | 20.83% | 738 | 4.98 | 4.55 | 8.59 | 2.76 | 52.44% |
| **Total** | **3,600** | **100%** | **3,578** | **1.96** | | | | **100%** |

![Synthetic baseline: volume share and lead-time composition](baseline-diagnostics.png)

*Lead time is elapsed calendar time from submission to resolution. The sum of lead times includes waits and concurrent tickets; it is neither labour effort nor an estimate of financial savings. Percentages can differ from 100% by rounding. Closed-ticket averages exclude open requests and are therefore subject to right-censoring.*

### What the analysis tells me

- Prioritising by volume alone would focus on employee records. Prioritising by delay burden directs attention to workforce changes instead.
- The average 4.98-day workforce-change cycle comprises approximately 0.76 days in queue, 1.26 days of analyst work, 0.85 days waiting for requester input, and 2.11 days waiting for approval (42% of the cycle). Approval responsibility and elapsed-time visibility are therefore the first design priorities in this scenario.
- The 8.59-day P90 for workforce changes warns that the mean alone obscures long-tail delays. Segment by priority, category, owner and age before committing a capacity or automation decision.
- These outcomes reflect intentionally different simulated processing distributions. They illustrate a diagnostic method; they do not establish causation or validate any employer's performance.

| Current-state exposure | Proposed design response |
|---|---|
| Incomplete requests and offline clarification | Structured forms, conditional evidence, in-ticket clarification |
| Unclear ownership between shared queues and individuals | Skill-based routing, named analyst acceptance and ETA |
| Untracked approvals and cross-team handoffs | Dedicated approval state, linked child tasks and accountable approver |
| Inconsistent reasons and requester communication | Controlled decision codes, response templates, auditable history |
| HOL (head-of-line) delay / high variability | Priority and ageing rules, escalation to accountable owner |
| Sensitive HR information visible to the wrong audience | Least-privilege access, separate internal notes and requester-facing responses |

## 2. Future-state workflow and service design

Rather than build a different lifecycle for every service, use one configurable Jira-style workflow with service and intent as fields, conditional validation, role-gated transitions and explicit dependency states. Special HR approvals remain separate from analyst processing.

![Proposed future-state service desk workflow](workflow-design.png)

| Status | Entry or transition rule | Accountable role |
|---|---|---|
| Submitted | Required field and evidence checks pass | Requester |
| Queued | Route by service, permissions, skill and severity | Routing system / queue lead |
| In review | Analyst accepts ownership and records ETA | Assigned analyst |
| Waiting for requester | Record a specific missing item, notify requester; return to same ticket when supplied | Analyst / requester |
| Awaiting approval | Review complete; route only to an eligible independent approver | Approver; analyst remains case owner |
| Resolved | Document decision, approved or rejected outcome, reason code and standard response | Analyst / authorised approver |
| Closed | Close after defined confirmation window; controlled reopening links to original history | Workflow system / team lead |

For a request that creates another service dependency, generate a linked task with its own accountable owner and SLA. The parent request must expose dependency status. Prevent duplicate tasks through a unique parent/event key, not manual memory.

### Intake form / issue layout

| Field | Requirement and validation |
|---|---|
| Request summary and detail | Required; validation on submission |
| Service category and intent | Controlled dropdowns; drive routing, not separate uncontrolled workflows |
| Requester / affected employee | Authenticated identity; visibility restricted to authorised parties |
| Priority | Severity and business-impact guidance; overrides need justification |
| Supporting evidence | Required only for configured intents; access-controlled |
| Assignment and ETA | Set when analyst accepts; changes recorded |
| Approval owner and decision | Conditional on policy; decision, actor and timestamp required |
| Resolution code / exception reason | Required to resolve; free text only for genuine exceptions |
| Internal notes vs requester messages | Separate access and notification rules |
| Parent / child reference | Mandatory for downstream dependencies |

### Roles, permissions and accountability

| Role | Owns | Restriction |
|---|---|---|
| Requester | Submit, clarify, view permitted status | Cannot approve own case or access internal notes |
| Analyst | Triage, process, request evidence, communicate, resolve eligible requests | Cannot override independent approval |
| Independent approver | Document authorised decision and reason | Cannot silently delegate or backdate approval |
| Team lead | Balance queue, monitor ageing, manage escalation | Overrides require recorded justification |
| QA / audit reviewer | Sample decisions and verify evidence | Independent of delivery; read access scoped to policy |
| Operations manager | Own scorecard, controls, capacity and action reviews | Escalated access only when necessary |
| Automation account | Routing, timer, notifications, approved transitions | No discretionary HR decision authority |

## 3. KPI and SLA architecture

The design separates response speed, processing performance, end-to-end experience and quality. An SLA pause is not an excuse to hide customer waiting time.

Illustrative severity thresholds (calendar hours, not contracted service standards):

| Priority | Pickup target | Net resolution target |
|---|---:|---:|
| P1: urgent / time-critical | 4 h | 24 h |
| P2: standard | 12 h | 72 h |
| P3: lower urgency | 24 h | 120 h |

The pickup clock starts at validated submission and stops at assignment acceptance. The resolution clock starts at acceptance, pauses only for documented requester clarification, resumes on response, and stops at resolution. Approval waiting remains on the resolution clock. Retain a separate gross elapsed clock from submission throughout. In a deployment, agree holidays, working-hour calendars and severity rules with the service owner before setting targets.

### Management scorecard (synthetic cohort)

All figures below are calculated from the supplied generated ticket dataset as of 1 January 2027.

| KPI | Definition | Simulated baseline | Proposed pilot target |
|---|---|---:|---:|
| Pickup SLA | Timely pickup / eligible submitted requests (picked or deadline elapsed) | 2,820 / 3,592 = 78.51% | ≥95% |
| Net resolution SLA | Resolved within net target / all resolved | 3,269 / 3,578 = 91.36% | ≥95% |
| Open SLA overdue | Open requests past the applicable current pickup or net resolution clock / open requests | 3 / 22 = 13.64% | <5% |
| Gross turnaround | Mean submission-to-resolution calendar days, resolved only | 1.96 days | Improve by category |
| Approval delay, workforce changes | Mean approval wait per resolved workforce-change request, including zero wait | 2.11 days | Pilot a 25% reduction |
| First-pass quality | Audited cases without defect / audited cases | Not simulated | Establish baseline first |
| Requester satisfaction (CSAT) | Mean submitted post-resolution survey rating; disclose response rate | Not simulated | Establish baseline first |

A reduction in approval time is a testable target, not a claimed business result. Under a simplified all-else-equal sensitivity, a 25% cut to the 2.11-day average approval component would remove about 0.53 calendar days from the mean workforce-change cycle (4.98 to approximately 4.46 days). Validate the effect through a measured pilot, not by treating this arithmetic as a forecast.

### Individual performance

Measure complexity-weighted completed work per available analyst day, independently audited accuracy and consistency across weeks. Establish the weights through a time study and sampled complexity rather than assigning identical credit per ticket. Monitor utilisation with agreed exclusions for training, leave and meetings. Do not let an individual speed target motivate premature closure, unnecessary SLA pauses or poor decision quality.

## 4. Management information dashboard

![Synthetic management scorecard](operations-dashboard.png)

The 12-month intake cohort reconciles: 3,600 received = 3,578 resolved + 22 open. Open stages reconcile to 9 queued + 5 in review + 4 waiting for requester + 4 awaiting approval = 22. The eight not yet picked up and not yet due are excluded from the pickup SLA denominator, rather than treated as failures. Three tickets are overdue on their current operational clock; the dashboard exposes the escalation queue.

A production MI dashboard would add filters for service, priority, owner, queue, reporting period and geography; drill-through to approval age and ticket history; quality and CSAT reporting once reliable source data exists; and separate received-cohort and closure-period views. Define denominators in a KPI dictionary so managers do not mistake annual intake, daily backlog and monthly closures for equivalent populations.

## 5. Automation backlog and acceptance criteria

| Automation / trigger | Proposed action | Verification / guardrail |
|---|---|---|
| Valid intake | Route to permitted queue; acknowledge | Unroutable case enters monitored exception queue |
| Analyst acceptance | Record owner, start clock, notify ETA | One owner; timestamp and audit event retained |
| Requester clarification | Notify, pause net cycle, resume on response | Gross elapsed clock never stops |
| Approval requested | Assign eligible approver and deadline | No self-approval; approval remains on net SLA |
| SLA warning / breach | Notify owner, then escalate per severity | Deduplicate repeated reminders; track delivery |
| Downstream service needed | Create and link child task | Idempotent event key, parent visibility, separate SLA |
| Resolution event | Send approved response, record reason and close after window | Sensitive content hidden; reopening retains traceability |
| Dashboard refresh | Reconcile ticket event counts and report data freshness | Alert on missing/duplicate events or delayed refresh |

The objective is to automate coordination and controls, not to automate discretionary employee decisions. Human approval, access checks and a manual fallback remain mandatory.

## 6. Risk and Control Self-Assessment (RCSA)

| Risk | Inherent impact | Proposed control type / response | Key risk indicator | Owner |
|---|---|---|---|---|
| Incomplete or wrongly routed request | Medium | Preventive: structured intake, routing validation | Clarification / routing exception rate | Service lead |
| Unauthorised approval | High | Preventive: role gate, no self-approval; detective: audit history | Unauthorised attempts; approved cases missing audit event | HR approval owner |
| Confidential information exposure | High | Preventive: least privilege, segregated notes; detective: access review | Confirmed access incidents | HR data steward |
| Untracked handoff | High | Preventive: linked tasks; detective: orphan checks | Missing links / overdue dependencies | Systems owner |
| SLA breach or hidden waiting | High | Detective: dual clocks & age monitor; corrective: escalation | Overdue open requests, approval age, pause rate | Team lead |
| Incorrect decision / rework | High | Detective: risk-based independent QA; corrective: root-cause action | Defect and reopening rates | QA lead |
| Automation failure | Medium | Detective: event reconciliation; corrective: fallback queue | Failed or duplicate automation events | Systems owner |
| Resource imbalance | Medium | Detective: queue capacity review; corrective: workload rebalance | Ageing by service, variance in weighted output | Operations manager |

Assess control design before deployment, then test operating effectiveness and record residual risk only after evidence. A proposed control does not automatically establish low residual risk.

## 7. Implementation and measurement plan

| Phase | Workstream | Exit evidence |
|---|---|---|
| Discover / baseline | Process walkthroughs, stakeholder interviews, state/time definitions, capacity and risk assessment | Agreed current map, KPI dictionary, assumptions register |
| Configure | Jira workflow, issue forms, role permissions, automation specification, dashboard requirements | Reviewed business requirements; configured sandbox |
| Test | UAT with analysts, requesters, approvers and QA; security and reconciliation checks | Signed acceptance against test scenarios; defects triaged |
| Pilot | One service queue first; train users; baseline versus pilot scorecard | Verified SLA, lead time and quality; unresolved risks logged |
| Scale | Phased rollout; Confluence SOPs, training and ownership | Sustained controls, adoption and service metrics |
| Govern | Daily queue review, weekly risk and capacity review, monthly performance review, periodic RCSA | Action owners, due dates, control evidence and confirmed benefits |

### Critical UAT scenarios

- Incomplete intake cannot enter the queue until required information is supplied.
- A requester cannot approve their own workforce change or read internal comments.
- Approval wait is not excluded from the net SLA; requester clarification is excluded only within its recorded interval.
- An urgent overdue ticket is surfaced once per escalation step; reassignment preserves elapsed time.
- A downstream task is created once, even if the triggering event is replayed.
- Rejection records a decision reason and requester-safe response; reopen retains original history.
- Dashboard counts reconcile to tickets, eligible denominators are correct, and open cases are never counted as resolved.
- Failed automation routes to a monitored manual fallback; releases require access and quality checks.

## 8. Data, reproducibility and AI-assisted problem solving

[synthetic-tickets.csv](synthetic-tickets.csv) contains 3,600 fictional ticket records with a unique synthetic ID, service, severity, observed timestamps at cutoff, status, clock targets and numeric duration fields for resolved cases. No employee names, real IDs, proprietary rules or live system data are present. Open tickets have no fabricated resolution timestamp. The dataset is a single intake cohort with independent simulated phase durations; it is not a queueing model, staffing simulation or actual measurement. Approvals and clarification likelihoods are assumptions, not learned parameters.

[generate_case.py](generate_case.py) generates the synthetic data, metrics and charts from a fixed random seed. [metrics.json](metrics.json) records the summary values. To reproduce the demonstration in a Python environment with Matplotlib installed, run `python generate_case.py`. No Python is needed to inspect the CSV in Excel or read the case study.

My contribution in the underlying exercise was business problem framing, workflow and transition logic, issue/permission architecture, SLA and KPI reasoning, process-control design, automation requirements and management reporting. I used AI as a thought partner. For the independent portfolio version, the assistant generated the fictional dataset, implemented the calculation and visualization code, and checked the numerical reconciliation. This is evidence of business-side transformation and AI-assisted analysis, not a claim that I configured a production Jira instance, wrote this Python code unaided or delivered the proposed savings.

The next step in a real implementation would be to validate the baseline against authorised event logs, run a measured pilot, and quantify impact on service, workload and quality. No production outcome is claimed.
