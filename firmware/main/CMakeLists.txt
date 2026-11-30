idf_component_register(
    SRCS "main.c" "board_bsp.c" "axp2101.c" "pcf85063.c" "sensing.c" "foodlog.c" "qmi8658.c" "crashlog.c" "exchange.c" "lvmem.c"
    INCLUDE_DIRS "."
)
# crashlog.c notes the cause of a crash before the usual handler runs.
target_link_libraries(${COMPONENT_LIB} INTERFACE "-Wl,--wrap=esp_panic_handler")
# lvmem.c is called only by the screen library, so the linker is told to keep it.
target_link_libraries(${COMPONENT_LIB} INTERFACE "-u lv_malloc_core")
