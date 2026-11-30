/*
 * Where the screen library keeps its objects: the large external RAM.
 *
 * Internal RAM is the scarce kind here, and the drivers need whole blocks
 * of it. Left to the usual malloc, every small thing a page is made of
 * went into internal RAM: an open Settings page took some 28 KB of it and
 * left no block over 3 KB, so the card could not be lent to a computer
 * from that page. The strips the screen is drawn through are not from
 * here (board_bsp.c asks for those by name) and stay internal.
 */
#include "lvgl.h"
#include "esp_heap_caps.h"

/* External first; internal only if there is no external RAM left. */
#define LV_MEM_CAPS MALLOC_CAP_SPIRAM, MALLOC_CAP_DEFAULT

void lv_mem_init(void)
{
}

void lv_mem_deinit(void)
{
}

lv_mem_pool_t lv_mem_add_pool(void *mem, size_t bytes)
{
    LV_UNUSED(mem);
    LV_UNUSED(bytes);
    return NULL;
}

void lv_mem_remove_pool(lv_mem_pool_t pool)
{
    LV_UNUSED(pool);
}

void *lv_malloc_core(size_t size)
{
    return heap_caps_malloc_prefer(size, 2, LV_MEM_CAPS);
}

void *lv_realloc_core(void *p, size_t new_size)
{
    return heap_caps_realloc_prefer(p, new_size, 2, LV_MEM_CAPS);
}

void lv_free_core(void *p)
{
    heap_caps_free(p);
}

void lv_mem_monitor_core(lv_mem_monitor_t *mon_p)
{
    LV_UNUSED(mon_p);
}

lv_result_t lv_mem_test_core(void)
{
    return LV_RESULT_OK;
}
