idf_component_register(SRCS "main.c" "../core/dash.c" INCLUDE_DIRS "../core" REQUIRES app_update driver esp_lcd esp_adc nvs_flash esp_timer esp_pm)
target_compile_options(${COMPONENT_LIB} PRIVATE -O2 -Wno-misleading-indentation)
