
#include "cam_handler.h"
#include "esp_event.h"
#include "usb_manager.h"
#include "web_server.h"

#include "esp_err.h"
#include "esp_log.h"
#include "led_strip.h"
#include "nvs_flash.h"

static const char *TAG = "main";
static led_strip_handle_t led_strip = NULL;

void turn_off_onboard_led(void) {
  // 1. Configure the LED strip
  led_strip_config_t strip_config = {
      .strip_gpio_num = 48, // Onboard LED on GPIO 48
      .max_leds = 1,        // Only 1 LED onboard
  };

  // 2. Configure RMT peripheral (10MHz resolution)
  led_strip_rmt_config_t rmt_config = {
      .resolution_hz = 10 * 1000 * 1000, // 10MHz
      .flags.with_dma = false,
  };

  // 3. Initialize and clear (turn off)
  ESP_ERROR_CHECK(
      led_strip_new_rmt_device(&strip_config, &rmt_config, &led_strip));
  ESP_ERROR_CHECK(led_strip_clear(led_strip));

  ESP_LOGI(TAG, "GPIO 48 LED turned off successfully");
}

void app_main(void) {

  esp_err_t ret = nvs_flash_init();
  if (ret == ESP_ERR_NVS_NO_FREE_PAGES ||
      ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
    ESP_ERROR_CHECK(nvs_flash_erase());
    ret = nvs_flash_init();
  }
  ESP_ERROR_CHECK(ret);

  ESP_ERROR_CHECK(esp_event_loop_create_default());

  turn_off_onboard_led();

  ESP_ERROR_CHECK(usb_manager_init());

  camera_handler_init();

  start_web_server();
}
