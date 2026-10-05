"""The contract: the interface spec's objects as Pydantic models.

Loading rule: anything read back from JSON (cache rows, recorded fixtures, saved API
responses, test data) goes through `Model.model_validate_json(text)`, never
`Model.model_validate(json.loads(text))`. The models are strict, and strict validation
of Python input rejects the strings JSON uses for dates, datetimes and enums, and the
arrays it uses for tuples. `model_validate` is for Python objects of the right types.
"""

from onebigmap.contract.answer import LayerAnswer
from onebigmap.contract.dossier import Aggregate, Dossier, count_verdicts, worst_of
from onebigmap.contract.enums import PositionalErrorBasis, Statistic, Unit, Verdict
from onebigmap.contract.fields import unit_of, utc_now
from onebigmap.contract.formats import format_number
from onebigmap.contract.geojson import MultiPolygon, Polygon
from onebigmap.contract.parcel import MailAddress, Parcel, ParcelId

__all__ = [
    "Aggregate",
    "Dossier",
    "LayerAnswer",
    "MailAddress",
    "MultiPolygon",
    "Parcel",
    "ParcelId",
    "Polygon",
    "PositionalErrorBasis",
    "Statistic",
    "Unit",
    "Verdict",
    "count_verdicts",
    "format_number",
    "unit_of",
    "utc_now",
    "worst_of",
]
