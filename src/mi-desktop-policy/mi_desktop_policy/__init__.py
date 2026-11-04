"""MI Desktop deterministic proposal-only policy. No host inspection or actions.

All inputs describe supplied observations, not independently verified live state.
An eligible plan is NOT authorization to execute it. Dataclass type annotations
are validated at runtime; malformed and unknown safety inputs fail closed.
"""
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class Plan:
    action: str
    reason: str
    keys: Tuple[str, ...] = ()


@dataclass(frozen=True)
class UpdateRequest:
    kind: str
    choice: Optional[str] = None


@dataclass(frozen=True)
class RestartPolicy:
    # No approved default threshold/window: unset policy always blocks.
    idle_threshold_seconds: Optional[int] = None
    window_start_minute: Optional[int] = None
    window_end_minute: Optional[int] = None


@dataclass(frozen=True)
class RestartObservation:
    pending: Optional[bool] = None
    scheduled: Optional[bool] = None
    local_minute: Optional[int] = None
    idle_seconds: Optional[int] = None
    downloads: Optional[bool] = None
    backups: Optional[bool] = None
    installations: Optional[bool] = None
    media_playback: Optional[bool] = None
    inhibitors: Optional[Tuple[str, ...]] = None


@dataclass(frozen=True)
class ResetRequest:
    keys: Tuple[str, ...] = ()
    # Immutable pairs avoid mutable dictionaries in a frozen request.
    writable: Tuple[Tuple[str, Optional[bool]], ...] = ()


# Deliberately small, explicit, non-private desktop presentation scope.
# No directories, wildcard schemas, theme/layout lock bypass, or home files.
DESKTOP_RESET_ALLOWLIST = frozenset({
    'org.gnome.desktop.interface::clock-format',
    'org.gnome.desktop.interface::clock-show-weekday',
    'org.gnome.desktop.interface::clock-show-seconds',
    'org.gnome.desktop.interface::cursor-size',
})


def _invalid() -> Plan:
    return Plan('block', 'invalid_input')


def _integer(value: object, minimum: int, maximum: Optional[int] = None) -> bool:
    return type(value) is int and value >= minimum and (maximum is None or value <= maximum)


def plan_update(request: UpdateRequest) -> Plan:
    """Propose an update path; never install or create a snapshot.

    Manual create/skip/cancel is optional user choice, not a mandatory snapshot.
    The create path requires a future successful recovery checkpoint before
    proceeding; failure must return to user choice, not silently install.
    Security requests never offer a snapshot prompt or accept manual choices.
    """
    if type(request) is not UpdateRequest or type(request.kind) is not str:
        return _invalid()
    if request.kind not in ('manual', 'security'):
        return _invalid()
    if request.choice is not None and (type(request.choice) is not str or
                                      request.choice not in ('create', 'skip', 'cancel')):
        return _invalid()
    if request.kind == 'security':
        return (Plan('install_updates', 'automatic_security_no_prompt')
                if request.choice is None else _invalid())
    if request.choice is None:
        return Plan('prompt_recovery', 'manual_recovery_choice_required')
    return {
        'create': Plan('create_recovery_first', 'manual_create_selected'),
        'skip': Plan('install_updates', 'manual_recovery_skipped'),
        'cancel': Plan('cancel', 'manual_update_cancelled'),
    }[request.choice]


