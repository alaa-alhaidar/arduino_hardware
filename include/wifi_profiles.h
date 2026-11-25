#pragma once

#include <Arduino.h>
#include <WiFi.h>
#include "project_config.h"

inline void maintainWifiProfiles() {
  static bool attempting = false;
  static bool useHotspot = false;
  static uint32_t startedAt = 0;
  constexpr uint32_t attemptTimeoutMs = 10000;

  if (WiFi.status() == WL_CONNECTED) {
    attempting = false;
    return;
  }

  const uint32_t now = millis();
  if (attempting && now - startedAt < attemptTimeoutMs) {
    return;
  }

  useHotspot = attempting && !useHotspot && WIFI_FALLBACK_SSID[0] != '\0';
  const char *ssid = useHotspot ? WIFI_FALLBACK_SSID : WIFI_SSID;
  const char *password = useHotspot ? WIFI_FALLBACK_PASSWORD : WIFI_PASSWORD;
  WiFi.setAutoReconnect(false);
  WiFi.disconnect();
  Serial.printf("WLAN-Verbindung zu %s wird aufgebaut ...\n", ssid);
  WiFi.begin(ssid, password);
  startedAt = now;
  attempting = true;
}
