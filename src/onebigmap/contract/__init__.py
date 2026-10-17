"""The contract: the interface spec's objects as Pydantic models.

Import rule: code outside `onebigmap.contract` imports from the package root only.
`__all__` is the list.

This package fills its `__init__.py` on purpose: the contract is one set of objects,
and the root is its one door. Other packages, such as `onebigmap.parcels`, keep theirs
nearly empty on purpose. Don't copy this file's shape into them.

Loading rule: anything read back from JSON (cache rows, recorded fixtures, saved API
responses, test data) goes through `Model.model_validate_json(text)`, never
`Model.model_validate(json.loads(text))`. The models are strict, and strict validation
of Python input rejects the strings JSON uses for dates, datetimes and enums, and the
arrays it uses for plain tuples, such as coordinates. `model_validate` is for Python
objects of the right types.

One exception: `parcel_id`. `ParcelId` is a NamedTuple, and Pydantic builds one from a
list in either mode, and also from an object of its two field names,
`{"county_fips": ..., "apn_normalized": ...}`. It always dumps as the array the spec
and the JSON Schema give, so the object form never spreads. That is left as it is
because this service writes every record it reads. The reason ends the day anything
outside the service writes LayerAnswer or Dossier JSON in, such as a GIS portal that
posts dossiers back.
"""

from onebigmap.contract.answer import LayerAnswer
from onebigmap.contract.dossier import (
    RANKED_VERDICTS,
    Aggregate,
    Dossier,
    count_verdicts,
    worst_of,
)
from onebigmap.contract.enums import PositionalErrorBasis, Statistic, Unit, Verdict
from onebigmap.contract.fields import (
    NAME_PATTERN,
    VERSION_PATTERN,
    ContractModel,
    unit_of,
    utc_now,
)
from onebigmap.contract.formats import format_number
from onebigmap.contract.geojson import MultiPolygon, Polygon
from onebigmap.contract.parcel import MailAddress, Parcel, ParcelId

__all__ = [
    "Aggregate",
    "ContractModel",
    "Dossier",
    "LayerAnswer",
    "MailAddress",
    "MultiPolygon",
    "NAME_PATTERN",
    "Parcel",
    "ParcelId",
    "Polygon",
    "PositionalErrorBasis",
    "RANKED_VERDICTS",
    "Statistic",
    "Unit",
    "VERSION_PATTERN",
    "Verdict",
    "count_verdicts",
    "format_number",
    "unit_of",
    "utc_now",
    "worst_of",
]
