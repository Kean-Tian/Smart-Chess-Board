// 屏幕程序的入口和主循环。SDL 负责开窗口、收鼠标 / 触摸 / 键盘；LVGL 负责画界面。
//
// 启动：读参数（--database、--fullscreen），初始化 LVGL 和 scb_ui，然后进入 run_window()。
// 主循环每一圈：
//   ① 取出这一圈所有输入事件交给 LVGL；窗口失去焦点时松开所有按住的操作；
//   ② scb_ui_tick()：收后台消息、按状态更新页面；
//   ③ lv_timer_handler()：LVGL 处理定时器并重绘；
//   ④ 画面有变化才复制到窗口；
//   ⑤ 休息约 5 ms。
// 这里从不等待后台（比如 Stockfish 算棋），所以界面一直能响应。
#include "scb_ui.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>
#define SDL_MAIN_HANDLED
#include <SDL.h>

static uint32_t framebuffer[SCB_UI_WIDTH * SCB_UI_HEIGHT];
static uint32_t draw_buffer[SCB_UI_WIDTH * SCB_UI_HEIGHT];
static lv_display_t *display;
static bool pixels_dirty;
// 退出时关掉界面资源。
static void cleanup(void) {
    scb_ui_shutdown();

}
// 给 LVGL 提供毫秒计时。
static uint32_t tick_ms(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (uint32_t)((uint64_t)now.tv_sec * 1000 + now.tv_nsec / 1000000);
}
static void flush_pixels(lv_display_t *d, const lv_area_t *area, uint8_t *pixels) {
    // LVGL 画好后复制到像素画布，稍后由 SDL 显示到窗口。
    int width = area->x2 - area->x1 + 1;
    for(int y = area->y1; y <= area->y2; ++y)
        memcpy(framebuffer + y * SCB_UI_WIDTH + area->x1,
               pixels + (y - area->y1) * width * 4, (size_t)width * 4);
    pixels_dirty = true;
    lv_display_flush_ready(d);
}

