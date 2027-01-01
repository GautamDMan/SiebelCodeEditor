keywords: PreInvokeMethod, PreCanInvokeMethod, PreWriteRecord, PreSetFieldValue, SetFieldValue, ChangeRecord
# Events
- Pre events: return CancelOperation only when fully handled, otherwise ContinueOperation.
- PreCanInvokeMethod: set CanInvoke = "TRUE" and return CancelOperation for your method; keep it very light.
- Filter on MethodName or FieldName first.
- No WriteRecord on this component inside its write events; guard SetFieldValue against recursion.
- Avoid heavy queries in ChangeRecord and other frequently fired events.
