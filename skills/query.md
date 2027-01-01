keywords: GetBusComp, ExecuteQuery, SetSearchSpec, SetSearchExpr
# Queries
- Order: SetViewMode, ClearToQuery, ActivateField, SetSearchSpec/SetSearchExpr, SetSortSpec, ExecuteQuery.
- Use ForwardOnly when reading once; ForwardBackward only if moving back.
- Check FirstRecord() before reading, writing or deleting. Loop with NextRecord().
- Search by Id or indexed fields; avoid leading wildcards and unrestricted queries.
- A second SetSearchSpec on the same field replaces the first. Validate or escape quotes in input.
- Use TheApplication().LookupValue(type, code) for LOV values, not hard-coded display text.
- Avoid queries inside loops and CountRecords() just to test existence.
- Do not re-query the UI business component (this) unless the user's record set should change.
