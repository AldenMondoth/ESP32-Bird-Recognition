#include "usb_manager.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_mac.h"
#include "esp_netif.h"
#include "esp_netif_defaults.h"
#include "tinyusb.h"
#include "tinyusb_default_config.h"
#include "tinyusb_net.h"
#include <string.h>

static const char *TAG = "USB_MGR";

static esp_netif_t *s_usb_netif = NULL;

// Callback: LwIP is finished with the received packet -> free allocated memory
static void tusb_netif_free_rx_buffer(void *h, void *buffer) {
  if (buffer) {
    free(buffer);
  }
}

// Callback: TinyUSB has received Ethernet frame from Linux host -> forward to
// LwIP
static esp_err_t tusb_netif_recv_cb(void *buffer, uint16_t len, void *ctx) {
  if (s_usb_netif && len > 0) {
    void *buf_copy = malloc(len);
    if (!buf_copy) {
      return ESP_ERR_NO_MEM;
    }
    memcpy(buf_copy, buffer, len);
    // Pass buf_copy as 4th arg so driver_free_rx_buffer frees it properly
    return esp_netif_receive(s_usb_netif, buf_copy, len, buf_copy);
  }
  return ESP_OK;
}

// Callback: LwIP sends packet out -> forward to TinyUSB NCM buffer
static esp_err_t tusb_netif_transmit_cb(void *h, void *buffer, size_t len) {
  return tinyusb_net_send_sync(buffer, len, NULL, pdMS_TO_TICKS(100));
}

esp_err_t usb_manager_init(void) {
  ESP_LOGI(TAG, "Initializing USB Network (CDC-NCM)...");

  // 1. Ensure TCP/IP stack is active
  esp_netif_init();

  // 2. Configure static IP address (192.168.4.1)
  static esp_netif_ip_info_t s_ip_info;
  s_ip_info.ip.addr = esp_ip4addr_aton("192.168.4.1");
  s_ip_info.gw.addr = esp_ip4addr_aton("192.168.4.1");
  s_ip_info.netmask.addr = esp_ip4addr_aton("255.255.255.0");

  // 3. Define the netif configuration as an Ethernet stack with DHCP Server
  esp_netif_inherent_config_t base_cfg = {.flags = ESP_NETIF_DHCP_SERVER |
                                                   ESP_NETIF_FLAG_AUTOUP,
                                          .ip_info = &s_ip_info,
                                          .if_key = "USB_NCM",
                                          .if_desc = "USB CDC-NCM Ethernet",
                                          .route_prio = 50};

  esp_netif_driver_ifconfig_t driver_cfg = {.handle = (void *)1,
                                            .transmit = tusb_netif_transmit_cb,
                                            .driver_free_rx_buffer =
                                                tusb_netif_free_rx_buffer};

  esp_netif_config_t netif_cfg = {
      .base = &base_cfg,
      .driver = &driver_cfg,
      .stack = ESP_NETIF_NETSTACK_DEFAULT_ETH // Use ETH stack, NOT Wi-Fi!
  };

  s_usb_netif = esp_netif_new(&netif_cfg);
  if (!s_usb_netif) {
    ESP_LOGE(TAG, "Failed to allocate netif instance");
    return ESP_FAIL;
  }

  // Assign MAC address to the virtual Ethernet interface
  uint8_t mac_addr[6];
  esp_read_mac(mac_addr, ESP_MAC_ETH);
  esp_netif_set_mac(s_usb_netif, mac_addr);

  // 4. Install TinyUSB driver
  const tinyusb_config_t tusb_cfg = TINYUSB_DEFAULT_CONFIG();
  ESP_ERROR_CHECK(tinyusb_driver_install(&tusb_cfg));
  // 5. Initialize TinyUSB NET class
  tinyusb_net_config_t net_cfg = {.on_recv_callback = tusb_netif_recv_cb,
                                  .free_tx_buffer = NULL,
                                  .user_context = s_usb_netif};
  memcpy(net_cfg.mac_addr, mac_addr, 6);

  ESP_ERROR_CHECK(tinyusb_net_init(&net_cfg));

  // 6. Start the interface (AUTOUP and DHCP_SERVER will activate automatically)
  esp_netif_action_start(s_usb_netif, 0, 0, 0);

  ESP_LOGI(TAG, "USB Network Ready. Device IP: 192.168.4.1");
  return ESP_OK;
}
