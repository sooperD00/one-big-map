"""Parcel sources: the port every adapter implements, and the adapters.

This file stays nearly empty on purpose. Whatever it imports loads on every
`import onebigmap.parcels.<module>`, so if it imported the adapters, a test that needs
only the port would load the HTTP client too. Import from the module that declares the
name, such as `onebigmap.parcels.port`.

`onebigmap.contract` fills its `__init__.py` on purpose, as the package's one door.
The two differ by design. Don't make this one match.
"""
