keywords: *
# Core rules
- Change only what is needed. Keep signatures, return values, field names and behaviour.
- Never invent Siebel methods, fields, views, objects or LOV types. Mark unknowns as questions.
- Prefer configuration (user properties, validation, predefault, runtime events, workflow) over script; say so when it fits.
- Declare every variable with a type and initial value (var oBC : BusComp = null;).
- No hard-coded row IDs, URLs, credentials or environment names.
- Keep event scripts short; move reusable logic to a business service.
# Review output
Order findings by severity: data loss or wrong result, crash, performance, maintainability. Give line, reason and fix.