static bool pressed;
static int pointer_x, pointer_y;
// 告诉 LVGL 点在哪、有没有按下。
static void read_pointer(lv_indev_t *input, lv_indev_data_t *data) {
    (void)input;
    data->point.x = pointer_x; data->point.y = pointer_y;
    data->state = pressed ? LV_INDEV_STATE_PRESSED : LV_INDEV_STATE_RELEASED;
}
static void handle_pointer_event(lv_indev_t *input, const SDL_Event *event) {
    // 把鼠标或触摸转换成 LVGL 的坐标、按下和松开状态。
    if(event->type == SDL_MOUSEMOTION) {
        // SDL 已把鼠标坐标换算成界面逻辑坐标，这里直接使用
        pointer_x = event->motion.x;
        pointer_y = event->motion.y;
    } else if(event->type == SDL_MOUSEBUTTONDOWN || event->type == SDL_MOUSEBUTTONUP) {
        if(event->button.button != SDL_BUTTON_LEFT) return;
        pointer_x = event->button.x;
        pointer_y = event->button.y;
        pressed = event->type == SDL_MOUSEBUTTONDOWN;
    } else if(event->type == SDL_FINGERDOWN || event->type == SDL_FINGERMOTION || event->type == SDL_FINGERUP) {
        // 触摸坐标是 SDL 给出的 0~1 比例，乘以画面尺寸得到像素坐标
        pointer_x = (int)(event->tfinger.x * (SCB_UI_WIDTH - 1));
        pointer_y = (int)(event->tfinger.y * (SCB_UI_HEIGHT - 1));
        pressed = event->type != SDL_FINGERUP;
    } else {
        return;
    }
    // 每次按下/松开都立刻交给 LVGL，同一批里的快速点击也不会丢
    lv_indev_read(input);
}
// 循环收输入、更新状态和显示画面。
static int run_window(bool fullscreen) {
    if(SDL_Init(SDL_INIT_VIDEO | SDL_INIT_TIMER) != 0) {
        fprintf(stderr, "SDL could not open a display: %s\nRun from the Pi desktop session.\n", SDL_GetError());
        return 1;
    }
    // 触摸和鼠标分开处理，避免一次触摸被当成两次点击
    SDL_SetHint(SDL_HINT_TOUCH_MOUSE_EVENTS, "0");
    SDL_SetHint(SDL_HINT_MOUSE_TOUCH_EVENTS, "0");
    Uint32 flags = SDL_WINDOW_SHOWN | SDL_WINDOW_ALLOW_HIGHDPI;
    if(fullscreen) flags |= SDL_WINDOW_FULLSCREEN_DESKTOP;
    SDL_Window *window = SDL_CreateWindow("Smart Chess Board", SDL_WINDOWPOS_CENTERED,
        SDL_WINDOWPOS_CENTERED, fullscreen ? SCB_UI_WIDTH : 432, fullscreen ? SCB_UI_HEIGHT : 768, flags);
    if(!window) { fprintf(stderr, "%s\n", SDL_GetError()); SDL_Quit(); return 1; }
    SDL_Renderer *renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE);
    if(!renderer) { SDL_DestroyWindow(window); SDL_Quit(); return 1; }
    // 按 720×1280 逻辑画布缩放显示，并让输入坐标使用同一套尺度。
    SDL_RenderSetLogicalSize(renderer, SCB_UI_WIDTH, SCB_UI_HEIGHT);
    SDL_Texture *texture = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_ARGB8888,
        SDL_TEXTUREACCESS_STREAMING, SCB_UI_WIDTH, SCB_UI_HEIGHT);
    if(!texture) { SDL_DestroyRenderer(renderer); SDL_DestroyWindow(window); SDL_Quit(); return 1; }
    // 注册 LVGL 指针输入设备：触摸和鼠标都经过 read_pointer() 交给 LVGL
    lv_indev_t *input = lv_indev_create();
    lv_indev_set_type(input, LV_INDEV_TYPE_POINTER);
    lv_indev_set_read_cb(input, read_pointer);
    SDL_StartTextInput();
    bool running = true;
    while(running) {
        // 一轮依次处理输入、后台消息和绘图，不在这里等待 Stockfish。
        SDL_Event event;
        // ① 取出这一轮所有输入事件（不等待）
        while(SDL_PollEvent(&event)) {
            if(event.type == SDL_WINDOWEVENT) {
                pixels_dirty = true;
                // 窗口失去焦点：松开所有按住的操作，防止一直按着
                if(event.window.event==SDL_WINDOWEVENT_FOCUS_LOST || event.window.event==SDL_WINDOWEVENT_LEAVE ||
                   event.window.event==SDL_WINDOWEVENT_HIDDEN) {
                    scb_ui_release_jog();
                    pressed=false;
                    lv_indev_read(input);
                }
            }
            if(event.type == SDL_QUIT || (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE))
                running = false;
            if(event.type == SDL_TEXTINPUT) scb_ui_text_input(event.text.text);
            if(event.type == SDL_KEYDOWN) {
                if(event.key.keysym.sym == SDLK_BACKSPACE) scb_ui_backspace();
                else if(event.key.keysym.sym == SDLK_RETURN) scb_ui_submit();
                else if(event.key.keysym.sym == SDLK_v && (event.key.keysym.mod & (KMOD_CTRL | KMOD_GUI))) {
                    char *value = SDL_GetClipboardText();
                    if(value) { scb_ui_text_input(value); SDL_free(value); }
                }
            }
            handle_pointer_event(input, &event);
        }
        scb_ui_tick();  // ② 收后台消息，按状态更新页面（非阻塞）
        lv_timer_handler();  // ③ LVGL 处理定时器和重绘
        if(scb_ui_quit_requested()) running = false;
        // ④ 画面有变化才复制到窗口
        if(pixels_dirty) {
            SDL_UpdateTexture(texture, NULL, framebuffer, SCB_UI_WIDTH * 4);
            SDL_RenderClear(renderer); SDL_RenderCopy(renderer, texture, NULL, NULL); SDL_RenderPresent(renderer);
            pixels_dirty = false;
        }
        SDL_Delay(5);  // 每圈约 5 ms，CPU 不会空转
    }
    SDL_StopTextInput();
    SDL_DestroyTexture(texture); SDL_DestroyRenderer(renderer); SDL_DestroyWindow(window); SDL_Quit();
    return 0;
}

// 读取参数，启动程序。
int main(int argc, char **argv) {
    const char *database = NULL;
    bool fullscreen = false;
    for(int i = 1; i < argc; ++i) {
        if(!strcmp(argv[i], "--database") && i + 1 < argc) database = argv[++i];
        else if(!strcmp(argv[i], "--fullscreen")) fullscreen = true;
        else { fprintf(stderr, "Usage: %s [--database PATH] [--fullscreen]\n", argv[0]); return 2; }
    }
    atexit(cleanup);
    // 初始化绘图库、时间基准、显示尺寸和绘图内存。
    lv_init(); lv_tick_set_cb(tick_ms);
    display = lv_display_create(SCB_UI_WIDTH, SCB_UI_HEIGHT);
    lv_display_set_color_format(display, LV_COLOR_FORMAT_XRGB8888);
    lv_display_set_buffers(display, draw_buffer, NULL, sizeof(draw_buffer), LV_DISPLAY_RENDER_MODE_FULL);
    lv_display_set_flush_cb(display, flush_pixels);
    scb_ui_init(database);

    return run_window(fullscreen);
}
