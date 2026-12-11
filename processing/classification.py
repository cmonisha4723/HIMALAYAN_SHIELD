"""Explainable, preliminary categorization of synthetic fused observations."""

from sensors.observation import ObservationValidationError, validate_observation


def classify_fused_observations(fused_record):
    """Summarize simulated activity indicators without identifying threats.

    ``evidence_strength`` is an average of supporting sensor confidence/quality
    values. It is descriptive only and is not a probability or threat score.
    """
    if not isinstance(fused_record, dict) or fused_record.get("observation_type") != "SYNTHETIC":
        raise ObservationValidationError("Classifier requires a synthetic fused record.")
    observations = fused_record.get("observations")
    if not isinstance(observations, dict):
        raise ObservationValidationError("Fused record observations must be a mapping.")

    expected = {"radar": "RADAR_SIM", "rf": "RF_SIM", "eo_ir": "EO_IR_SIM", "acoustic": "ACOUSTIC_SIM"}
    supporting, contrary, evidence = [], [], []
    available, invalid = [], []
    for key, sensor in expected.items():
        item = observations.get(key)
        if item is None:
            continue
        try:
            validate_observation(item, sensor)
        except ObservationValidationError as exc:
            invalid.append({"sensor": key, "reason": str(exc)})
            continue
        available.append(key)

        if key == "radar":
            supporting.append(key)
            evidence.append(float(item["detection_confidence"]))
        elif key == "rf":
            if item["signal_detected"]:
                supporting.append(key)
                evidence.append(float(item["signal_quality"]))
            else:
                contrary.append(key)
        elif key == "eo_ir":
            if item["visual_object_detected"] or item["thermal_signature_detected"]:
                supporting.append(key)
                evidence.append(float(item["classification_confidence"]))
            else:
                contrary.append(key)
        elif item["sound_event_detected"]:
            supporting.append(key)
            evidence.append(float(item["classification_confidence"]))
        else:
            contrary.append(key)

    if invalid:
        category = "INVALID_INPUT_DATA"
    elif supporting and contrary:
        category = "CONFLICTING_SENSOR_EVIDENCE"
    elif supporting:
        category = "SIMULATED_ACTIVITY_INDICATION"
    elif contrary:
        category = "NO_SIMULATED_ACTIVITY_INDICATION"
    else:
        category = "INSUFFICIENT_DATA"

    return {
        "assessment_type": "PRELIMINARY_SYNTHETIC_CATEGORIZATION",
        "category": category,
        "evidence_strength": round(sum(evidence) / len(evidence), 3) if evidence else None,
        "evidence_strength_note": "Mean of supporting synthetic sensor confidence/quality values; not a probability or threat score.",
        "supporting_sensors": supporting,
        "contrary_sensors": contrary,
        "available_sensors": available,
        "invalid_sensors": invalid,
        "basis": "Rule-based summary of simulated observations; no real-world threat identification.",
    }
