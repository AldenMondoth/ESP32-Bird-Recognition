idf_component_register(SRCS "main.c"


                    "cam_handler.c"

                    "web_server.c"
                    
                    "usb_manager.c"
                    INCLUDE_DIRS "."
                    EMBED_TXTFILES "index.html"
                    REQUIRES esp_http_server esp_tinyusb esp_netif nvs_flash esp_timer esp_driver_gpio)
