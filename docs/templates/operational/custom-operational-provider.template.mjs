/**
 * Programmable Operational Data Provider Template.
 *
 * Copy and customize this adapter to fetch live operational metrics from custom APIs,
 * databases, webhooks, or MCP servers and output a payload compatible with:
 *   `node src/node/bin/agentic-scorecard.mjs --evidence-track external --external-data <output.json>`
 */

export function createOperationalDataProvider(config = {}) {
  return {
    providerId: config.providerId || 'custom-operational-adapter',
    reportingSystem: config.reportingSystem || 'Custom API / Webhook / MCP Operational Feed',
    ingestionMode: 'api-query',

    /**
     * Fetch live metrics from your external systems (Jira, GitHub API, Datadog, Billing, etc.)
     * and map them to `external-operational` criterion IDs.
     */
    async collectOperationalSnapshot() {
      return {
        schemaVersion: '1.2.0',
        reportingSystem: this.reportingSystem,
        ingestionMode: this.ingestionMode,
        reportedAt: new Date().toISOString(),
        operationalCriteria: {
          'ai.ops.external-agent-and-pipeline-telemetry': {
            sourceSystem: 'Custom CI & Agent Telemetry API',
            ingestionMode: 'api-query',
            score: 9.5,
            explanation: 'Fetched live 30-day telemetry: 99.2% CI stability and 100% PR gate compliance.',
            metrics: [
              '30-Day PR Gate Compliance: 100%',
              'Mean CI Verification Time: 38s'
            ],
            detractors: [],
            nextSteps: []
          },
          'habits.ops.system-outcomes-and-deferral-telemetry': {
            sourceSystem: 'Agent Habits Production Audit Log',
            ingestionMode: 'api-query',
            score: 10.0,
            explanation: 'Zero unauthorized irreversible actions; 100% of high-impact changes deferred to human governor.',
            metrics: [
              'Irreversible Action Deferral Compliance: 100% (Habit 4)',
              'Audit Log Attribution Coverage: 100% (Habit 7)'
            ],
            detractors: [],
            nextSteps: []
          }
        }
      };
    }
  };
}
