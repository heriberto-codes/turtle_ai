const skillGroups = [
  [
    "foundation",
    "Set up your project",
    "Foundation",
    "Establish repository rules, architecture, and navigation."
  ],
  [
    "discovery",
    "Define the work",
    "Discovery",
    "Explore ideas, clarify requirements, and organize work."
  ],
  [
    "design",
    "Design the experience",
    "Design",
    "Review visual choices before implementation planning."
  ],
  [
    "planning",
    "Make a plan",
    "Planning",
    "Turn one selected feature into small, ordered steps."
  ],
  [
    "engineering",
    "Build one step",
    "Engineering",
    "Implement, verify, understand, and test the active step."
  ],
  [
    "review",
    "Review completed work",
    "Hardening",
    "Inspect security and performance risks before finalization."
  ],
  [
    "finalization",
    "Finish and share",
    "Finalization",
    "Record completion, then stage, commit, and publish separately."
  ]
];
const skillData = [
  {
    "name": "turtle-agents",
    "short": "agents",
    "group": "foundation",
    "summary": "Establish repository rules.",
    "outputs": "AGENTS.md with concise repository conventions and safety rules.",
    "next": "Use architecture next, then repo-map. Refresh the Codex chat after changing AGENTS.md.",
    "nextName": "turtle-architecture",
    "use": "Create or refresh repository instructions without replacing valid project rules.",
    "prompt": "$turtle-agents",
    "description": "Use this when creating, migrating, or updating AGENTS.md to define repository rules, coding conventions, and safety constraints. Typically used at project setup or when conventions are unclear or outdated. Do not use for planning, implementation, debugging, or testing."
  },
  {
    "name": "turtle-architecture",
    "short": "architecture",
    "group": "foundation",
    "summary": "Describe how the system fits together.",
    "outputs": "architecture.md grounded in the repository’s components, boundaries, and flows.",
    "next": "Use repo-map to document navigation through the repository.",
    "nextName": "turtle-repo-map",
    "use": "Create or refresh the system blueprint when the project structure changes.",
    "prompt": "$turtle-architecture",
    "description": "Use this when creating or updating architecture.md to define the system blueprint, including components, data flow, and architectural constraints. Typically used during initial project setup or when the system structure has changed significantly. Do not use for feature planning, implementation, debugging, or testing."
  },
  {
    "name": "turtle-repo-map",
    "short": "repo-map",
    "group": "foundation",
    "summary": "Map the repository.",
    "outputs": "repo_map.md with key paths, entry points, and protected locations.",
    "next": "Choose a discovery or feature workflow once the foundation reflects the project.",
    "nextName": "turtle-clarify",
    "use": "Create or refresh the navigation map for the current repository.",
    "prompt": "$turtle-repo-map",
    "description": "Use this when creating or updating repo_map.md to provide a high-level navigation map of the repository, including key directories, modules, entry points, and protected paths. Typically used when onboarding, analyzing a new codebase, or when repository structure has changed. Do not use for planning, implementation, debugging, or testing."
  },
  {
    "name": "turtle-ideate",
    "short": "ideate",
    "group": "discovery",
    "summary": "Explore grounded ideas.",
    "outputs": "A concise list of feature, architecture, and client improvement ideas.",
    "next": "Choose one idea. Clarify unclear requirements before creating its backlog item.",
    "nextName": "turtle-clarify",
    "use": "Generate improvement ideas from repository evidence, before choosing work to implement.",
    "prompt": "$turtle-ideate",
    "description": "Use this when generating grounded feature ideas and improvements based on the current repository. Typically used at the start of the discovery phase or when identifying gaps in UX, architecture, testing, or developer experience. Do not use for planning, implementation, debugging, or backlog structuring."
  },
  {
    "name": "turtle-clarify",
    "short": "clarify",
    "group": "discovery",
    "summary": "Turn one idea into clear requirements.",
    "outputs": "A feature brief under docs/briefs/ with draft or explicitly approved status. Confirmed terms and qualifying architectural decisions are recorded when needed.",
    "next": "Approve the consolidated brief explicitly. Then invoke backlog separately. A ready, linked backlog item may proceed to planning only after applicable design gates.",
    "nextName": "turtle-backlog",
    "use": "Use when one selected feature or requirement is unclear. Turtle asks one focused question at a time and preserves your decisions.",
    "prompt": "$turtle-clarify define a contact form for this project",
    "description": "Clarify one selected feature idea or existing requirement through repository-grounded questions and an explicitly approved feature brief. Use before backlog structuring or planning when requirements are unclear; do not use to generate ideas, design mockups, or implement code."
  },
  {
    "name": "turtle-ci-cd",
    "short": "ci-cd",
    "group": "discovery",
    "summary": "Define CI/CD setup requirements.",
    "outputs": "One requirements brief recording the selected setup, confirmed choices, evidence limits, and prerequisites.",
    "next": "Approve the consolidated setup requirements, then invoke backlog separately. No pipelines or deployments are configured here.",
    "nextName": "turtle-backlog",
    "use": "Assess one project’s CI/CD setup and confirm platform, hosting, and release requirements before planning.",
    "prompt": "$turtle-ci-cd assess CI/CD setup for this repository",
    "description": "Assess one project's CI/CD setup and guide platform, hosting, and release choices into an explicitly approved requirements brief before backlog and planning. Does not configure pipelines or operate deployments."
  },
  {
    "name": "turtle-backlog",
    "short": "backlog",
    "group": "discovery",
    "summary": "Organize candidate work.",
    "outputs": "New or reused feature items in docs/backlog.md, preserving existing status, brief links, and ticket associations.",
    "next": "Use design-next for meaningful interface decisions; use plan when the selected feature is ready and design gates are satisfied.",
    "nextName": "turtle-plan",
    "use": "Turn ideas, an approved requirements brief, or an approved design into a structured backlog.",
    "prompt": "$turtle-backlog",
    "description": "Use this when converting IDEATE output, an approved Turtle requirements brief, or an explicitly approved Turtle design into a structured backlog, or when updating docs/backlog.md with new items. Do not use for planning, implementation, debugging, or testing."
  },
  {
    "name": "turtle-tickets",
    "short": "tickets",
    "group": "discovery",
    "summary": "Link a backlog item to GitHub.",
    "outputs": "One created or reused GitHub Issue and its verified Feature/Ticket association on the selected backlog item.",
    "next": "Optional: proceed to planning once requirements and applicable design gates are satisfied. Issue state does not complete the feature.",
    "nextName": "turtle-plan",
    "use": "Create or reuse an Issue for one selected backlog item. Preview is read-only; ticketing is optional.",
    "prompt": "$turtle-tickets",
    "description": "Create or reuse one GitHub Issue for a selected Turtle backlog item and save its verified association. Support read-only preview. Do not update existing Issues, manage Projects, synchronize content, or change completion state."
  },
  {
    "name": "turtle-analyze",
    "short": "analyze",
    "group": "discovery",
    "summary": "Understand an unfamiliar repository.",
    "outputs": "Repository analysis in chat; docs/analysis/repo_analysis.md only when persistence is useful.",
    "next": "Use the findings to choose the next appropriate discovery or feature task. This does not implement a feature.",
    "nextName": "turtle-clarify",
    "use": "Build or refresh understanding of architecture, modules, data flow, and testing patterns.",
    "prompt": "$turtle-analyze",
    "description": "Use this when analyzing a repository to build or refresh understanding of its architecture, modules, data flow, and testing patterns. Typically used when starting in a new repo, entering unfamiliar areas, or when repository context is incomplete or outdated. Do not use for feature planning, implementation, debugging, or routine small changes."
  },
  {
    "name": "turtle-design-next",
    "short": "design-next",
    "group": "design",
    "summary": "Advance design one transition.",
    "outputs": "The controller-owned workflow-state.md and the artifacts belonging to the current design stage.",
    "next": "Supply the requested section choice or approval, then invoke design-next for the next transition. It stops after planning, before implementation.",
    "nextName": "turtle-design-next",
    "use": "Guide an activated design workflow through audit, section decisions, assembly, approval, backlog, and planning, one transition at a time.",
    "prompt": "$turtle-design-next",
    "description": "Use this to advance an activated Turtle design workflow by exactly one safe, state-aware transition. It discovers or resumes a design workspace, routes work through the design specialists, backlog, and planning, and stops before production implementation."
  },
  {
    "name": "turtle-design-audit",
    "short": "design-audit",
    "group": "design",
    "summary": "Inspect the current experience.",
    "outputs": "docs/design/<feature_slug>/audit.md with evidence, priorities, reusable elements, and proposed design sections.",
    "next": "With a controller, confirm the section list through design-next. Without one, continue to mockup after the audit.",
    "nextName": "turtle-design-mockup",
    "use": "Assess an existing interface or source evidence before producing visual alternatives.",
    "prompt": "$turtle-design-audit",
    "description": "Use this to inspect an existing user interface, frontend implementation, or design system and create an evidence-based design audit before mockup work. Do not use it to generate mockups, approve a direction, or modify production code."
  },
  {
    "name": "turtle-design-mockup",
    "short": "design-mockup",
    "group": "design",
    "summary": "Explore editable visual directions.",
    "outputs": "Isolated HTML/CSS under the design workspace’s mockups/ and an implementation-oriented design-spec.md.",
    "next": "With a controller, select, combine, or revise the active section through design-next. Standalone mockups proceed to a design checkpoint.",
    "nextName": "turtle-design-next",
    "use": "Create or revise mockups after an audit. Production code and approval artifacts stay outside this skill’s scope.",
    "prompt": "$turtle-design-mockup",
    "description": "Use this after a Turtle design audit to create or revise isolated, editable visual mockups and an implementation-oriented design specification. Do not use it to modify production code or approve a design for planning."
  },
  {
    "name": "turtle-design-checkpoint",
    "short": "design-checkpoint",
    "group": "design",
    "summary": "Review and approve a complete design.",
    "outputs": "checkpoint.md with decisions and feedback; approved-design.md only after explicit approval of the named complete design.",
    "next": "Use design-next when controller state exists. Otherwise, plan the approved feature subject to requirements and backlog gates.",
    "nextName": "turtle-design-next",
    "use": "Review one decision at a time after mockups exist. In a controlled workflow, all sections and assembly must be complete.",
    "prompt": "$turtle-design-checkpoint",
    "description": "Use this after Turtle mockups exist to review one design decision at a time, capture user feedback, and explicitly approve one direction for planning. Do not use it to create mockups, implement code, or approve without user confirmation."
  },
  {
    "name": "turtle-plan",
    "short": "plan",
    "group": "planning",
    "summary": "Break one feature into small steps.",
    "outputs": "docs/plans/<feature_slug>_plan.md with atomic unchecked steps, assumptions, risks, and a testing strategy.",
    "next": "Begin implementation only with an explicit engineer-execute invocation. The first unchecked plan step becomes active.",
    "nextName": "turtle-engineer-execute",
    "use": "Plan one selected backlog item, or the first unchecked item, using approved requirements and design when associated.",
    "prompt": "$turtle-plan",
    "description": "Use this to generate a concise, repo-aligned implementation plan for a selected backlog item, or the next unchecked backlog item when none is provided. Produces atomic, checkbox-based steps scoped to the current feature. Do NOT write code or modify backlog state."
  },
  {
    "name": "turtle-engineer-execute",
    "short": "engineer-execute",
    "group": "engineering",
    "summary": "Implement the active plan step.",
    "outputs": "A bounded implementation or evidence that the first unchecked step is already satisfied, plus changed files and assumptions.",
    "next": "Invoke engineer-verify next. Keep the active step unchecked; review, comprehension, tests, and step completion remain separate.",
    "nextName": "turtle-engineer-verify",
    "use": "Implement exactly the first unchecked step, or apply the minimal repair routed back from verification. Requires an active plan and explicit implementation authorization.",
    "prompt": "$turtle-engineer-execute",
    "description": "Use this to implement exactly the first unchecked step in the active plan file, or apply minimal fixes after VERIFY fails. Do not skip steps, expand scope, modify plan state, update backlog status, test, review, or perform multi-step changes."
  },
  {
    "name": "turtle-engineer-verify",
    "short": "engineer-verify",
    "group": "engineering",
    "summary": "Review correctness and scope.",
    "outputs": "A review with findings, required fixes, risk summary, and a clear PASS or FAIL verdict.",
    "next": "PASS leads to engineer-checkpoint. FAIL requires a scoped repair and fresh verification.",
    "nextName": "turtle-engineer-checkpoint",
    "use": "Review the active plan step immediately after execution, including existing evidence for an already-satisfied step.",
    "prompt": "$turtle-engineer-verify",
    "description": "Use this to review the latest implementation for the current plan step and determine PASS or FAIL based on correctness, scope, risks, and alignment with the plan. Do not implement fixes or expand scope."
  },
  {
    "name": "turtle-engineer-checkpoint",
    "short": "engineer-checkpoint",
    "group": "engineering",
    "summary": "Confirm engineer understanding.",
    "outputs": "A bounded interview and final PASS or FAIL, with question outcomes and learning feedback.",
    "next": "Proceed to engineer-test only after PASS. A failed recovery requires revisiting the implementation and a fresh checkpoint.",
    "nextName": "turtle-engineer-test",
    "use": "Run after VERIFY passes. Answer one question at a time, including mandatory review of the implementation’s code.",
    "prompt": "$turtle-engineer-checkpoint",
    "description": "Use this after VERIFY passes to confirm the engineer understands the current plan step through a bounded, one-question-at-a-time checkpoint with multiple-choice recovery. Do not use for planning, implementation, debugging, or testing."
  },
  {
    "name": "turtle-engineer-test",
    "short": "engineer-test",
    "group": "engineering",
    "summary": "Validate intended behavior.",
    "outputs": "Mode A: requirement-grounded coverage decisions and validation evidence. Mode B: only the tests selected by mode A.",
    "next": "Complete TEST only with sufficient coverage, passing applicable checks, and no unresolved blockers. Route failures through debug; use plan-step-update only after every gate passes.",
    "nextName": "turtle-engineer-plan-step-update",
    "use": "After the engineer checkpoint, determine the minimal coverage, reuse existing tests, and implement agreed tests only when needed.",
    "prompt": "$turtle-engineer-test mode A",
    "description": "Use this to determine and implement the minimal, correct set of tests for the current active plan step, ensuring behavior validation without modifying feature logic or expanding scope."
  },
  {
    "name": "turtle-engineer-debug",
    "short": "engineer-debug",
    "group": "engineering",
    "summary": "Diagnose a failed gate.",
    "outputs": "A diagnosis, minimal fix scope, and routing to EXECUTE for code repairs or TEST for test repairs.",
    "next": "Apply the scoped repair through its owning phase. Code repairs repeat verification, comprehension, and testing; unclear requirements return to their owner.",
    "nextName": "turtle-engineer-execute",
    "use": "Investigate failures from verification, testing, the engineer checkpoint, or runtime validation. This skill diagnoses; it does not apply the fix.",
    "prompt": "$turtle-engineer-debug",
    "description": "Use this when diagnosing failures detected in VERIFY, TEST, ENGINEER CHECKPOINT, or runtime validation, and determining the minimal safe fix and correct routing (EXECUTE or TEST). Do not use for planning, feature implementation, or routine changes."
  },
  {
    "name": "turtle-engineer-plan-step-update",
    "short": "engineer-plan-step-update",
    "group": "engineering",
    "summary": "Complete a fully validated step.",
    "outputs": "Only the current plan step changes from unchecked to checked after all required evidence passes.",
    "next": "Repeat the implementation loop for the next unchecked step. When none remain, proceed to applicable completion reviews and finalization.",
    "nextName": "turtle-engineer-backlog-update",
    "use": "Use only after EXECUTE, VERIFY PASS, ENGINEER CHECKPOINT PASS, and completed TEST with passing applicable validation, plus DEBUG if needed.",
    "prompt": "$turtle-engineer-plan-step-update",
    "description": "Use this to safely mark the current plan step as complete only after the full loop (EXECUTE → VERIFY → ENGINEER CHECKPOINT → TEST → DEBUG if needed) has passed, ensuring strict state integrity. Do not use for planning, implementation, debugging, or partial progress."
  },
  {
    "name": "turtle-engineer-security",
    "short": "engineer-security",
    "group": "review",
    "summary": "Review security risks.",
    "outputs": "Concrete findings with severity, locations, recommendations, missing safeguards, and safe patterns.",
    "next": "Resolve required issues through the appropriate implementation gates before finalization. The review does not apply code changes.",
    "nextName": "turtle-engineer-backlog-update",
    "use": "Review completed, verified work for authentication, authorization, data handling, and API boundary risks.",
    "prompt": "$turtle-engineer-security",
    "description": "Use this when reviewing a completed feature for security risks across authentication, authorization, data handling, and API boundaries. Typically run after implementation and verification, before finalization. Do not use for planning, implementation, debugging, or testing."
  },
  {
    "name": "turtle-engineer-performance",
    "short": "engineer-performance",
    "group": "review",
    "summary": "Review performance risks.",
    "outputs": "Concrete performance risks, impact, locations, recommendations, and no-action notes.",
    "next": "Resolve required issues through the appropriate implementation gates before finalization. The review does not optimize code.",
    "nextName": "turtle-engineer-backlog-update",
    "use": "Review completed, verified work for API, database, and frontend performance risks.",
    "prompt": "$turtle-engineer-performance",
    "description": "Use this when reviewing a completed feature for performance risks across API, database, and frontend paths. Typically run after implementation and verification, before finalization. Do not use for planning, implementation, debugging, or testing."
  },
  {
    "name": "turtle-engineer-backlog-update",
    "short": "engineer-backlog-update",
    "group": "finalization",
    "summary": "Mark one completed feature.",
    "outputs": "Exactly one matching backlog item changes from unchecked to checked.",
    "next": "Use engineer-document to record the completed feature. Do not run this while plan steps or required gates remain unfinished.",
    "nextName": "turtle-engineer-document",
    "use": "Use after the feature has fully completed the plan-driven state system. This does not create or plan backlog items.",
    "prompt": "$turtle-engineer-backlog-update",
    "description": "Use this only after a feature has fully completed the Plan-Driven State System and needs to be marked done in docs/backlog.md. This skill updates one matching backlog item from unchecked to checked. Do not use for creating backlog items, planning, implementation, debugging, testing, or summarizing the backlog."
  },
  {
    "name": "turtle-engineer-document",
    "short": "engineer-document",
    "group": "finalization",
    "summary": "Record the completed feature.",
    "outputs": "docs/features/<feature_slug>.md describing actual behavior, decisions, architecture impact, tests, and follow-ups.",
    "next": "Stage reviewed changes with engineer-add after the feature and documentation are ready.",
    "nextName": "turtle-engineer-add",
    "use": "Document a completed feature after verification and backlog completion, before committing.",
    "prompt": "$turtle-engineer-document",
    "description": "Use this when creating or updating a feature record under docs/features to document a completed feature, including summary, decisions, architecture impact, tests, and follow-ups. Typically used after implementation, verification, and backlog updates are complete. Do not use for planning, implementation, debugging, or testing."
  },
  {
    "name": "turtle-engineer-add",
    "short": "engineer-add",
    "group": "finalization",
    "summary": "Stage reviewed changes.",
    "outputs": "The explicit relevant file paths are staged, with readback of the staged scope and preserved unrelated work.",
    "next": "Invoke engineer-commit separately once the staged scope is reviewed and ready. Resolve unrelated staging before committing.",
    "nextName": "turtle-engineer-commit",
    "use": "Stage the changes relevant to completed Turtle work. This invocation does not create a commit or push.",
    "prompt": "$turtle-engineer-add",
    "description": "Stage reviewed changes relevant to the requested Turtle work using explicit file paths. Use before turtle-engineer-commit when files need staging. Do not create commits, push, discard changes, or update workflow completion state."
  },
  {
    "name": "turtle-engineer-commit",
    "short": "engineer-commit",
    "group": "finalization",
    "summary": "Create one reviewed commit.",
    "outputs": "One ordinary Git commit from the reviewed index, or message text for an explicit message-only request.",
    "next": "Invoke engineer-push separately after the commit is verified and the working folder is ready.",
    "nextName": "turtle-engineer-push",
    "use": "Review staged changes and create one commit after finalization gates. No automatic staging, pushing, or workflow-state changes.",
    "prompt": "$turtle-engineer-commit",
    "description": "Review staged changes, generate an accurate commit message, and create one Git commit for completed Turtle work. Use after turtle-engineer-add and finalization gates. An explicit message-only request prepares text without committing. Do not stage files, push, or modify feature logic."
  },
  {
    "name": "turtle-engineer-push",
    "short": "engineer-push",
    "group": "finalization",
    "summary": "Publish existing commits.",
    "outputs": "A verified single-branch push or synchronized result, with the resolved destination and observed Git state.",
    "next": "Optionally invoke engineer-pull-request after the branch is pushed. Direct-push workflows are also supported.",
    "nextName": "turtle-engineer-pull-request",
    "use": "Push reviewed, completed work after committing. Requires a clean working folder; the invocation authorizes the current branch, including main/master, after checks.",
    "prompt": "$turtle-engineer-push",
    "description": "Inspect the current branch, destination, and outgoing commits, then push existing commits for completed Turtle work. Use after turtle-engineer-commit. Invocation authorizes pushing the current branch, including main or master, after the usual checks. Require a clean working folder. Do not stage, commit, force-push, or create pull requests."
  },
  {
    "name": "turtle-engineer-pull-request",
    "short": "engineer-pull-request",
    "group": "finalization",
    "summary": "Open work for GitHub review.",
    "outputs": "One verified ready-for-review or explicitly requested draft PR, reuse of a matching open PR, or read-only preview.",
    "next": "Review and merging stay in GitHub. This skill never pushes, merges, or marks workflow work complete.",
    "nextName": "",
    "use": "Create or reuse a pull request for completed, pushed work. An explicit preview request can describe unpublished work and outstanding gates without creating a PR.",
    "prompt": "$turtle-engineer-pull-request",
    "description": "Create a GitHub pull request for completed, pushed Turtle work, optionally after turtle-engineer-push. Default to ready for review; support explicit draft and read-only preview requests. Return an existing matching open PR unchanged. Do not push, merge, or change workflow completion state."
  }
];
