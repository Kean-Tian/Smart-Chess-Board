static void button_value(lv_obj_t *, const char *);
/* Read-only framework; no UI control can enable unverified actuators. */
static lv_obj_t *motor_summary, *motor_message, *motor_authorize, *motor_stop;
static int motor_pending_screen = -1;
static void motor_test_page(void) {
    shell("Motor & Magnet Test", "Isolated status / explicit STOP / no automatic actuation.");
    motor_summary = text(root(), "Reading controller status...", 32, 270, 656, 24, INK);
    lv_obj_set_height(motor_summary, 170);
    lv_obj_t *messages = box(root(),32,450,656,100,PAPER,0);
    lv_obj_add_flag(messages,LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_set_scroll_dir(messages,LV_DIR_VER);
    motor_message = text(messages,"",0,0,656,20,MUTED);
    lv_obj_set_height(motor_message,LV_SIZE_CONTENT);
    lv_label_set_long_mode(motor_message,LV_LABEL_LONG_WRAP);
    motor_authorize = button(root(), "Authorize future tests: OFF", 32, 560, 656, 64, false,
                             "motor-authorize", A_MOTOR_AUTHORIZE, 0, NULL);
    lv_obj_set_style_text_font(motor_authorize, font(20), 0);
    const char *labels[] = {"Motor A +", "Motor A -", "Motor B +", "Motor B -", "Magnet ON", "Magnet OFF",
                            "X / Y jog", "Manual reference", "Move to Square", "Single-piece transfer"};
    for(int i=0;i<10;++i) {
        lv_obj_t *control = button(root(), labels[i], 32+(i%2)*336, 640+(i/2)*72, 320, 56, false,
                                   "motor-unavailable", A_NONE, 0, NULL);
        lv_obj_set_style_text_font(control, font(20), 0);
        disable(control, true);
    }
    motor_stop = button(root(), "STOP / disable both motors and magnet", 32, 1020, 656, 80, true,
                        "motor-stop", A_MOTOR_STOP, 0, NULL);
    lv_obj_set_style_text_font(motor_stop, font(24), 0);
    text(root(), "Calibration and hardware verification are required.\nManual reference is not physical homing.\nNo actuation runs when opening this page.",
         32, 1130, 656, 20, MUTED);
}
static void refresh_motor_test(void) {
    bool owned = state_flag("$.motor_diagnostics.owned");
    bool blocked = !state_flag("$.board_connected") || state_flag("$.active") || state_flag("$.paused") ||
                   state_flag("$.motion_busy") || state_flag("$.motion_active") || state_flag("$.led_diagnostics.owned");
    char fault[128]; ui_json_text(&bridge, bridge.state, "$.fault", fault, sizeof(fault));
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==A_MOTOR_OPEN)
        disable(hits[i].obj, blocked || fault[0] || state_flag("$.usb_busy"));
    if(current != UI_MOTOR_TEST) return;
    char phase[24], message[512], position[120], calibration[24], summary[512];
    ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.phase", phase, sizeof(phase));
    ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.message", message, sizeof(message));
    ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.status.position", position, sizeof(position));
    ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.status.config", calibration, sizeof(calibration));
    snprintf(summary, sizeof(summary), "Calibration fields: %s / 127 (declarations only)\nPosition: %s\nActuation disabled: hardware/paths unverified.\nDisabling motors invalidates the reference.",
             calibration[0] ? calibration : "Unavailable",
             position[0] ? position : "Unavailable / no valid reference");
    label_value(motor_summary, summary); label_value(motor_message, message);
    button_value(motor_authorize, state_flag("$.motor_diagnostics.authorized") ? "Authorize future tests: ON" : "Authorize future tests: OFF");
    disable(motor_authorize, !owned || strcmp(phase,"idle") || state_flag("$.motor_diagnostics.closing") || fault[0] || !service_online());
    disable(motor_stop, !owned || !service_online());
}
