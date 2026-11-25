"""Generate a private C++ configuration header from the project's .env."""

from __future__ import annotations

import json
from pathlib import Path

Import("env")  # type: ignore[name-defined]  # Provided by PlatformIO/SCons.


PROJECT_DIR = Path(env.subst("$PROJECT_DIR"))  # type: ignore[name-defined]
ENV_FILE = PROJECT_DIR / ".env"


def read_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        if "=" not in line:
            raise ValueError(f"{path.name}:{line_number}: '=' fehlt")
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        values[key] = value
    return values


if ENV_FILE.is_file():
    config = read_env(ENV_FILE)
    environment_name = env.subst("$PIOENV")  # type: ignore[name-defined]
    camera_build = "cam" in environment_name
    required = {"WIFI_SSID", "WIFI_PASSWORD"}
    required.update(
        {"CAMERA_RELAY_URL", "CAMERA_UPLOAD_TOKEN"}
        if camera_build
        else {"MQTT_USERNAME", "MQTT_PASSWORD"}
    )
    missing = sorted(key for key in required if not config.get(key))
    if missing:
        raise ValueError(f"In .env fehlen Werte: {', '.join(missing)}")

    defaults = {
        "WIFI_FALLBACK_SSID": "",
        "WIFI_FALLBACK_PASSWORD": "",
        "MQTT_HOST": "jfa0c01f.ala.eu-central-1.emqxsl.com",
        "MQTT_PORT": "8883",
        "MQTT_TOPIC": "htw/alaa/iot2026/nano-01/telemetry",
        "MQTT_CONTROL_TOPIC": "htw/alaa/iot2026/nano-01/commands/telemetry",
    }
    for key, value in defaults.items():
        config.setdefault(key, value)

    integer_keys = {"MQTT_PORT"}
    output = ["#pragma once", "", "// Automatisch aus .env erzeugt; nicht bearbeiten."]
    for key in (
        "WIFI_SSID",
        "WIFI_PASSWORD",
        "WIFI_FALLBACK_SSID",
        "WIFI_FALLBACK_PASSWORD",
        "MQTT_HOST",
        "MQTT_PORT",
        "MQTT_USERNAME",
        "MQTT_PASSWORD",
        "MQTT_TOPIC",
        "MQTT_CONTROL_TOPIC",
        "CAMERA_RELAY_URL",
        "CAMERA_UPLOAD_TOKEN",
    ):
        if key not in config:
            continue
        value = config[key]
        if key in integer_keys:
            try:
                number = int(value)
            except ValueError as error:
                raise ValueError(f"{key} muss eine ganze Zahl sein") from error
            if not 1 <= number <= 65535:
                raise ValueError(f"{key} muss zwischen 1 und 65535 liegen")
            output.append(f"constexpr uint16_t {key} = {number};")
        else:
            output.append(f"constexpr char {key}[] = {json.dumps(value)};")

    generated_dir = Path(env.subst("$BUILD_DIR")) / environment_name  # type: ignore[name-defined]
    generated_dir.mkdir(parents=True, exist_ok=True)
    generated_file = generated_dir / "generated_project_config.h"
    generated_content = "\n".join(output) + "\n"
    if not generated_file.exists() or generated_file.read_text(encoding="utf-8") != generated_content:
        generated_file.write_text(generated_content, encoding="utf-8")
    env.Append(CPPPATH=[str(generated_dir)])  # type: ignore[name-defined]
