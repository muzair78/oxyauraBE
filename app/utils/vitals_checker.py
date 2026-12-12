from typing import Any


def check_vitals(reading: Any) -> list[dict[str, str]]:
    """Evaluate vital signs against normal ranges and return any out-of-range alerts."""
    alerts: list[dict[str, str]] = []

    bp_sys = getattr(reading, "bp_systolic", None)
    bp_dia = getattr(reading, "bp_diastolic", None)
    if bp_sys is not None and bp_dia is not None:
        if bp_sys < 90 or bp_dia < 60:
            alerts.append({
                "vital": "blood_pressure",
                "value": f"{bp_sys}/{bp_dia} mmHg",
                "status": "low",
                "normal_range": "90-129 / 60-79 mmHg",
            })
        elif bp_sys >= 130 or bp_dia >= 80:
            alerts.append({
                "vital": "blood_pressure",
                "value": f"{bp_sys}/{bp_dia} mmHg",
                "status": "high",
                "normal_range": "90-129 / 60-79 mmHg",
            })

    hr = getattr(reading, "heart_rate_bpm", None)
    if hr is not None:
        if hr < 60:
            alerts.append({
                "vital": "heart_rate",
                "value": f"{hr} bpm",
                "status": "low",
                "normal_range": "60-100 bpm",
            })
        elif hr > 100:
            alerts.append({
                "vital": "heart_rate",
                "value": f"{hr} bpm",
                "status": "high",
                "normal_range": "60-100 bpm",
            })

    sugar = getattr(reading, "blood_sugar_mgdl", None)
    if sugar is not None:
        sugar_val = float(sugar)
        if sugar_val < 70:
            alerts.append({
                "vital": "blood_sugar",
                "value": f"{sugar_val:g} mg/dL",
                "status": "low",
                "normal_range": "70-140 mg/dL",
            })
        elif sugar_val > 140:
            alerts.append({
                "vital": "blood_sugar",
                "value": f"{sugar_val:g} mg/dL",
                "status": "high",
                "normal_range": "70-140 mg/dL",
            })

    spo2 = getattr(reading, "oxygen_spo2", None)
    if spo2 is not None and float(spo2) < 95:
        alerts.append({
            "vital": "oxygen_spo2",
            "value": f"{float(spo2):g}%",
            "status": "low",
            "normal_range": "95-100%",
        })

    return alerts
