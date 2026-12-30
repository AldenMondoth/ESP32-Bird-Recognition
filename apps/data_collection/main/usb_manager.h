#pragma once

#include "esp_err.h"

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Initialize TinyUSB as CDC-NCM and start DHCP server over USB.
 *
 * After initialization, ESP32-S3 is accessible at static IP: 192.168.4.1
 *
 * @return esp_err_t ESP_OK on success
 */
esp_err_t usb_manager_init(void);

#ifdef __cplusplus
}
#endif
