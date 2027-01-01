keywords: GetBusObject, GetBusComp, GetService, NewPropertySet, GetMVGBusComp, GetPicklistBusComp
# Object lifetime
- Declare objects outside try; set every one you obtained to null in finally, in reverse order.
- Includes property sets, services, MVG, association and picklist business components.
- Release inside loops when an object is created on each iteration.
- Do not destroy this or the business object you did not create.
- Keep module-level object variables to a minimum.
