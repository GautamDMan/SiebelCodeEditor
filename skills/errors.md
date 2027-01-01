keywords: try, catch, throw, RaiseError
# Error handling and logging
- Use try/finally for cleanup; catch only to add context, recover or log. Never swallow errors.
- Do not return from finally. Raise with RaiseErrorText, or RaiseError with a defined message, keeping the original cause.
- User messages must be clear and must not expose internals. Never log passwords or personal data.
- Remove debugging traces and popups, or guard them with a flag. Close files in finally.