def plan_restart(policy: RestartPolicy, observation: RestartObservation) -> Plan:
    """Return eligibility only. Window is [start, end), wraps across midnight.

    Equal endpoints are invalid (not an implicit all-day window). Units are
    caller-supplied local wall-clock minutes and nonnegative idle seconds.
    All safety fields are validated before positive/negative gate evaluation.
    Unknown required fields block, including unknown inhibitor enumeration.
    """
    if type(policy) is not RestartPolicy or type(observation) is not RestartObservation:
        return _invalid()
    configured = (policy.idle_threshold_seconds, policy.window_start_minute,
                  policy.window_end_minute)
    for value, minimum, maximum in [(configured[0], 1, None),
                                     (configured[1], 0, 1439), (configured[2], 0, 1439)]:
        if value is not None and not _integer(value, minimum, maximum):
            return _invalid()
    if None in configured:
        return Plan('block', 'restart_policy_unconfigured')
    if policy.window_start_minute == policy.window_end_minute:
        return _invalid()
    bool_fields = (observation.pending, observation.scheduled, observation.downloads,
                   observation.backups, observation.installations, observation.media_playback)
    if any(value is not None and type(value) is not bool for value in bool_fields):
        return _invalid()
    if observation.local_minute is not None and not _integer(observation.local_minute, 0, 1439):
        return _invalid()
    if observation.idle_seconds is not None and not _integer(observation.idle_seconds, 0):
        return _invalid()
    if observation.inhibitors is not None and (
        type(observation.inhibitors) is not tuple or
        any(type(item) is not str or not item.strip() for item in observation.inhibitors)
    ):
        return _invalid()
    if (any(value is None for value in bool_fields) or observation.local_minute is None
            or observation.idle_seconds is None or observation.inhibitors is None):
        return Plan('block', 'activity_unknown')
    if not observation.pending:
        return Plan('defer', 'no_restart_pending')
    if not observation.scheduled:
        return Plan('defer', 'restart_not_scheduled')
    start, end, now = policy.window_start_minute, policy.window_end_minute, observation.local_minute
    in_window = (start <= now < end) if start < end else (now >= start or now < end)
    if not in_window:
        return Plan('defer', 'outside_restart_window')
    if observation.idle_seconds < policy.idle_threshold_seconds:
        return Plan('defer', 'user_not_idle')
    for name in ('downloads', 'backups', 'installations', 'media_playback'):
        if getattr(observation, name):
            return Plan('defer', name + '_active')
    if observation.inhibitors:
        return Plan('defer', 'restart_inhibited')
    return Plan('restart_eligible', 'all_supplied_restart_gates_satisfied')


def plan_desktop_reset(request: ResetRequest) -> Plan:
    """Select an all-or-nothing key scope, never reset any key or file.

    Only explicitly allowlisted keys with explicit writable=True qualify.
    Writability is a caller observation, not a lock override or live claim.
    """
    if type(request) is not ResetRequest or type(request.keys) is not tuple or not request.keys:
        return _invalid()
    if any(type(key) is not str for key in request.keys):
        return _invalid()
    if len(set(request.keys)) != len(request.keys) or type(request.writable) is not tuple:
        return _invalid()
    if any(key not in DESKTOP_RESET_ALLOWLIST for key in request.keys):
        return Plan('block', 'reset_key_not_allowlisted')
    writable = {}
    for pair in request.writable:
        if type(pair) is not tuple or len(pair) != 2 or type(pair[0]) is not str:
            return _invalid()
        key, value = pair
        if key in writable or (value is not None and type(value) is not bool):
            return _invalid()
        writable[key] = value
    if set(writable) != set(request.keys):
        return _invalid()
    if any(writable[key] is not True for key in request.keys):
        return Plan('block', 'reset_key_locked_or_unknown')
    return Plan('desktop_reset_scope', 'explicit_allowlisted_writable_keys_only',
                tuple(sorted(request.keys)))


def _shape(value: object, required: set, optional: frozenset = frozenset()) -> bool:
    return (type(value) is dict and required <= value.keys()
            and value.keys() <= required | optional)


def evaluate_document(document: object) -> Plan:
    """Strict JSON-facing adapter. Unknown operations/properties fail closed."""
    if type(document) is not dict or type(document.get('operation')) is not str:
        return _invalid()
    operation = document['operation']
    if operation == 'update':
        if not _shape(document, {'operation', 'request'}):
            return _invalid()
        request = document['request']
        if not _shape(request, {'kind'}, frozenset({'choice'})):
            return _invalid()
        return plan_update(UpdateRequest(**request))
    if operation == 'restart':
        if not _shape(document, {'operation', 'policy', 'observation'}):
            return _invalid()
        policy, observation = document['policy'], document['observation']
        if not _shape(policy, set(), frozenset(RestartPolicy.__dataclass_fields__)):
            return _invalid()
        if not _shape(observation, set(RestartObservation.__dataclass_fields__)):
            return _invalid()
        inhibitors = observation['inhibitors']
        if inhibitors is not None and type(inhibitors) is not list:
            return _invalid()
        observation = dict(observation)
        observation['inhibitors'] = None if inhibitors is None else tuple(inhibitors)
        return plan_restart(RestartPolicy(**policy), RestartObservation(**observation))
    if operation == 'desktop_reset':
        if not _shape(document, {'operation', 'request'}):
            return _invalid()
        request = document['request']
        if not _shape(request, {'keys', 'writable'}):
            return _invalid()
        if type(request['keys']) is not list or type(request['writable']) is not dict:
            return _invalid()
        return plan_desktop_reset(ResetRequest(tuple(request['keys']), tuple(request['writable'].items())))
    return _invalid()
