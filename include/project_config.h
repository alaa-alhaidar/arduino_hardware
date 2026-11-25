#pragma once

// PlatformIO erzeugt diese Datei beim Build aus der lokalen .env.
#if __has_include("generated_project_config.h")
#include "generated_project_config.h"
#else
// Übergangs-Fallback für bestehende lokale Installationen.
#include "secrets.h"

constexpr char WIFI_FALLBACK_SSID[] = "";
constexpr char WIFI_FALLBACK_PASSWORD[] = "";

constexpr char MQTT_HOST[] = "jfa0c01f.ala.eu-central-1.emqxsl.com";
constexpr uint16_t MQTT_PORT = 8883;
constexpr char MQTT_TOPIC[] = "htw/alaa/iot2026/nano-01/telemetry";
constexpr char MQTT_CONTROL_TOPIC[] =
    "htw/alaa/iot2026/nano-01/commands/telemetry";
#endif
