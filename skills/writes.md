keywords: SetFieldValue, NewRecord, WriteRecord, DeleteRecord, Associate, Pick
# Changing data
- ActivateField and query before updating. Call WriteRecord after changes; UndoRecord on failure.
- NewRecord(NewAfter), set required fields, then WriteRecord.
- Set joined and picked values through the picklist business component and Pick().
- MVG: use GetMVGBusComp; associations: GetAssocBusComp and Associate.
- Before delete or bulk update, confirm the search spec limits the records.
- Several writes are separate commits: say what happens if a later one fails.
