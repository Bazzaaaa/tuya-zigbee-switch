#include "led.h"

#include "hal/gpio.h"
#include "hal/tasks.h"
#include "hal/timer.h"

#include <stdio.h>

void led_init(led_t *led) {
    led_off(led);
}

void led_on(led_t *led) {
    hal_gpio_write(led->pin, led->on_high);
    led->on = 1;
    led->blink_times_left = 0;
}

void led_off(led_t *led) {
    hal_gpio_write(led->pin, !led->on_high);
    led->on = 0;
    led->blink_times_left = 0;
}

static void led_blink_handler(void *arg) {
    led_t *led = (led_t *)arg;

    if (led->blink_times_left == 0)
        return;

    if (led->on) {
        led->on = 0;
        hal_gpio_write(led->pin, !led->on_high);
        if (led->blink_times_left != LED_BLINK_FOREVER) {
            led->blink_times_left--;
        }
        hal_tasks_schedule(&led->blink_task, led->blink_time_off);
    } else {
        led->on = 1;
        hal_gpio_write(led->pin, led->on_high);
        hal_tasks_schedule(&led->blink_task, led->blink_time_on);
    }
}

void led_blink(led_t *led, uint16_t on_time_ms, uint16_t off_time_ms,
               uint16_t times) {
    // Always set new durations
    led->blink_time_on  = on_time_ms;
    led->blink_time_off = off_time_ms;

    if (led->blink_times_left != 0) {
        // If we already blinking, do not reschedule
        // to unnecessary avoid jumps in blinking pace
        led->blink_times_left = times;
        return;
    }

    hal_gpio_write(led->pin, led->on_high);
    led->on = 1;
    led->blink_times_left   = times;
    led->blink_task.handler = led_blink_handler;
    led->blink_task.arg     = led;
    hal_tasks_init(&led->blink_task);
    hal_tasks_schedule(&led->blink_task, on_time_ms);
}

uint8_t backlight_state      = 0;
uint8_t backlight_configured = 0;

static led_t *    backlight_led     = NULL;
static uint8_t    backlight_pulsing = 0;
static hal_task_t backlight_task    = { 0 };

static void backlight_restore_handler(void *arg) {
    (void)arg;
    backlight_pulsing = 0;
    if (backlight_led == NULL) {
        return;
    }
    if (backlight_state) {
        led_on(backlight_led);
    } else {
        led_off(backlight_led);
    }
}

void backlight_init(led_t *led) {
    backlight_led        = led;
    backlight_state      = 0;
    backlight_pulsing    = 0;
    backlight_configured = led != NULL ? 1 : 0;

    if (backlight_led != NULL) {
        backlight_task.handler = backlight_restore_handler;
        backlight_task.arg     = NULL;
        hal_tasks_init(&backlight_task);
        led_off(backlight_led);
    }
}

uint8_t backlight_get(void) {
    return backlight_state;
}

void backlight_set(uint8_t on) {
    if (backlight_led == NULL) {
        return;
    }
    if (backlight_pulsing) {
        hal_tasks_unschedule(&backlight_task);
        backlight_pulsing = 0;
    }
    backlight_state = on ? 1 : 0;
    if (backlight_state) {
        led_on(backlight_led);
    } else {
        led_off(backlight_led);
    }
}

void backlight_blink_on_press(void) {
    if (backlight_led == NULL || backlight_pulsing) {
        return;
    }
    // Never disturb an active blink (e.g. the "not connected" indicator).
    if (backlight_led->blink_times_left != 0) {
        return;
    }

    backlight_pulsing = 1;
    uint8_t inverted = !backlight_state;
    hal_gpio_write(backlight_led->pin,
                   inverted ? backlight_led->on_high : !backlight_led->on_high);
    backlight_led->on = inverted;

    hal_tasks_schedule(&backlight_task, BACKLIGHT_PULSE_MS);
}
