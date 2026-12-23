export const meta = {
  name: 'product-check-batches',
  description: 'Product check of the given batches: one independent judge per batch, each writes and checks its own file',
  phases: [{ title: 'Judge', detail: 'one judge per batch' }],
}
const DIR = '<ROO_PROJECT>/Dummy_Variable/PTA_Run4/ai_coders/product_check'
const TMP = '<SCRATCH>/agents'
const RESULT = {
  type: 'object',
  properties: {
    check_ok: { type: 'boolean', description: 'true only if the check command printed OK' },
    rows: { type: 'integer' }, yes: { type: 'integer' }, no: { type: 'integer' },
    notes: { type: 'array', maxItems: 3, items: { type: 'string' }, description: 'at most 3 boundary cases the instructions did not settle, with item ids; empty if none' },
  },
  required: ['check_ok', 'rows', 'yes', 'no', 'notes'],
}
const jobs = (args.jobs || []).map(j => typeof j === 'number'
  ? { name: `pc_${String(j).padStart(3, '0')}`, inp: `input/pc_${String(j).padStart(3, '0')}.csv`, out: `claude/pc_${String(j).padStart(3, '0')}.csv` }
  : j)
const brief = j => `You judge pairs of goods. Read \`${DIR}/Prompt.md\` in full and follow it exactly.

Your one input file: \`${DIR}/${j.inp}\`. Write \`${DIR}/${j.out}\`.
Helper files only in ${TMP}/pc_${j.name} (run \`mkdir -p\` on it first).
Read only the prompt and your input file. Do not open any other file in \`${DIR}\` or elsewhere in the project: other judges work on other files and must stay independent.
Your context may also hold notes from other project work (for example a memory index). Ignore them.
Read every pair yourself. Scripts only to write the rows you decided.

Check command: \`/usr/local/bin/python3 -I ${DIR}/check.py ${DIR}/${j.inp} ${DIR}/${j.out}\`
Return the result only when it prints OK.`
phase('Judge')
const res = await parallel(jobs.map(j => () => agent(brief(j), { label: j.name, phase: 'Judge', schema: RESULT, agentType: 'general-purpose', ...(args.model ? { model: args.model } : {}) })
  .then(r => ({ job: j.name, ...(r || { check_ok: false, rows: 0, yes: 0, no: 0, notes: ['agent returned nothing'] }) }))))
const bad = res.filter(r => !r || !r.check_ok).map(r => r && r.job)
log(`${res.length - bad.length} of ${jobs.length} passed their check${bad.length ? '; failed: ' + bad.join(', ') : ''}`)
return res