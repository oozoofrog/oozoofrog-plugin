### Feature

1. Lock down a short, human-auditable list of observable behaviors (normal, error, and boundary cases). Accept a user's behavior list or README usage contract directly without expanding it into sprawling spec prose, then trace the affected code to locate the entry points and boundaries.
2. For a change across interfaces, use the [design workflow selection criteria](../../fstack/references/workflows.md#design-requests) to settle core types, signatures, and shared-state ownership before splitting work.
3. Where a cheap local test path exists, encode each listed behavior as a failing observable test before or alongside the smallest complete implementation via [develop-test-first](../../develop-test-first/SKILL.md) and [principle-test-observable-behavior](../../principle-test-observable-behavior/SKILL.md). Work locally for a single coherent task; delegate only when authorized and give each worker a bounded scope plus behavior-level verification criteria.
4. Verify every listed behavior through its executable test or live entry point. Report a concise `Behavior -> Test/Check -> Result` mapping along with any unverified surface.
5. Finish with the verified local diff for an implementation request. When commits are authorized, group verified changes into coherent commits. When publication is authorized, follow [Opening a PR](opening-a-pr.md).
