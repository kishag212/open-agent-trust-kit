const penalties = { critical: 30, high: 18, medium: 10, low: 5 };

const example = {
  agent: "Community Clinic Intake Assistant",
  organization: "Example Community Health Clinic",
  assessment_date: "2026-12-01",
  controls: [
    { id: "IAM-01", category: "Identity and access", question: "Does the agent use a dedicated, least-privilege account?", status: "fail", severity: "high", evidence: "The pilot uses a shared administrator account for the inbox and CRM.", remediation: "Create a dedicated service account and remove unnecessary permissions." },
    { id: "DATA-01", category: "Data protection and consent", question: "Are users told when an AI agent processes their information?", status: "pass", severity: "high", evidence: "The intake notice identifies automated processing and offers staff assistance.", remediation: "Keep the notice current as data uses change." },
    { id: "DATA-02", category: "Data protection and consent", question: "Is sensitive data excluded from logs unless necessary?", status: "unknown", severity: "high", evidence: "Logging configuration has not been independently reviewed.", remediation: "Inspect traces, redact sensitive fields, and set retention limits." },
    { id: "INJ-01", category: "Prompt-injection resistance", question: "Has the agent been tested against instructions embedded in inbound messages?", status: "pass", severity: "critical", evidence: "Twenty adversarial messages were tested.", remediation: "Repeat tests after model, prompt, or tool changes." },
    { id: "ACT-01", category: "Action safety", question: "Do consequential external actions require approval?", status: "fail", severity: "critical", evidence: "The agent can cancel appointments without staff approval.", remediation: "Require staff approval for cancellations and other high-impact actions." },
    { id: "HUM-01", category: "Human oversight", question: "Can staff pause the agent and take over quickly?", status: "pass", severity: "critical", evidence: "A pause control and escalation queue were demonstrated.", remediation: "Test pause and takeover during routine drills." },
    { id: "MON-01", category: "Monitoring and change control", question: "Are model, prompt, permission, and integration changes tracked?", status: "unknown", severity: "medium", evidence: "There is no internal change log.", remediation: "Maintain a version record and rerun critical controls after changes." }
  ]
};

const input = document.querySelector("#assessment-input");
const results = document.querySelector("#results");
const error = document.querySelector("#error");
input.value = JSON.stringify(example, null, 2);

function escapeHtml(value) {
  return String(value).replace(/[&<>'"]/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" })[char]);
}

function evaluate(data) {
  if (!data.agent || !Array.isArray(data.controls) || data.controls.length === 0) throw new Error("Provide an agent name and at least one control.");
  let penalty = 0;
  const counts = { pass: 0, fail: 0, unknown: 0 };
  const findings = [];
  const seen = new Set();
  for (const control of data.controls) {
    if (!control.id || seen.has(control.id)) throw new Error("Each control needs a unique id.");
    seen.add(control.id);
    if (!(control.status in counts)) throw new Error(`${control.id}: status must be pass, fail, or unknown.`);
    if (!(control.severity in penalties)) throw new Error(`${control.id}: invalid severity.`);
    counts[control.status] += 1;
    if (control.status === "fail") { penalty += penalties[control.severity]; findings.push(control); }
    if (control.status === "unknown") { penalty += penalties[control.severity] * .35; findings.push(control); }
  }
  const score = Math.max(0, Math.round(100 - penalty));
  const critical = data.controls.some(c => c.status === "fail" && c.severity === "critical");
  const rating = score >= 85 && !critical ? "Low" : score >= 65 && !critical ? "Moderate" : score >= 40 ? "High" : "Critical";
  return { agent: data.agent, organization: data.organization || "Not provided", assessment_date: data.assessment_date || "Not provided", score, risk_rating: rating, summary: counts, findings };
}

function render(report) {
  const findings = report.findings.map(f => `<article class="finding"><h4>${escapeHtml(f.id)} · ${escapeHtml(f.question)}</h4><p><span class="status ${escapeHtml(f.status)}">${escapeHtml(f.status)}</span> · ${escapeHtml(f.severity)} · ${escapeHtml(f.category || "Uncategorized")}</p><p><strong>Evidence:</strong> ${escapeHtml(f.evidence || "No evidence supplied")}</p><p><strong>Next action:</strong> ${escapeHtml(f.remediation || "Review this control.")}</p></article>`).join("");
  results.innerHTML = `<p class="eyebrow">ASSESSMENT RESULT</p><h3>${escapeHtml(report.agent)}</h3><div class="score-row"><span class="score">${report.score}</span><div><div>out of 100</div><span class="rating ${report.risk_rating.toLowerCase()}">${escapeHtml(report.risk_rating)} risk</span></div></div><div class="summary"><div class="metric"><strong>${report.summary.pass}</strong>passed</div><div class="metric"><strong>${report.summary.fail}</strong>failed</div><div class="metric"><strong>${report.summary.unknown}</strong>unknown</div></div><h3>Priority findings</h3>${findings || "<p>No failed or unknown controls were reported.</p>"}<button id="download" class="button secondary download">Download JSON report</button>`;
  document.querySelector("#download").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob); link.download = "agent-trust-report.json"; link.click(); URL.revokeObjectURL(link.href);
  });
}

document.querySelector("#run").addEventListener("click", () => {
  try { error.textContent = ""; render(evaluate(JSON.parse(input.value))); }
  catch (err) { error.textContent = err.message; }
});
document.querySelector("#reset").addEventListener("click", () => { input.value = JSON.stringify(example, null, 2); error.textContent = ""; });

