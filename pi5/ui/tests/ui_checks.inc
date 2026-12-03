/* Optional native UI checks and snapshot fixtures; excluded from production. */
void scb_ui_preview_setup(int mode) {
    /* 仅供离线版式渲染，不向后台发送设置。 */
    if(!bridge.disabled || mode < 0 || mode > 2) return;
    config.mode = mode;
    scb_ui_show(UI_SETUP);
}
void scb_ui_preview_feedback(UiScreen screen, int state) {
    /* 只供 --snapshots 的隔离预览，模拟数据绝不进入正常应用或真实数据库。 */
    if(bridge.disabled && screen == UI_DIAGNOSTICS) {
        bridge.connected=true; bridge.last_state=lv_tick_get(); config.selected_square=28;
        snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000010000000\",\"scan_timing\":{\"frame_us\":10000,\"debounce_us\":10000},\"scan_round_trip_ms\":2,\"debounce_records\":[{\"frame\":101,\"raw\":\"0000000010000000\",\"stable\":\"0000000000000000\",\"count\":1,\"need\":2,\"updated\":0,\"known\":1},{\"frame\":102,\"raw\":\"0000000010000000\",\"stable\":\"0000000010000000\",\"count\":2,\"need\":2,\"updated\":1,\"known\":1}]}");
        scb_ui_show(screen); return;
    }
    if(!bridge.disabled || (screen!=UI_CUSTOM_EDITOR && screen!=UI_BOARD_SETUP)) return;
    position.custom=true;
    position_load("K6k/8/8/8/8/8/P7/6N1 w - - 0 1");
    snprintf(position.message,sizeof(position.message),"Preview fixture / simulated sensor data.");
    uint64_t expected=(UINT64_C(1)<<56)|(UINT64_C(1)<<63)|(UINT64_C(1)<<8)|(UINT64_C(1)<<6);
    uint64_t mask=state==2 ? (expected & ~(UINT64_C(1)<<8))|(UINT64_C(1)<<27):expected;
    bridge.connected=true; bridge.last_state=lv_tick_get();
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":%s,\"board\":\"%016" PRIX64 "\",\"message\":\"Preview fixture / simulated sensor data.\"}",state ? "true":"false",mask);
    scb_ui_show(screen);
}
void scb_ui_write_hotspots(FILE *out) {
    fputc('[', out);
    bool first = true;
    for(unsigned i = 0; i < hit_count; ++i) {
        Hit *hit = &hits[i];
        if(!hit->target) continue;
        lv_area_t a;
        lv_obj_get_coords(hit->obj, &a);
        if(!first) fputc(',', out);
        first = false;
        fprintf(out, "{\"id\":\"%s\",\"target\":\"%s\",\"x\":%d,\"y\":%d,\"w\":%d,\"h\":%d,\"disabled\":%s}",
                hit->id, hit->target, (int)a.x1, (int)a.y1, (int)(a.x2-a.x1+1), (int)(a.y2-a.y1+1),
                lv_obj_has_state(hit->obj, LV_STATE_DISABLED) ? "true" : "false");
    }
    fputc(']', out);
}
static bool press(const char *id) {
    for(unsigned i = 0; i < hit_count; ++i) {
        if(!strcmp(hits[i].id, id)) {
            lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
            return true;
        }
    }
    fprintf(stderr, "Missing UI action: %s\n", id);
    return false;
}
static bool label_bounds(lv_obj_t *parent) {
    lv_area_t bounds;
    lv_obj_get_coords(parent, &bounds);
    for(uint32_t i = 0; i < lv_obj_get_child_count(parent); ++i) {
        lv_obj_t *child = lv_obj_get_child(parent, i);
        if(lv_obj_check_type(child, &lv_label_class) && lv_label_get_text(child)[0]) {
            lv_area_t a;
            lv_obj_get_coords(child, &a);
            if(a.x1 < bounds.x1 || a.x2 > bounds.x2 ||
               (!lv_obj_has_flag(parent, LV_OBJ_FLAG_SCROLLABLE) && (a.y1 < bounds.y1 || a.y2 > bounds.y2))) {
                fprintf(stderr, "Text outside parent: %s\n", lv_label_get_text(child));
                return false;
            }
        }
        if(!label_bounds(child)) return false;
    }
    return true;
}
static bool motor_navigation_test(void) {
    /* Native widgets with synthetic state only: never connect/drive hardware. */
    char saved_state[sizeof(bridge.state)], saved_error[sizeof(bridge.error)];
    char saved_notice[sizeof(local_notice)];
    memcpy(saved_state,bridge.state,sizeof(saved_state));
    memcpy(saved_error,bridge.error,sizeof(saved_error));
    memcpy(saved_notice,local_notice,sizeof(saved_notice));
    bool saved_connected=bridge.connected, saved_disabled=bridge.disabled;
    uint32_t saved_last_state=bridge.last_state;
    size_t saved_outgoing=bridge.outgoing_size;
    const char *states[]={
        "{}", /* Service offline. */
        "{\"board_connected\":false}",
        "{\"board_connected\":true,\"active\":true}",
        "{\"board_connected\":true,\"paused\":true}",
        "{\"board_connected\":true,\"motion_busy\":true}",
        "{\"board_connected\":true,\"motion_active\":true}",
        "{\"board_connected\":true,\"led_diagnostics\":{\"owned\":true}}",
        "{\"board_connected\":true,\"fault\":\"LIMIT\"}",
        "{\"board_connected\":true,\"usb_busy\":true}",
        "{\"board_connected\":true,\"motor_diagnostics\":{\"phase\":\"closed\",\"status\":{\"config\":\"0\"}}}"
    };
    bridge.disabled=true; /* Prevent all IPC polling; inspect queued JSON only. */
    for(unsigned i=0;i<sizeof(states)/sizeof(states[0]);++i) {
        bridge.connected=i!=0; bridge.last_state=lv_tick_get();
        snprintf(bridge.state,sizeof(bridge.state),"%s",states[i]);
        scb_ui_show(UI_BOARD_TEST); refresh_live();
        bool entry_found=false;
        for(unsigned h=0;h<hit_count;++h) if(!strcmp(hits[h].id,"motor-test")) {
            entry_found=true;
            if(lv_obj_has_state(hits[h].obj,LV_STATE_DISABLED)) return false;
        }
        if(!entry_found || !press("motor-test") || current!=UI_MOTOR_TEST) return false;
        refresh_live();
        if(lv_obj_has_state(motor_read,LV_STATE_DISABLED) != (i!=9)) return false;
        if(!lv_obj_has_state(motor_stop,LV_STATE_DISABLED) ||
           !lv_obj_has_state(motor_authorize,LV_STATE_DISABLED)) return false;
        unsigned controls=0;
        for(unsigned h=0;h<hit_count;++h) if(!strcmp(hits[h].id,"motor-unavailable")) {
            ++controls;
            if(!lv_obj_has_state(hits[h].obj,LV_STATE_DISABLED)) return false;
        }
        if(controls!=10 || !lv_label_get_text(motor_message)[0] || !label_bounds(root())) return false;
        if(!press("motor-details") || !motor_details || current!=UI_MOTOR_TEST) return false;
        refresh_live();
        if(!strstr(lv_label_get_text(motor_details),"not read") || !label_bounds(root())) return false;
        if(!press("motor-details") || motor_details_open) return false;
        if(i==9) {
            const char *expected="{\"cmd\":\"motor_diag_enter\"}\n";
            if(bridge.outgoing_size-saved_outgoing!=strlen(expected) ||
               memcmp(bridge.outgoing+saved_outgoing,expected,strlen(expected))) return false;
        } else if(bridge.outgoing_size!=saved_outgoing) return false;
    }
    bridge.outgoing_size=saved_outgoing;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"motor_diagnostics\":{\"owned\":true,\"phase\":\"idle\",\"authorized\":true,\"confirmation_available\":true,\"status\":{\"config\":\"0\",\"test\":\"1\"},\"last_run\":{\"completed\":true}}}");
    bridge.last_state=lv_tick_get();scb_ui_show(UI_MOTOR_TEST);
    motor_prompt(0);
    if(!motor_form.panel || strcmp(lv_textarea_get_text(motor_form.input[0]),"16") || !label_bounds(root())) return false;
    motor_form_action(false);
    if(bridge.outgoing_size!=saved_outgoing || motor_form.panel) return false;
    motor_prompt(4);
    if(!motor_form.panel || strcmp(lv_textarea_get_text(motor_form.input[0]),"100") || !label_bounds(root())) return false;
    motor_form_action(false);
    if(!press("motor-details") || !motor_details) return false;
    lv_obj_send_event(motor_details,LV_EVENT_CLICKED,NULL);
    if(!motor_form.panel || !label_bounds(root())) return false;
    motor_form_action(false);
    if(bridge.outgoing_size!=saved_outgoing) return false;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"motor_diagnostics\":{\"owned\":true,\"phase\":\"idle\",\"authorized\":true,\"confirmation_available\":true,\"status\":{\"config\":\"127\",\"test\":\"1\"},\"calibrated_motion\":{\"calibration_ready\":true,\"applied\":true,\"reference_valid\":true}}}");
    bridge.last_state=lv_tick_get();refresh_live();
    lv_obj_send_event(motor_details,LV_EVENT_LONG_PRESSED,NULL);
    if(!motor_form.panel || motor_form.operation!=8 || motor_form.keyboard || !label_bounds(root())) return false;
    motor_form_action(false);
    motor_prompt(7);
    if(!motor_form.panel || !label_bounds(root())) return false;
    lv_textarea_set_text(motor_form.input[0],"a1");motor_form_action(true);
    bridge.outgoing[bridge.outgoing_size]='\0';
    if(!strstr(bridge.outgoing+saved_outgoing,"\"action\":\"reference\"")) return false;
    bridge.outgoing_size=saved_outgoing;
    motor_prompt(9);
    if(!motor_form.panel || !label_bounds(root())) return false;
    lv_textarea_set_text(motor_form.input[0],"0.1");lv_textarea_set_text(motor_form.input[1],"-0.2");
    motor_form_action(true);bridge.outgoing[bridge.outgoing_size]='\0';
    if(!strstr(bridge.outgoing+saved_outgoing,"\"delta_mm\":[0.1,-0.2]")) return false;
    bridge.outgoing_size=saved_outgoing;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"active\":true,\"mode\":\"pvc\",\"computer_move\":\"e2e4\",\"automated_movement_readiness\":{\"can_reference\":true}} ");
    scb_ui_show(UI_INSTRUCTIONS);motor_prompt(11);
    if(!motor_form.panel || motor_form.return_screen!=UI_INSTRUCTIONS || !label_bounds(root())) return false;
    lv_textarea_set_text(motor_form.input[0],"e3");motor_form_action(true);
    bridge.outgoing[bridge.outgoing_size]='\0';
    if(current!=UI_INSTRUCTIONS || !strstr(bridge.outgoing+saved_outgoing,"\"reference_square\":\"e3\"")) return false;
    bridge.outgoing_size=saved_outgoing;
    bridge.connected=saved_connected; bridge.disabled=saved_disabled;
    bridge.last_state=saved_last_state;
    memcpy(bridge.state,saved_state,sizeof(saved_state));
    memcpy(bridge.error,saved_error,sizeof(saved_error));
    memcpy(local_notice,saved_notice,sizeof(saved_notice));
    motor_details_open=false;
    scb_ui_show(UI_HOME);
    return true;
}
bool scb_ui_smoke_test(void) {
    /* The host supplies an isolated temporary database for this test. */
    if(!data_ok || player_count || selected.id) return false;
    if(!motor_navigation_test()) return false;
    if(!press("diagnostics") || current != UI_BOARD_TEST || !press("sensor-test") || current != UI_DIAGNOSTICS) return false;
    scb_ui_preview_feedback(UI_DIAGNOSTICS,2);
    if(!strstr(lv_label_get_text(sensor_evidence_label),"1/2 WAIT") ||
       !strstr(lv_label_get_text(sensor_evidence_label),"2/2 ACCEPT") || !label_bounds(root())) return false;
    bridge.connected=false; bridge.state[0]='\0'; refresh_live();
    const int corners[] = {56,63,0,7};
    {
        bool seen[64] = {false};
        for(int row = 0; row < 8; ++row) for(int col = 0; col < 8; ++col) {
            int square = diagnostic_square(row, col);
            if(square < 0 || square >= 64 || seen[square]) return false;
            seen[square] = true;
            if(lv_obj_get_x(sensor_tiles[square]) != 152+col*52 ||
               lv_obj_get_y(sensor_tiles[square]) != 390+row*52) return false;
        }
        if(diagnostic_square(0, 0) != corners[0] ||
           diagnostic_square(0, 7) != corners[1] ||
           diagnostic_square(7, 0) != corners[2] ||
           diagnostic_square(7, 7) != corners[3]) return false;
        /* 点击旋转后的左上格，仍须选中其真正逻辑坐标。 */
        lv_obj_send_event(sensor_tiles[corners[0]], LV_EVENT_CLICKED, NULL);
        if(config.selected_square != corners[0] || !label_bounds(root())) return false;
    }
    if(!press("back") || current != UI_BOARD_TEST || !press("back") || current != UI_HOME) return false;
    if(!press("new-game") || current != UI_SETUP) return false;
    if(!press("mode-computer") || config.mode != 1) return false;
    unsigned guidance_count = 0;
    for(unsigned i = 0; i < hit_count; ++i) if(hits[i].action == A_GUIDANCE) {
        if(hits[i].value != 2) return false;
        ++guidance_count;
    }
    if(guidance_count != 1 || config.human_guidance || config.automated_movement) return false;
    if(!press("setup-automated-movement") || !config.automated_movement || config.human_guidance) return false;
    if(!press("setup-guidance-human") || !config.human_guidance || !press("side-black") || !config.human_guidance) return false;
    lv_refr_now(NULL);
    if(!config.automated_movement || !label_bounds(root()) || !press("side-white") || !press("setup-guidance-human") || config.human_guidance) return false;
    if(!press("setup-automated-movement") || config.automated_movement) return false;
    if(!press("mode-pvp") || config.guidance[0] || config.guidance[1]) return false;
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action == A_AUTOMATED_MOVEMENT) return false;
    if(!press("setup-guidance") || !config.guidance[0] || config.guidance[1]) return false;
    if(!press("setup-guidance-black") || !config.guidance[0] || !config.guidance[1]) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("setup-guidance") || config.guidance[0] || !config.guidance[1]) return false;
    if(!press("setup-guidance-black") || config.guidance[0] || config.guidance[1] || !press("mode-computer")) return false;
    if(!press("clock-five") || config.minutes != 5) return false;
    if(!press("choose-white") || current != UI_PROFILES) return false;
    if(!press("create-player") || !name_input) return false;
    lv_textarea_set_text(name_input, "   ");
    if(!press("save-player") || current != UI_PLAYER_EDITOR || !lv_label_get_text(form_error)[0]) return false;
    lv_textarea_set_text(name_input, "UI test player");
    if(!press("save-player") || current != UI_PROFILES || strcmp(selected.name, "UI test player")) return false;
    int64_t id = selected.id;
    if(!press("rename-player") || !name_input) return false;
    lv_textarea_set_text(name_input, "Renamed test player");
    if(!press("save-player") || strcmp(selected.name, "Renamed test player")) return false;
    char path[sizeof(database_path)];
    snprintf(path, sizeof(path), "%s", database_path);
    scb_ui_shutdown();
    scb_ui_init(path);
    if(selected.id != id || strcmp(selected.name, "Renamed test player")) return false;
    if(!press("players") || !press("delete-player") || !press("cancel-delete") || player_count != 1) return false;
    if(!press("delete-player") || !press("confirm-delete") || selected.id || player_count) return false;
    for(int i = 0; i < 6; ++i) {
        char name[25];
        snprintf(name, sizeof(name), "Long player name %07d", i);
        if(!player_store_create(&store, name)) return false;
    }
    scb_ui_show(UI_PROFILES);
    if(row_count != 4 || !press("next-players") || page_offset != 4 || row_count != 2) return false;
    if(!press("select-player") || selected.id != rows[0].id) return false;
    if(!press("previous-players") || page_offset) return false;
    if(!press("delete-player")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("cancel-delete")) return false;
    for(int i = 0; i < UI_SCREEN_COUNT; ++i) {
        scb_ui_show((UiScreen)i);
        lv_refr_now(NULL);
        if(!label_bounds(root())) return false;
        for(unsigned j = 0; j < hit_count; ++j) {
            lv_area_t a;
            lv_obj_get_coords(hits[j].obj, &a);
            if(a.x1 < 0 || a.y1 < 0 || a.x2 >= 720 || a.y2 >= 1280) return false;
        }
        if(scb_ui_quit_requested() || !press("quit-game") || !scb_ui_quit_requested()) return false;
        quit_requested = false;
    }
    scb_ui_show(UI_SETUP);
    if(!press("mode-coach") || config.coach[0] != -1 || config.coach[1] != -1) return false;
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action == A_AUTOMATED_MOVEMENT) return false;
    if(!press("prepare") || current != UI_SETUP || !strstr(lv_label_get_text(status_label), "each choose")) return false;
    if(!press("coach-white-on") || !press("coach-black-off") || config.coach[0] != 1 || config.coach[1] != 0) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 仅在隔离测试里注入长名字、长说明和占用，检查有数据时的版式。 */
    bridge.connected = true;
    bridge.last_state = lv_tick_get();
    snprintf(bridge.state, sizeof(bridge.state), "{\"active\":true,\"board_connected\":true,\"board_known\":true,\"board\":\"FFFF00000000FFFF\",\"expected_board\":\"FFFF00000000FFFF\",\"guidance\":true,\"white\":\"Long player name 12345678\",\"black\":\"Another long player name\",\"fen\":\"8/8/8/8/8/8/8/8 w - - 0 1\",\"computer_move\":\"b7a8q\",\"computer_action\":{\"move\":\"b7a8q\",\"replacement\":\"queen\",\"steps\":[\"Remove the opponent's piece from a8.\",\"Move your piece from b7 to a8.\",\"Replace the pawn on a8 with a queen of the same color.\",\"Confirm the replacement below after placing it.\"]}}");
    const UiScreen populated[] = {UI_GAME, UI_DIAGNOSTICS, UI_INSTRUCTIONS};
    for(unsigned i = 0; i < sizeof(populated)/sizeof(populated[0]); ++i) {
        scb_ui_show(populated[i]);
        lv_refr_now(NULL);
        if(!label_bounds(root())) return false;
    }
    /* Instructions must expose capture actions and refresh them without changing the move. */
    snprintf(bridge.state,sizeof(bridge.state),"{\"active\":true,\"board_connected\":true,\"board_known\":true,\"computer_move\":\"e7e4\",\"computer_action\":{\"steps\":[\"Remove the opponent's piece from e4.\",\"Move your piece from e7 to e4.\"],\"additional_action_status\":\"Capture: e4 is occupied. Remove that piece, then move e7 to e4.\"}}");
    bridge.last_state=lv_tick_get(); scb_ui_show(UI_INSTRUCTIONS); lv_refr_now(NULL);
    if(!additional_action_label || !strstr(lv_label_get_text(additional_action_label),"e4 is occupied") || !label_bounds(root())) return false;
    snprintf(bridge.state,sizeof(bridge.state),"{\"active\":true,\"computer_move\":\"e7e4\",\"computer_action\":{\"additional_action_status\":\"e4 is empty. Continue: move e7 to e4.\"}}");
    bridge.last_state=lv_tick_get(); refresh_live();
    if(current!=UI_INSTRUCTIONS || !strstr(lv_label_get_text(additional_action_label),"e4 is empty")) return false;
    /* 对局恢复指引必须保留坐标；长列表在状态卡片内滚动，不能被截成省略号。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"active\":true,\"restore\":true,\"board_connected\":true,\"board_known\":true,\"message\":\"Illegal move. Restore the last accepted position.\",\"board_correction\":{\"text\":\"b7: missing piece - place a piece on b7.\\nc6: unexpected piece - remove the piece from c6.\"}}");
    bridge.last_state=lv_tick_get();
    scb_ui_show(UI_GAME);
    lv_refr_now(NULL);
    if(!strstr(lv_label_get_text(status_label),"b7: missing piece") ||
       !strstr(lv_label_get_text(status_label),"c6: unexpected piece") ||
       lv_label_get_long_mode(status_label)!=LV_LABEL_LONG_WRAP ||
       !lv_obj_has_flag(lv_obj_get_parent(status_label),LV_OBJ_FLAG_SCROLLABLE) || !label_bounds(root())) return false;
    /* Diagnostic page guards and logical board corners, software fixture only. */
    scb_ui_show(UI_LED_TEST);
    for(int i=0; i<3; ++i) if(!lv_obj_has_state(led_entry[i], LV_STATE_DISABLED)) return false;
    snprintf(bridge.state, sizeof(bridge.state), "{\"board_connected\":true,\"led_diagnostics\":{\"owned\":false}}");
    bridge.last_state = lv_tick_get();
    scb_ui_show(UI_LED_MANUAL);
    for(int row=0; row<8; ++row) for(int col=0; col<8; ++col) {
        int index=diagnostic_square(row, col);
        if(lv_obj_get_x(led_tiles[index]) != 112+col*62 || lv_obj_get_y(led_tiles[index]) != 400+row*62) return false;
        char square[3]={(char)('a'+col),(char)('8'-row),0};
        if(strcmp(lv_label_get_text(lv_obj_get_child(led_tiles[index],0)), square)) return false;
    }
    scb_ui_show(UI_LED_TEST);
    for(int i=0; i<3; ++i) if(lv_obj_has_state(led_entry[i], LV_STATE_DISABLED)) return false;
    if(!press("back") || current != UI_BOARD_TEST || !press("back") || current != UI_HOME) return false;
    /* Custom editor and sensing must share all 64 screen positions and click mappings. */
    position_load("8/8/8/8/8/8/8/8 w - - 0 1");
    scb_ui_show(UI_CUSTOM_EDITOR);
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row, col);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(custom_tiles[q])!=128+col*58 || lv_obj_get_y(custom_tiles[q])!=396+row*58) return false;
        position.piece=5;
        lv_obj_send_event(custom_tiles[q],LV_EVENT_CLICKED,NULL);
        if(position.cells[index]!='P') return false;
        if(lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=128+col*58 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=396+row*58) return false;
        position.piece=12;
        lv_obj_send_event(custom_tiles[q],LV_EVENT_CLICKED,NULL);
        if(position.cells[index]!='.') return false;
    }
    /* Draft e2 expected, but sensed a1: both missing and unexpected squares get borders. */
    position.cells[52]='P'; position_build();
    bridge.connected=true; bridge.last_state=lv_tick_get();
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\",\"expected_board\":\"0000000000000001\"}");
    scb_ui_show(UI_CUSTOM_EDITOR);
    for(int q=0;q<64;++q)
        if(lv_obj_get_style_border_width(custom_tiles[q],0)!=((q==0 || q==12) ? 3:0)) return false;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000001000\"}");
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    if(!strstr(lv_label_get_text(status_label),"matches the target")) return false;
    const char *unavailable[]={
        "{\"board_connected\":false,\"board_known\":true,\"board\":\"0000000000000000\"}",
        "{\"board_connected\":true,\"board_known\":false,\"board\":\"0000000000000000\"}",
        "{\"board_connected\":true,\"board_known\":true,\"board\":\"invalid\"}"};
    for(unsigned i=0;i<sizeof(unavailable)/sizeof(unavailable[0]);++i) {
        snprintf(bridge.state,sizeof(bridge.state),"%s",unavailable[i]); refresh_live();
        if(!strstr(lv_label_get_text(status_label),"unavailable")) return false;
        for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    }
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000000\"}");
    refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[12],0)!=3) return false;
    bridge.last_state=lv_tick_get()-3000; refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[12],0) || !strstr(lv_label_get_text(status_label),"unavailable")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 后续摆棋页也必须复用同一映射和红框，而不只是编辑页。 */
    position.custom=true;
    bridge.last_state=lv_tick_get();
    scb_ui_show(UI_BOARD_SETUP);
    if(setup_expected!=(UINT64_C(1)<<12)) return false;
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row, col);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(setup_tiles[q])!=144+col*54 || lv_obj_get_y(setup_tiles[q])!=390+row*54 ||
           lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=144+col*54 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=390+row*54) return false;
        if(lv_obj_get_style_border_width(setup_tiles[q],0)!=(q==12 ? 3:0)) return false;
    }
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\"}");
    refresh_live();
    for(int q=0;q<64;++q)
        if(lv_obj_get_style_border_width(setup_tiles[q],0)!=((q==0 || q==12) ? 3:0)) return false;
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000001000\"}");
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    /* 断线和过期的旧占用均不得继续显示红框。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"board_connected\":false,\"board_known\":false}"); refresh_live();
    if(!strstr(lv_label_get_text(status_label),"unavailable")) return false;
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    /* 重连时比较最后接受的局面，不误用仍在编辑的草稿。 */
    snprintf(bridge.state,sizeof(bridge.state),"{\"active\":true,\"board_connected\":true,\"board_known\":true,\"board\":\"0000000000000001\",\"fen\":\"8/8/8/8/8/8/8/K7 w - - 0 1\"}");
    scb_ui_show(UI_BOARD_SETUP);
    if(setup_expected!=1 || !config.reconnecting) return false;
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    /* 历史回放也使用传感器页映射，但绝不操作实物或修改历史。 */
    scb_ui_show(UI_REVIEW);
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int q=diagnostic_square(row, col);
        int index=(7-q/8)*8+q%8;
        if(lv_obj_get_x(lv_obj_get_parent(piece_images[index]))!=64+col*74 ||
           lv_obj_get_y(lv_obj_get_parent(piece_images[index]))!=330+row*74) return false;
    }
    lv_refr_now(NULL);
    if(!label_bounds(root())) return false;
    puts("PASS: custom editor/sensor alignment, all 64 clicks, live draft mismatch borders and unavailable data.");
    puts("PASS: SQLite player creation, validation, rename, reopen, selection, delete confirmation and page bounds.");
    return true;
}

