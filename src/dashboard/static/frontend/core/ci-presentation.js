/** Present the backend's source-bound receipt separately from an exact HEAD check. */
export function ciPresentation(gate) {
  const freeze = gate?.source_freeze;
  const ci = gate?.ci_status;
  const current = freeze?.current_commit;
  const tested = freeze?.tested_commit;
  const expected = freeze?.expected_tree_digest;
  const actual = freeze?.current_tree_digest;
  const digestsKnown = typeof expected === "string" && expected.length > 0
    && typeof actual === "string" && actual.length > 0;
  const relevantChange = ["dirty_relevant_paths", "untracked_relevant_paths", "mismatching_files"]
    .some(key => Array.isArray(freeze?.[key]) && freeze[key].length > 0);
  const stale = relevantChange || (digestsKnown && (expected !== actual || Boolean(freeze?.stale_reason)));
  const sourceReceipt = ci?.source === "phase_b_gate_status"
    && Boolean(tested && ci.head_sha === tested)
    && digestsKnown && expected === actual && !freeze?.stale_reason && !relevantChange;
  const sourceStatus = stale ? "stale"
    : sourceReceipt && ci.status === "passed" ? "passed" : "unknown";
  // This endpoint does not query independent CI runs for an untested Git HEAD.
  // Never infer its result solely from unchanged source, generated receipts or data.
  const headStatus = sourceStatus === "passed" && current && tested === current
    ? "passed" : current ? "nicht separat bestätigt" : "unknown";
  return { sourceStatus, headStatus, testedCommit: tested || null };
}
