"""Phase 4 deployment preparation and shadow-run reports.

Only code-side, recorded-fixture-safe deliverables live here. Live deployment,
the Singapore region test, real secrets/sessions and the 4-week shadow run need
the owner's infrastructure and are marked NOT RUN — never fabricated. Signals
only: no service places an order, uses a wallet or withdraws funds. [SY-01,
SY-05, SY-08, docs/07]
"""

from .environment import (
    ENV_NAMES,
    documented_env_names,
    env_presence,
    operational_env_names,
    validate_env_names,
)
from .readiness import (
    NOT_RUN,
    NOT_VERIFIED,
    can_publish_live,
    deployment_ready,
    deployment_status,
    runtime_gates,
)
from .reports import deployment_report, no_secret_in_logs, shadow_report
from .services import (
    SERVICE_NAMES,
    SERVICES,
    Service,
    service_manifest,
    validate_manifest,
)

__all__ = [
    "ENV_NAMES", "documented_env_names", "env_presence", "operational_env_names",
    "validate_env_names",
    "NOT_RUN", "NOT_VERIFIED", "deployment_ready", "deployment_status",
    "runtime_gates", "can_publish_live",
    "deployment_report", "shadow_report", "no_secret_in_logs",
    "SERVICE_NAMES", "SERVICES", "Service", "service_manifest", "validate_manifest",
]
