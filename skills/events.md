keywords: PreInvokeMethod, PreCanInvokeMethod, PreWriteRecord, PreSetFieldValue
# Event scripts
- Pre events return CancelOperation when the script has handled the action, otherwise ContinueOperation.
- WebApplet_PreCanInvokeMethod enables a method by setting CanInvoke = "TRUE".
- Do not call WriteRecord on this business component inside its own write events.