/* Full native-widget exercise against a separately started, isolated test service. */
static bool wait_json(const char *document, const char *path, const char *expected) {
    uint32_t started = lv_tick_get();
    while((uint32_t)(lv_tick_get() - started) < 8000) {
        scb_ui_tick();
        lv_timer_handler();
        char value[128];
        if(ui_json_text(&bridge, document, path, value, sizeof(value)) && !strcmp(value, expected)) return true;
        struct timespec delay = {0, 5000000};
        nanosleep(&delay, NULL);
    }
    fprintf(stderr, "Service UI test timed out: %s=%s. Reply: %s\nState: %s\n", path, expected, document, bridge.state);
    return false;
}
bool scb_ui_service_test(void) {
    if(!wait_json(bridge.state, "$.type", "state")) return false;
    if(!press("players") || !press("create-player")) return false;
    lv_textarea_set_text(name_input, "Alpha integration");
    if(!press("save-player") || !press("create-player")) return false;
    lv_textarea_set_text(name_input, "Beta integration");
    if(!press("save-player") || !press("use-player")) return false;
    if(!press("choose-black") || !press("select-player") || !press("use-player")) return false;
    if(!press("clock-none") || !press("prepare") || current != UI_BOARD_SETUP) return false;
    if(!wait_json(bridge.state, "$.ports[0].description", "Configured board port")) return false;
    if(!press("connect-board") || !wait_json(bridge.state, "$.board_known", "1")) return false;
    /* A periodic scan may still be completing, so wait before requesting the check. */
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("check-position")) return false;
    if(!wait_json(bridge.state, "$.ready", "1") || !press("verify-pieces") || !press("start-game")) return false;
    if(!wait_json(bridge.state, "$.active", "1") || current != UI_GAME) return false;
    if(!wait_json(bridge.state, "$.last_move", "e2e4")) return false;
    char accepted_fen[128];
    if(!ui_json_text(&bridge, bridge.state, "$.fen", accepted_fen, sizeof(accepted_fen))) return false;
    if(!press("view-position") || !wait_json(bridge.review, "$.move", "e2e4")) return false;
    if(!press("back") || current != UI_GAME) return false;
    if(!press("pause") || !wait_json(bridge.state, "$.paused", "1")) return false;
    /* 棋盘测试复用串口；进入、扫描和返回不更改已接受的对局。 */
    if(!press("back") || !press("diagnostics") || !press("sensor-test") || current != UI_DIAGNOSTICS) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("scan-board")) return false;
    if(!wait_json(bridge.state, "$.scan_timing.frame_us", "10000")) return false;
    if(!wait_json(bridge.state,"$.debounce_records[1].count","2") ||
       !strstr(lv_label_get_text(sensor_evidence_label),"1/2 WAIT") ||
       !strstr(lv_label_get_text(sensor_evidence_label),"2/2 ACCEPT")) return false;
    if(strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[28], 0)), "O")) return false;
    if(strcmp(lv_label_get_text(lv_obj_get_child(sensor_tiles[12], 0)), "")) return false;
    if(!state_flag("$.active") || !state_flag("$.paused")) return false;
    if(!press("back") || !press("back") || !press("continue-game") || current != UI_GAME || !state_flag("$.paused")) return false;
    /* Black is now to move. White's independent preference must not affect it. */
    if(!press("game-guidance") || !wait_json(bridge.state, "$.guidance_white", "1") || state_flag("$.guidance")) return false;
    if(!press("game-guidance") || !wait_json(bridge.state, "$.guidance_white", "0")) return false;
    if(!press("game-guidance-black") || !wait_json(bridge.state, "$.guidance", "1")) return false;
    if(!state_flag("$.guidance_black") || state_flag("$.guidance_white")) return false;
    if(!press("game-guidance-black") || !wait_json(bridge.state, "$.guidance", "0")) return false;
    /* 已开始的对局仍可通过连接入口断开并重新连接，不重置时钟。 */
    if(!press("game-connection") || current != UI_BOARD_SETUP || !config.reconnecting) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("connect-board")) return false;
    if(!wait_json(bridge.state, "$.board_connected", "0") || !wait_json(bridge.state, "$.usb_busy", "0")) return false;
    if(!press("connect-board") || !wait_json(bridge.state, "$.board_known", "1")) return false;
    if(!press("return-game") || current != UI_GAME || !state_flag("$.paused")) return false;
    /* Reconnection is not fault recovery: reset must be explicitly verified. */
    if(!press("back") || !press("diagnostics") || !press("sensor-test")) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("reset-fault")) return false;
    if(!wait_json(bridge.state, "$.fault", "") || !state_flag("$.paused")) return false;
    if(!press("sensor-game") || current != UI_GAME) return false;
    if(!press("pause") || !wait_json(bridge.state, "$.paused", "0")) return false;
    if(!press("end") || !press("cancel-end") || !state_flag("$.active")) return false;
    if(!press("end") || !press("confirm-end")) return false;
    if(!wait_json(bridge.history, "$.total", "1") || current != UI_HISTORY) return false;
    if(!press("review-game") || !wait_json(bridge.review, "$.total", "1")) return false;
    if(!press("next-move") || !wait_json(bridge.review, "$.move", "e2e4")) return false;
    if(!press("previous-move") || !wait_json(bridge.review, "$.ply", "0")) return false;
    if(!press("back") || current != UI_HISTORY || !press("back") || current != UI_HOME) return false;
    /* Exercise the real diagnostic socket path after ending the test game. */
    if(!press("diagnostics") || !press("led-test") || current != UI_LED_TEST) return false;
    if(!press("led-manual") || !wait_json(bridge.state, "$.led_diagnostics.known", "1") || current != UI_LED_MANUAL) return false;
    for(unsigned i=0; i<hit_count; ++i) if(hits[i].action == A_LED_COLOR && hits[i].value == 1)
        lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
    if(led_color_choice != 1) return false;
    lv_obj_send_event(led_tiles[28], LV_EVENT_CLICKED, NULL);
    if(!wait_json(bridge.state, "$.led_diagnostics.active_leds", "1")) return false;
    char pixels[80];
    ui_json_text(&bridge, bridge.state, "$.led_diagnostics.pixels", pixels, sizeof(pixels));
    if(strlen(pixels)!=64 || pixels[28]!='G') return false;
    if(!press("led-clear") || !wait_json(bridge.state, "$.led_diagnostics.active_leds", "0")) return false;
    if(!press("back") || !wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST || !press("led-auto")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle") || !press("led-start")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.running", "1") || !press("led-pause")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.paused", "1") || !press("led-resume")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.paused", "0") || !press("led-stop")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle") || !press("back")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST || !press("led-current")) return false;
    if(!wait_json(bridge.state, "$.led_diagnostics.phase", "idle")) return false;
    for(unsigned i=0; i<hit_count; ++i) if(hits[i].action == A_LED_PATTERN && hits[i].value == 0)
        lv_obj_send_event(hits[i].obj, LV_EVENT_CLICKED, NULL);
    if(!wait_json(bridge.state, "$.led_diagnostics.active_leds", "64")) return false;
    if(!press("led-stop") || !wait_json(bridge.state, "$.led_diagnostics.phase", "idle")) return false;
    if(!press("back") || !wait_json(bridge.state, "$.led_diagnostics.owned", "0")) return false;
    scb_ui_tick();
    if(current != UI_LED_TEST) return false;
    /* Verify PvC setup serialization for both selected human colors, without
     * starting another game or asking the emulator to impersonate gameplay. */
    if(!press("back") || current != UI_BOARD_TEST || !wait_json(bridge.state,"$.usb_busy","0") || !press("motor-test")) return false;
    if(!wait_json(bridge.state,"$.motor_diagnostics.phase","idle") || current != UI_MOTOR_TEST) return false;
    for(unsigned i=0;i<hit_count;++i) if(!strcmp(hits[i].id,"motor-unavailable") && !lv_obj_has_state(hits[i].obj,LV_STATE_DISABLED)) return false;
    if(!press("motor-authorize") || !wait_json(bridge.state,"$.motor_diagnostics.authorized","1") ||
       state_flag("$.motor_diagnostics.actuation_ready")) return false;
    if(!press("motor-stop") || !wait_json(bridge.state,"$.motor_diagnostics.authorized","0") ||
       !wait_json(bridge.state,"$.motor_diagnostics.safe_acknowledged","1")) return false;
    if(!press("back") || !wait_json(bridge.state,"$.motor_diagnostics.owned","0")) return false;
    scb_ui_tick();
    if(current != UI_BOARD_TEST || !press("back") || !press("new-game") || !press("mode-computer")) return false;
    if(!press("setup-automated-movement") || !config.automated_movement) return false;
    if(!press("setup-guidance-human") || !press("side-black") || !config.human_guidance || !press("prepare")) return false;
    if(!wait_json(bridge.state, "$.mode", "pvc") || !wait_json(bridge.state, "$.human", "b") ||
       !wait_json(bridge.state, "$.guidance_human", "1") || state_flag("$.guidance_white")) return false;
    if(!state_flag("$.automated_movement") || state_flag("$.automated_movement_ready")) return false;
    if(!press("back") || !press("side-white") || !config.human_guidance || !press("prepare")) return false;
    if(!wait_json(bridge.state, "$.human", "w") || !wait_json(bridge.state, "$.guidance_white", "1") || state_flag("$.guidance_black")) return false;
    if(!press("back") || !press("setup-guidance-human") || !press("prepare") || !wait_json(bridge.state, "$.guidance_human", "0")) return false;
    /* The PTY still reports the accepted e2e4 board. Reuse that actual saved
     * position as a Custom game, with Black human to move, to exercise the
     * real Human Guidance runtime control without a computer search. */
    if(!press("back") || !press("side-black") || !press("position-custom") || !press("custom-fen")) return false;
    lv_textarea_set_text(name_input, accepted_fen);
    if(!press("fen-apply") || !wait_json(bridge.position, "$.valid", "1") ||
       current != UI_CUSTOM_EDITOR || !press("custom-continue")) return false;
    uint32_t settings_started = lv_tick_get();
    while(current != UI_SETUP && lv_tick_get() - settings_started < 3000) {
        scb_ui_tick(); struct timespec delay = {0, 5000000}; nanosleep(&delay, NULL);
    }
    if(current != UI_SETUP || !press("prepare") || !wait_json(bridge.state, "$.human", "b") ||
       !wait_json(bridge.state, "$.initial_fen", accepted_fen)) return false;
    if(!wait_json(bridge.state, "$.usb_busy", "0") || !press("check-position") ||
       !wait_json(bridge.state, "$.ready", "1") || !press("verify-pieces") || !press("start-game") ||
       !wait_json(bridge.state, "$.active", "1") || current != UI_GAME) return false;
    if(!state_flag("$.automated_movement") || state_flag("$.automated_movement_ready") || !automation_setting ||
       !strstr(lv_label_get_text(automation_notice), "Not ready")) return false;
    if(!press("game-automated-movement") || !wait_json(bridge.state, "$.automated_movement", "0") ||
       state_flag("$.guidance_human")) return false;
    if(!press("game-automated-movement") || !wait_json(bridge.state, "$.automated_movement", "1") ||
       state_flag("$.guidance_human") || state_flag("$.automated_movement_ready")) return false;
    if(!press("game-guidance-human") || !wait_json(bridge.state, "$.guidance_human", "1") ||
       !state_flag("$.guidance_black") || state_flag("$.guidance_white")) return false;
    if(!press("game-guidance-human") || !wait_json(bridge.state, "$.guidance_human", "0")) return false;
    lv_refr_now(NULL);
    if(!label_bounds(root()) || !press("end") || !press("confirm-end") ||
       !wait_json(bridge.history, "$.total", "2")) return false;
    puts("PASS: per-player PvP runtime controls and PvC human-side setup settings synchronize with the real backend.");
    puts("PASS: native LED navigation, manual selection, auto controls, capped full load and acknowledged exit (emulated MCU only).");
    puts("PASS: native UI -> Unix socket -> real rules/SQLite -> emulated serial -> accepted move -> saved replay.");
    return true;
}

