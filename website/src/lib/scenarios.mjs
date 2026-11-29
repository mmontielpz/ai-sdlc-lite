// What the repository can show for each scenario. The label states the kind of evidence.
export const scenarios = [
  { id: 'bug-fixing', name: 'Bug fixing', kind: 'Executable example', tone: 'verify', title: 'See the failure, then the fix',
    summary: 'A planted defect fails two of five tests; the repaired file passes all five.' },
  { id: 'feature-implementation', name: 'Feature implementation', kind: 'Documented workflow', tone: 'build', title: 'One useful slice at a time',
    summary: 'Agree one observable outcome, let the agent iterate inside it, then decide with evidence.' },
  { id: 'brownfield-engineering', name: 'Brownfield engineering', kind: 'Documented workflow · not qualified', tone: 'plan', title: 'Keep work in progress safe to see',
    summary: 'Inspect first and record what is already uncommitted, so it is not mistaken for the task’s work.' },
];
