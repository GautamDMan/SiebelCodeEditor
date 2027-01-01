keywords: Service_, GetService, InvokeMethod, PropertySet
# Business services and integration
- Validate required Inputs first; return results and error details through Outputs.
- One method, one job. Return CancelOperation for handled methods.
- Do not depend on UI context (ActiveBusObject, ActiveViewName) in services used by integrations.
- Check child property sets with GetChildCount before GetChild. Avoid undocumented InvokeMethod calls.
- External calls: configure endpoints outside script, set timeouts and handle faults.
