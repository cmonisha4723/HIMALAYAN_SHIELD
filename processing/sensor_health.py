"""Input availability and data-validation monitoring for synthetic sensors."""

from sensors.observation import ObservationValidationError, validate_observation


_SENSORS = {
    "radar": "RADAR_SIM",
    "rf": "RF_SIM",
    "eo_ir": "EO_IR_SIM",
    "acoustic": "ACOUSTIC_SIM",
}


def assess_sensor_health(fused_record):
    """Report input presence and validity, while explicitly excluding hardware health."""
    if not isinstance(fused_record, dict) or not isinstance(fused_record.get("observations"), dict):
        raise ObservationValidationError("Health assessment requires a fused record with observations.")

    results = {}
    invalid_count = missing_count = 0
    for key, sensor in _SENSORS.items():
        item = fused_record["observations"].get(key)
        if item is None:
            results[key] = {
                "availability": "MISSING",
                "validation": "NOT_CHECKED",
                "detail": "No synthetic observation supplied for this input.",
            }
            missing_count += 1
            continue
        try:
            validate_observation(item, sensor)
            results[key] = {
                "availability": "PRESENT",
                "validation": "VALID",
                "detail": "Synthetic observation passed schema and value checks.",
            }
        except ObservationValidationError as exc:
            results[key] = {
                "availability": "PRESENT",
                "validation": "INVALID",
                "detail": str(exc),
            }
            invalid_count += 1

    summary = "INVALID_INPUTS" if invalid_count else "DEGRADED" if missing_count else "READY"
    return {
        "monitoring_scope": "Synthetic input availability and data validation only.",
        "hardware_health": "NOT_ASSESSED",
        "system_summary": summary,
        "available_inputs": len(_SENSORS) - missing_count,
        "total_inputs": len(_SENSORS),
        "missing_inputs": missing_count,
        "invalid_inputs": invalid_count,
        "sensors": results,
    }