/* Full native custom-position workflow, only launched with an explicit temporary
 * database/socket and a PTY emulator by custom_position_ui_tests.py. */
static bool press_action(Action action, int64_t value) {
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==action && hits[i].value==value) {
        lv_obj_send_event(hits[i].obj,LV_EVENT_CLICKED,NULL);
        return true;
    }
    return false;
}
static bool feedback_test_stage(const char *value) {
    const char *path=getenv("SCB_UI_FEEDBACK_MARKER");
    if(!path) return false;
    FILE *file=fopen(path,"w");
    if(!file) return false;
    fputs(value,file);
    return fclose(file)==0;
}
static bool wait_preset_ui(int dialog, bool library) {
    uint32_t began=lv_tick_get();
    while(lv_tick_get()-began<5000) {
        scb_ui_tick();lv_timer_handler();
        if(position.preset_dialog==dialog && !position.preset_pending &&
           (!library || (current==UI_POSITION_PRESETS && !position.preset_loading &&
             ui_json_int(&bridge,bridge.presets,"$.request_id",-1)==(int64_t)position.preset_request_id &&
             ui_json_int(&bridge,bridge.presets,"$.success",0)))) {
            lv_refr_now(NULL);
            return label_bounds(root());
        }
        struct timespec delay={0,5000000};nanosleep(&delay,NULL);
    }
    fprintf(stderr,"Preset UI timeout: dialog=%d state=%s\n",position.preset_dialog,bridge.presets);
    return false;
}
bool scb_ui_custom_service_test(void) {
    if(!wait_json(bridge.state,"$.type","state") || position.custom || !press("new-game")) return false;
    if(!press("position-custom") || current!=UI_CUSTOM_EDITOR || !press("custom-presets")) return false;
    if(!wait_json(bridge.presets,"$.section","builtin") || !press_action(A_PRESET_LOAD,1) || current!=UI_CUSTOM_EDITOR) return false;
    const char *knight="K6k/8/8/8/8/8/P7/6N1 w - - 0 1";
    if(strcmp(position.fen,knight)) return false;
    // Save before connecting the PTY board: neither occupancy nor a game is needed.
    if(state_flag("$.board_connected") || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Saved Knight");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || current!=UI_CUSTOM_EDITOR ||
       !strstr(position.message,"Preset saved") || state_flag("$.board_connected")) return false;
    if(!press("custom-presets") || !wait_preset_ui(0,true)) return false;
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==A_PRESET_RENAME || hits[i].action==A_PRESET_DELETE) return false;
    if(!press("presets-user") || !wait_preset_ui(0,true) || ui_json_int(&bridge,bridge.presets,"$.total",0)!=1) return false;
    if(!press_action(A_PRESET_RENAME,0) || !wait_preset_ui(2,false)) return false;
    lv_textarea_set_text(name_input,"Renamed Knight");
    if(!press("preset-submit") || !wait_preset_ui(0,true)) return false;
    if(!press_action(A_PRESET_DELETE,0) || !wait_preset_ui(3,false) || !press("preset-cancel")) return false;
    if(!press_action(A_PRESET_LOAD,0) || strcmp(position.fen,knight)) return false;
    // Editing a loaded preset and Save as Preset always creates a new entry.
    if(!press_action(A_CUSTOM_PIECE,5) || !press_action(A_CUSTOM_SQUARE,40) ||
       !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Edited Practice");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || !press("custom-presets") || !wait_preset_ui(0,true)) return false;
    if(ui_json_int(&bridge,bridge.presets,"$.total",0)!=2 || !press_action(A_PRESET_DELETE,1) || !wait_preset_ui(3,false)) return false;
    if(!press("preset-submit") || !wait_preset_ui(0,true) || ui_json_int(&bridge,bridge.presets,"$.total",0)!=1) return false;
    if(!press_action(A_PRESET_LOAD,0) || strcmp(position.fen,knight)) return false;
    char port[512];
    if(!getenv("SCB_SERIAL_PORT") || !ui_json_quote(&bridge,getenv("SCB_SERIAL_PORT"),port,sizeof(port)) ||
       !command("{\"cmd\":\"connect\",\"port\":%s}",port) || !wait_json(bridge.state,"$.board_known","1") ||
       !wait_json(bridge.state,"$.usb_busy","0")) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    /* 从 PTY MCU 经后台/socket 注入变化，验证真实刷新会点亮和清除红框。 */
    char baseline[20], mismatch[20];
    if(!ui_json_text(&bridge,bridge.state,"$.board",baseline,sizeof(baseline))) return false;
    snprintf(mismatch,sizeof(mismatch),"%016" PRIX64,(uint64_t)(strtoull(baseline,NULL,16)^UINT64_C(1)));
    if(!feedback_test_stage("mismatch") || !wait_json(bridge.state,"$.board",mismatch)) return false;
    refresh_live();
    if(lv_obj_get_style_border_width(custom_tiles[0],0)!=3) return false;
    if(!feedback_test_stage("restore") || !wait_json(bridge.state,"$.board",baseline)) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(custom_tiles[q],0)) return false;
    if(!press_action(A_CUSTOM_PIECE,1) || !press_action(A_CUSTOM_SQUARE,56) ||
       lv_obj_get_style_border_width(custom_tiles[0],0)!=3) return false;
    if(!press_action(A_CUSTOM_PIECE,12) || !press_action(A_CUSTOM_SQUARE,56) ||
       lv_obj_get_style_border_width(custom_tiles[0],0) || strcmp(position.fen,knight)) return false;
    // Clear, place, replace, erase and restore through actual native widgets.
    if(!press("custom-clear")) return false;
    const int cells[]={0,48,62,7}, choices[]={0,5,4,6};
    for(int i=0;i<4;++i)
        if(!press_action(A_CUSTOM_PIECE,choices[i]) || !press_action(A_CUSTOM_SQUARE,cells[i])) return false;
    if(strcmp(position.fen,knight)) return false;
    if(!press_action(A_CUSTOM_PIECE,1) || !press_action(A_CUSTOM_SQUARE,62) || position.cells[62]!='Q') return false;
    if(!press_action(A_CUSTOM_PIECE,12) || !press_action(A_CUSTOM_SQUARE,62) || position.cells[62]!='.') return false;
    if(!press_action(A_CUSTOM_PIECE,4) || !press_action(A_CUSTOM_SQUARE,62) || strcmp(position.fen,knight)) return false;
    /* Removed controls must not remain as invisible hit targets. */
    for(unsigned i=0;i<hit_count;++i)
        if(!strcmp(hits[i].id,"custom-white") || !strcmp(hits[i].id,"custom-black") ||
           !strcmp(hits[i].id,"custom-standard") || !strcmp(hits[i].id,"custom-advanced")) return false;
    if(!press("custom-fen")) return false;
    lv_textarea_set_text(name_input,"invalid FEN");
    if(!press("fen-apply") || !wait_json(bridge.position,"$.valid","0") || current!=UI_FEN_IMPORT || strcmp(position.fen,knight)) return false;
    lv_textarea_set_text(name_input,knight);
    if(!press("fen-apply") || !wait_json(bridge.position,"$.valid","1")) return false;
    scb_ui_tick();
    if(current!=UI_CUSTOM_EDITOR || !position.valid || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Imported Practice");
    if(!press("preset-submit") || !wait_preset_ui(0,false) || !press("custom-save-preset") || !wait_preset_ui(1,false)) return false;
    lv_textarea_set_text(name_input,"Renamed Knight");
    if(!press("preset-submit") || !wait_json(bridge.presets,"$.success","0") || position.preset_dialog!=1) return false;
    if(!strstr(lv_label_get_text(position.preset_error),"already exists") || !press("preset-cancel")) return false;
    if(!press("custom-continue")) return false;
    // wait_json may find the previous valid reply; wait for the actual route.
    uint32_t began=lv_tick_get();
    while(current!=UI_SETUP && lv_tick_get()-began<3000) { scb_ui_tick(); struct timespec d={0,5000000}; nanosleep(&d,NULL); }
    if(current!=UI_SETUP || !press("choose-white") || !press_action(A_SELECT,1) || !press("use-player")) return false;
    if(!press("choose-black") || !press_action(A_SELECT,2) || !press("use-player") || !press("clock-five")) return false;
    if(!press("setup-guidance") || !config.guidance[0] || config.guidance[1]) return false;
    if(!press("prepare") || current!=UI_BOARD_SETUP || !wait_json(bridge.state,"$.starting_position","custom")) return false;
    if(!wait_json(bridge.state,"$.setup_leds.active","1")) return false;
    if(!wait_json(bridge.state,"$.guidance_white","1") || state_flag("$.guidance_black")) return false;
    refresh_live();
    for(int q=0;q<64;++q) if(lv_obj_get_style_border_width(setup_tiles[q],0)) return false;
    if(!press("required-pieces") || current!=UI_REQUIRED_PIECES ||
       !wait_json(bridge.state,"$.setup_leds.active","0") || !press("pieces-next") || !press("back")) return false;
    if(!wait_json(bridge.state,"$.setup_leds.active","1")) return false;
    if(!wait_json(bridge.state,"$.board_known","1") || !wait_json(bridge.state,"$.usb_busy","0")) return false;
    if(!press("check-position") || !wait_json(bridge.state,"$.ready","1") || !press("verify-pieces") || !press("start-game")) return false;
    if(!wait_json(bridge.state,"$.last_move","g1f3") || current!=UI_GAME) return false;
    if(state_flag("$.setup_leds.active")) return false;
    if(!press("end") || !press("confirm-end") || !wait_json(bridge.history,"$.total","1")) return false;
    if(!press("review-game") || !wait_json(bridge.review,"$.fen",knight)) return false;
    if(!press("next-move") || !wait_json(bridge.review,"$.move","g1f3")) return false;
    puts("PASS: native Custom Mode preset/edit/FEN -> physical occupancy fixture -> real rules/SQLite -> saved custom replay (PTY only).");
    return true;
}
