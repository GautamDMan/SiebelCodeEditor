keywords: GetBusComp, ExecuteQuery, SetSearchSpec
# Querying business components
- Order: SetViewMode, ClearToQuery, ActivateField for each field read, SetSearchSpec, ExecuteQuery(ForwardOnly).
- Check FirstRecord() before reading values; loop with NextRecord().
- Never build a search spec from unchecked input. Always restrict the query.
