keywords: GetBusObject, GetBusComp, GetService, NewPropertySet, try
# Object cleanup and errors
- Declare objects before try. In finally, set the objects you created to null, child before parent.
- Do not return from finally. Do not leave catch empty.
- Report errors with TheApplication().RaiseErrorText(e.toString()) unless the existing code handles them differently.
