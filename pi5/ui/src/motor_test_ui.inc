static void button_value(lv_obj_t *, const char *);
/* Read-only framework; no UI control can enable unverified actuators. */
static lv_obj_t *motor_summary, *motor_message, *motor_authorize, *motor_stop;
static lv_obj_t *motor_read, *motor_details;
static bool motor_details_open, motor_fast, motor_held;
static int motor_mode; /* Advanced, directional hold, distance */
static double motor_cm=1.;
static const char *motor_dirs[]={"Y+","X-","X+","Y-"};
static bool motor_direction(int i) {
    return command("{\"cmd\":\"motor_diag_calibrated\",\"action\":\"%s\",\"direction\":\"%s\",\"cm\":%.9g,\"speed\":\"%s\",\"hardware_confirmed\":true}",
                   motor_mode==1 ? "hold":"distance",motor_dirs[i],motor_cm,motor_fast ? "profile":"start");
}
void scb_ui_release_jog(void) {
    if(motor_held) { motor_held=false; command("{\"cmd\":\"motor_diag_stop\"}"); }
}
static void motor_hold_event(lv_event_t *event) {
    static uint32_t last;
    lv_event_code_t code=lv_event_get_code(event);
    if(code==LV_EVENT_PRESSED && !motor_held) {
        motor_held=motor_direction((int)(intptr_t)lv_event_get_user_data(event));
        last=lv_tick_get();
    } else if(code==LV_EVENT_PRESSING && motor_held && lv_tick_elaps(last)>=100) {
        if(!service_online() || !command("{\"cmd\":\"motor_diag_hold_alive\"}")) scb_ui_release_jog();
        last=lv_tick_get();
    } else if(code==LV_EVENT_RELEASED || code==LV_EVENT_PRESS_LOST || code==LV_EVENT_DEFOCUSED) scb_ui_release_jog();
}
static int motor_pending_screen = -1;
static struct { lv_obj_t *panel,*input[4],*keyboard,*error; int operation; UiScreen return_screen; char move[8]; } motor_form;
static void motor_focus(lv_event_t *event) {
    if(motor_form.keyboard) lv_keyboard_set_textarea(motor_form.keyboard,lv_event_get_target(event));
}
static void motor_prompt(int operation) {
    if(operation==5) { command("{\"cmd\":\"motor_diag_stop\"}"); return; }
    if(motor_form.panel) return;
    bool advanced=operation>=7;
    if(operation<6 && !state_flag("$.motor_diagnostics.confirmation_available")) return;
    if(advanced && operation<13 && operation!=11 && (!state_flag("$.motor_diagnostics.authorized") || !state_flag("$.motor_diagnostics.owned"))) return;
    if(advanced && operation<13 && operation!=11 && !state_flag("$.motor_diagnostics.confirmation_available")) return;
    if(operation==11 && !state_flag("$.automated_movement_ready") && !state_flag("$.automated_movement_readiness.can_reference")) return;
    if(operation==6 && (!state_flag("$.motor_diagnostics.last_run.completed") || !state_flag("$.motor_diagnostics.owned"))) {
        label_value(motor_message,"Complete an independent A or B test first; then measure signed X/Y displacement.");return;
    }
    motor_form.operation=operation;
    motor_form.return_screen=current;
    if(operation==11) ui_json_text(&bridge,bridge.state,"$.computer_move",motor_form.move,sizeof(motor_form.move));
    motor_form.panel=box(root(),16,250,688,750,PAPER,12);
    text(motor_form.panel,operation==13 ? "Set move distance" : operation==14 ? "Align carriage and confirm automatic movement" : operation==6 ? "Record measured displacement" : operation==8 ? "Apply stored measured calibration" : advanced ? "Confirm calibrated mechanical operation" : operation==4 ? "Confirm short magnet pulse" : "Confirm one independent motor jog",16,16,656,24,INK);
    motor_form.error=text(motor_form.panel,operation==6 ?
        "Enter measured signed X/Y mm; one axis must be zero. Verify axis/direction and backlash. Saving does not enable gameplay." :
        operation==13 ? "Enter centimeters. Select a direction to move." :
        operation==14 ? "With motors OFF, align at the named square. Confirm current, clearance and cutoff. An eligible pending Stockfish move may start immediately." :
        operation==12 && state_flag("$.motor_diagnostics.calibrated_motion.positioning_only") ? "Supervised: motors OFF; align carriage at source. One piece only. Verify clear adjacent-square corridor, electrical safety and cutoff. Confirm source alignment; automatic STOP follows." :
        operation==12 ? "Confirm actual piece types/colors match the prepared FEN and the carriage reference is valid. Verify electrical safety, clearance and cutoff. No game record will change." :
        advanced ? "Use only measured stored configuration. Reference: physically align at the named square first. Confirm clearance, 1/16 mode/current and cutoff. No blind homing." :
        "Before confirming: verify actual 1/16 mode, approved current/supply, clear travel and physical cutoff. Issued pulses are not physical motion proof.",16,60,656,20,MUTED);
    lv_obj_set_height(motor_form.error,100);
    const char *labels[]={"STEP pulses","Start STEP/s","Max STEP/s (<=10000)","Acceleration STEP/s2"};
    const char *defaults[]={"16","100","200","200"};
    int count=operation==8 ? 0 : operation==9 || operation==6 ? 2 : advanced || operation==4 ? 1 : 4;
    for(int i=0;i<count;++i) {
        const char *label=operation==13 ? "Distance (cm)" : operation==6 || operation==9 ? (i ? "Signed Y (mm)" : "Signed X (mm)") : operation==12 ? "Single-piece UCI (e.g. e2e4)" : operation==11 ? "Known square; blank uses held ref" : advanced ? "Known square / target (or origin)" : operation==4 ? "Pulse duration (1..1000 ms)" : labels[i];
        int x=16+(i%2)*336,y=174+(i/2)*104;
        text(motor_form.panel,label,x,y,320,20,INK);
        lv_obj_t *input=lv_textarea_create(motor_form.panel); motor_form.input[i]=input;
        lv_obj_set_pos(input,x,y+28);lv_obj_set_size(input,320,60);
        lv_obj_set_style_text_font(input,font(24),0);
        lv_textarea_set_one_line(input,true);lv_textarea_set_max_length(input,12);
        bool square_input=operation==7 || operation==10 || operation==11 || operation==12 || operation==14;
        lv_textarea_set_accepted_chars(input,square_input ? "abcdefghinor12345678" : operation==13 ? "0123456789." : operation==6 || operation==9 ? "-0123456789." : "0123456789");
        lv_textarea_set_text(input,advanced || operation==6 ? "" : operation==4 ? "100" : defaults[i]);
        lv_obj_add_event_cb(input,motor_focus,LV_EVENT_FOCUSED,NULL);
        lv_obj_add_event_cb(input,motor_focus,LV_EVENT_CLICKED,NULL);
    }
    motor_form.keyboard=NULL;
    if(count) {
        motor_form.keyboard=lv_keyboard_create(motor_form.panel);
        lv_obj_set_align(motor_form.keyboard,LV_ALIGN_TOP_LEFT);
        lv_obj_set_pos(motor_form.keyboard,8,400);lv_obj_set_size(motor_form.keyboard,672,230);
        lv_obj_set_style_text_font(motor_form.keyboard,font(24),0);
        lv_keyboard_set_mode(motor_form.keyboard,(operation==7 || operation==10 || operation==11 || operation==12 || operation==14) ? LV_KEYBOARD_MODE_TEXT_LOWER : LV_KEYBOARD_MODE_NUMBER);
        lv_keyboard_set_textarea(motor_form.keyboard,motor_form.input[0]);
    }
    button(motor_form.panel,"Cancel",16,650,200,64,false,"motor-form-cancel",A_MOTOR_FORM,0,NULL);
    lv_obj_t *confirm=button(motor_form.panel,operation==13 ? "Set distance" : operation==6 ? "Confirm measurement & save" : "Confirm safe & run once",232,650,440,64,true,"motor-form-confirm",A_MOTOR_FORM,1,NULL);
    lv_obj_set_style_text_font(confirm,font(20),0);
}
static void motor_form_action(bool confirm) {
    if(!motor_form.panel) return;
    if(!confirm) { scb_ui_show(motor_form.return_screen); return; }
    int op=motor_form.operation,count=op==6 ? 2 : op==4 ? 1 : 4;
    if(op>=7) {
        bool queued=false;
        if(op==13) {
            const char *raw=lv_textarea_get_text(motor_form.input[0]); char *end;
            double cm=strtod(raw,&end);
            if(!*raw || *end || !isfinite(cm) || cm<=0) { label_value(motor_form.error,"Enter positive centimeters."); return; }
            motor_cm=cm; scb_ui_show(UI_MOTOR_TEST); return;
        }
        if(op==14) {
            const char *name=lv_textarea_get_text(motor_form.input[0]);
            if(strlen(name)!=2 || name[0]<'a' || name[0]>'h' || name[1]<'1' || name[1]>'8') {
                label_value(motor_form.error,"Enter the square under the carriage."); return;
            }
            queued=command("{\"cmd\":\"game_reference\",\"square\":\"%s\",\"hardware_confirmed\":true}",name);
        }
        else if(op==8) queued=command("{\"cmd\":\"motor_diag_calibrated\",\"action\":\"apply\",\"hardware_confirmed\":true}");
        else if(op==12) {
            const char *move=lv_textarea_get_text(motor_form.input[0]);
            if(strlen(move)!=4 || move[0]<'a' || move[0]>'h' || move[2]<'a' || move[2]>'h' || move[1]<'1' || move[1]>'8' || move[3]<'1' || move[3]>'8') {
                label_value(motor_form.error,"Enter a single-piece UCI move such as e2e4. No captures/promotions.");return;
            }
            queued=command("{\"cmd\":\"motor_diag_transfer\",\"move\":\"%s\",\"hardware_confirmed\":true,\"identity_confirmed\":true,\"supervised_demo\":true}",move);
        }
        else if(op==7 || op==10 || op==11) {
            const char *name=lv_textarea_get_text(motor_form.input[0]);
            if(op==11 && !*name && state_flag("$.automated_movement_ready")) {
                queued=command("{\"cmd\":\"execute_computer\",\"move\":\"%s\",\"hardware_confirmed\":true}",motor_form.move);
                if (queued) {
                    scb_ui_show(motor_form.return_screen);
                }
                return;
            }
            if(strcmp(name,"origin") && (strlen(name)!=2 || name[0]<'a' || name[0]>'h' || name[1]<'1' || name[1]>'8')) {
                label_value(motor_form.error,"Enter a1-h8; Move to Square also accepts origin.");return;
            }
            if((op==7 || op==11) && !strcmp(name,"origin")) {
                label_value(motor_form.error,"Manual reference requires an actual known square a1-h8.");return;
            }
            if(op==11) queued=command("{\"cmd\":\"execute_computer\",\"move\":\"%s\",\"reference_square\":\"%s\",\"reference_confirmed\":true,\"hardware_confirmed\":true}",motor_form.move,name);
            else queued=command("{\"cmd\":\"motor_diag_calibrated\",\"action\":\"%s\",\"square\":\"%s\",\"hardware_confirmed\":true}",op==7 ? "reference" : !strcmp(name,"origin") ? "origin" : "square",name);
        } else {
            double xy[2];
            for(int i=0;i<2;++i) {
                const char *text=lv_textarea_get_text(motor_form.input[i]);char *end;errno=0;xy[i]=strtod(text,&end);
                if(!*text || *end || errno || !isfinite(xy[i])) { label_value(motor_form.error,"Enter finite signed millimeters.");return; }
            }
            queued=command("{\"cmd\":\"motor_diag_calibrated\",\"action\":\"xy\",\"delta_mm\":[%.9g,%.9g],\"hardware_confirmed\":true}",xy[0],xy[1]);
        }
        if(queued) scb_ui_show(motor_form.return_screen);
        return;
    }
    double values[4]={0};
    for(int i=0;i<count;++i) {
        char *end; const char *value=lv_textarea_get_text(motor_form.input[i]);errno=0;
        values[i]=strtod(value,&end);
        if(!*value || *end || errno || !isfinite(values[i]) ||
           (op!=6 && (values[i]<1 || values[i]>1000000 || floor(values[i])!=values[i]))) {
            label_value(motor_form.error,"Enter finite values. Motor parameters must be positive integers.");return;
        }
    }
    bool queued;
    if(op==6) queued=command("{\"cmd\":\"motor_diag_measure\",\"dx_mm\":%.9g,\"dy_mm\":%.9g,\"confirmed\":true}",values[0],values[1]);
    else if(op==4) queued=command("{\"cmd\":\"motor_diag_run\",\"operation\":\"magnet\",\"duration_ms\":%.0f,\"hardware_confirmed\":true}",values[0]);
    else {
        int a=op<2 ? (int)values[0]*(op==1 ? -1 : 1) : 0;
        int b=op>=2 ? (int)values[0]*(op==3 ? -1 : 1) : 0;
        queued=command("{\"cmd\":\"motor_diag_run\",\"steps\":[%d,%d],\"start\":%.0f,\"maximum\":%.0f,\"acceleration\":%.0f,\"hardware_confirmed\":true}",a,b,values[1],values[2],values[3]);
    }
    if(queued) scb_ui_show(UI_MOTOR_TEST);
}
static void motor_measure_click(lv_event_t *event) { (void)event; motor_prompt(6); }
static void motor_apply_click(lv_event_t *event) { (void)event; motor_prompt(8); }

/* These conditions gate a safe hardware read/session, never page navigation.
 * Incomplete calibration intentionally does not prevent reading configuration. */
static const char *motor_read_block_reason(void) {
    if(!service_online()) return "Service disconnected: status unknown; this page remains viewable.";
    if(!state_flag("$.board_connected")) return "Board disconnected: motor/magnet states unknown. Choose a USB port and tap Connect board.";
    if(state_flag("$.active") || state_flag("$.paused")) return "Active or paused game: view only. End the game before acquiring motor diagnostics.";
    if(state_flag("$.motion_busy") || state_flag("$.motion_active")) return "Movement in progress: no new motor diagnostic session or configuration read.";
    if(state_flag("$.led_diagnostics.owned")) return "LED diagnostics owns the hardware: exit it before reading motor configuration.";
    char fault[128]; ui_json_text(&bridge, bridge.state, "$.fault", fault, sizeof(fault));
    if(fault[0]) return "Board fault latched: operations blocked. Resolve it through the existing fault recovery workflow.";
    if(state_flag("$.usb_busy")) return "USB operation in progress: wait, then use Read safe status.";
    char phase[24]; ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.phase", phase, sizeof(phase));
    if(state_flag("$.motor_diagnostics.closing") || !strcmp(phase,"stopping")) return "STOP/exit verification in progress; configuration remains viewable.";
    if(!strcmp(phase,"checking")) return "Reading safe motor status; configuration remains viewable.";
    if(!strcmp(phase,"running")) return "Bounded diagnostic running. Use STOP ALL to disable motors and magnet.";
    if(state_flag("$.motor_diagnostics.owned") && !strcmp(phase,"error")) return "Safe output verification failed. Read the diagnostic error and retry STOP after recovery.";
    return NULL;
}

static void motor_test_page(void) {
    shell("Motor & Magnet Test", "Isolated status / explicit STOP / no automatic actuation.");
    motor_authorize = motor_details = NULL;
    board_connector(250);
    motor_summary = text(root(), "Reading controller status...", 32, 318, 656, 24, INK);
    lv_obj_set_style_text_font(motor_summary,font(20),0);
    lv_obj_set_height(motor_summary, 124);
    lv_obj_t *messages = box(root(),32,450,656,100,PAPER,0);
    lv_obj_add_flag(messages,LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_set_scroll_dir(messages,LV_DIR_VER);
    motor_message = text(messages,"",0,0,656,20,MUTED);
    lv_obj_set_height(motor_message,LV_SIZE_CONTENT);
    lv_label_set_long_mode(motor_message,LV_LABEL_LONG_WRAP);
    motor_read = button(root(), "Read safe status", 32, 560, 320, 56, false,
                        "motor-read", A_MOTOR_STATUS, 0, NULL);
    lv_obj_set_style_text_font(motor_read,font(20),0);
    lv_obj_t *details_button = button(root(), motor_details_open ? "Back to controls" : "Calibration / config",
                                     368,560,320,56,false,"motor-details",A_MOTOR_DETAILS,0,NULL);
    lv_obj_set_style_text_font(details_button,font(20),0);
    if(motor_details_open) {
        lv_obj_t *panel=box(root(),32,636,656,354,PAPER,0);
        lv_obj_add_flag(panel,LV_OBJ_FLAG_SCROLLABLE);
        lv_obj_set_scroll_dir(panel,LV_DIR_VER);
        motor_details=text(panel,"",12,12,632,20,INK);
        lv_obj_set_height(motor_details,LV_SIZE_CONTENT);
        lv_obj_add_flag(motor_details,LV_OBJ_FLAG_CLICKABLE);
        lv_obj_add_event_cb(motor_details,motor_measure_click,LV_EVENT_CLICKED,NULL);
        lv_obj_add_event_cb(motor_details,motor_apply_click,LV_EVENT_LONG_PRESSED,NULL);
    } else if(motor_mode) {
        button(root(),"Manual reference",32,626,320,54,false,"reference",A_MOTOR_RUN,7,NULL);
        lv_obj_t *speed=button(root(),motor_fast ? "Speed: profile max":"Speed: start rate",368,626,320,54,false,"jog-speed",A_MOTOR_SPEED,0,NULL);
        lv_obj_set_style_text_font(speed,font(20),0);
        int y=700;
        if(motor_mode==2) {
            const int preset[]={5,10,15,20,30};
            for(int i=0;i<5;i++) {
                char caption[20]; snprintf(caption,sizeof(caption),"%g cm",preset[i]/10.);
                lv_obj_t *b=button(root(),caption,32+i*133,y,126,54,false,"distance-preset",A_MOTOR_CM,preset[i],NULL);
                lv_obj_set_style_text_font(b,font(20),0);
            }
            char caption[64]; snprintf(caption,sizeof(caption),"Distance: %.6g cm (edit)",motor_cm);
            button(root(),caption,32,y+60,656,54,false,"distance-edit",A_MOTOR_CM,0,NULL);
            y+=118;
        }
        const char *directions[]={"Up Y+","Left X-","Right X+","Down Y-"};
        const int x[]={253,32,474,253};
        for(int i=0;i<4;i++) {
            int by=y+(i==3 ? 106 : i==0 ? 0 : 55);
            lv_obj_t *b=button(root(),directions[i],x[i],by,212,60,true,"direction",A_MOTOR_DIRECTION,i,NULL);
            if(motor_mode==1) {
                lv_obj_remove_flag(b,LV_OBJ_FLAG_PRESS_LOCK);
                lv_obj_add_event_cb(b,motor_hold_event,LV_EVENT_ALL,(void *)(intptr_t)i);
            }
        }
    } else {
        motor_authorize = button(root(), "Authorize future tests: OFF", 32, 628, 656, 56, false,
                                 "motor-authorize", A_MOTOR_AUTHORIZE, 0, NULL);
        lv_obj_set_style_text_font(motor_authorize, font(20), 0);
        const char *labels[] = {"Motor A +", "Motor A -", "Motor B +", "Motor B -", "Magnet ON", "Magnet OFF",
                                "X / Y jog", "Manual reference", "Move to Square", "Single-piece transfer"};
        for(int i=0;i<10;++i) {
            lv_obj_t *control = button(root(), labels[i], 32+(i%2)*336, 700+(i/2)*60, 320, 50, false,
                                       "motor-unavailable", A_MOTOR_RUN, i==6 ? 9 : i==7 ? 7 : i==8 ? 10 : i==9 ? 12 : i, NULL);
            lv_obj_set_style_text_font(control, font(20), 0);
            disable(control, true);
        }
    }
    motor_stop = button(root(), "STOP / disable both motors and magnet", 32, 1020, 656, 80, true,
                        "motor-stop", A_MOTOR_STOP, 0, NULL);
    lv_obj_set_style_text_font(motor_stop, font(24), 0);
    const char *modes[]={"Advanced","Hold to jog","Distance"};
    for(int i=0;i<3;i++) {
        lv_obj_t *b=button(root(),modes[i],32+i*223,1110,210,54,motor_mode==i,"motor-mode",A_MOTOR_MODE,i,NULL);
        lv_obj_set_style_text_font(b,font(20),0);
    }
    text(root(),"Press direction to confirm safe current, clear travel and cutoff. Origin returns to manual reference. Hardware homing unavailable.",32,1176,656,20,MUTED);
    fault_reset_button=button(root(),"Reset fault",436,16,252,56,false,"reset-fault",A_RESET_FAULT,0,NULL);
}
static void refresh_motor_test(void) {
    bool owned = state_flag("$.motor_diagnostics.owned");
    char fault[128]; ui_json_text(&bridge, bridge.state, "$.fault", fault, sizeof(fault));
    /* Board Test's navigation button is always accessible, including offline. */
    if(current != UI_MOTOR_TEST) return;
    char phase[24], message[512], calibration[24], microsteps[24], summary[768];
    ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.phase", phase, sizeof(phase));
    ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.message", message, sizeof(message));
    ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.status.config", calibration, sizeof(calibration));
    ui_json_text(&bridge, bridge.state, "$.motor_diagnostics.status.microsteps", microsteps, sizeof(microsteps));
    bool connected=service_online() && state_flag("$.board_connected");
    bool current_read=connected && owned && !strcmp(phase,"idle") && !fault[0] && calibration[0];
    const char *reason=motor_read_block_reason();
    bool prompts=state_flag("$.motor_diagnostics.confirmation_available") && !reason;
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==A_MOTOR_RUN) {
        if(hits[i].value==12 && state_flag("$.motor_diagnostics.calibrated_motion.positioning_only")) {
            disable(hits[i].obj,!(prompts && state_flag("$.motor_diagnostics.calibrated_motion.supervised_demo_ready") && !state_flag("$.motor_diagnostics.holding")));
            continue;
        }
        disable(hits[i].obj,hits[i].value>=7 ? !(prompts && state_flag("$.motor_diagnostics.calibrated_motion.calibration_ready") && state_flag("$.motor_diagnostics.calibrated_motion.applied") &&
                    (hits[i].value!=12 || (state_flag("$.motor_diagnostics.calibrated_motion.transfer_verified") && state_flag("$.synced"))) &&
                    (hits[i].value==7 || state_flag("$.motor_diagnostics.calibrated_motion.reference_valid"))) :
                hits[i].value==5 ? !(owned && service_online() && state_flag("$.motor_diagnostics.status.test")) : !prompts);
    }
    const char *magnet="unknown (no current controller report)";
    char magnet_value[8];
    if(current_read && ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.status.magnet",magnet_value,sizeof(magnet_value)))
        magnet=!strcmp(magnet_value,"0") ? "OFF (last safe read)" : "unknown";
    else if(connected && state_flag("$.board_known") && ui_json_text(&bridge,bridge.state,"$.board_status.magnet",magnet_value,sizeof(magnet_value)))
        magnet=!strcmp(magnet_value,"0") ? "OFF (last STATUS)" : !strcmp(magnet_value,"1") ? "ON (last STATUS)" : "unknown";
    char square_name[16];
    if(!ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.calibrated_motion.estimated_square",square_name,sizeof(square_name))) strcpy(square_name,"--");
    snprintf(summary,sizeof(summary),"Board %s | Calibration %s | Reference %s\nMotors %s | Magnet %s\nPulse-estimated square %s (no encoder)",
        connected ? "connected":"disconnected",state_flag("$.motor_diagnostics.calibrated_motion.calibration_ready") ? "ready":"blocked",
        state_flag("$.motor_diagnostics.calibrated_motion.reference_valid") ? "valid":"invalid",
        !strcmp(phase,"running") ? "diagnostic running" : state_flag("$.motor_diagnostics.holding") ? "holding" : current_read ? "disabled":"unknown",magnet,square_name);
    for(unsigned h=0;h<hit_count;h++) if(hits[h].action==A_MOTOR_DIRECTION && !motor_held)
        disable(hits[h].obj,!(prompts && state_flag("$.motor_diagnostics.calibrated_motion.reference_valid") &&
                               state_flag("$.motor_diagnostics.calibrated_motion.applied")));
    disable(fault_reset_button,!connected || !fault[0] || state_flag("$.usb_busy"));
    if(motor_held && (!connected || fault[0] || !owned || !state_flag("$.motor_diagnostics.authorized"))) scb_ui_release_jog();
    label_value(motor_summary, summary);
    char explanation[1024];
    snprintf(explanation,sizeof(explanation),"%s\n%s",reason ? reason : "Read-only diagnostics; opening/calibration viewing never enables actuators.",
             service_online() && owned ? message : "Actuation disabled: electrical safety, calibration and path verification are incomplete.");
    char service_error[256];ui_json_text(&bridge,bridge.state,"$.error",service_error,sizeof(service_error));
    size_t progress_used=strlen(explanation);
    if(service_error[0]) progress_used+=(size_t)snprintf(explanation+progress_used,sizeof(explanation)-progress_used,"\n%s",service_error);
    char estimated_x[64],estimated_y[64];
    if(progress_used<sizeof(explanation) &&
       ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.calibrated_motion.estimated_xy_mm[0]",estimated_x,sizeof(estimated_x)) &&
       ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.calibrated_motion.estimated_xy_mm[1]",estimated_y,sizeof(estimated_y)))
        progress_used+=(size_t)snprintf(explanation+progress_used,sizeof(explanation)-progress_used,"\nLast estimated X=%s Y=%s mm (no encoder).",estimated_x,estimated_y);
    for(int i=0;i<2 && progress_used<sizeof(explanation);++i) {
        char path[96];int64_t counts[4]; const char *keys[]={"requested","issued","remaining","sps"};
        for(int k=0;k<4;++k) {
            snprintf(path,sizeof(path),"$.motor_diagnostics.progress.%c.%s",'A'+i,keys[k]);
            counts[k]=ui_json_int(&bridge,bridge.state,path,-1);
        }
        if(counts[1]>=0) progress_used+=(size_t)snprintf(explanation+progress_used,sizeof(explanation)-progress_used,
            "\n%c req=%" PRId64 " issued=%" PRId64 " left=%" PRId64 " SPS=%" PRId64,'A'+i,counts[0],counts[1],counts[2],counts[3]);
    }
    if(progress_used<sizeof(explanation) && fault[0])
        progress_used+=(size_t)snprintf(explanation+progress_used,sizeof(explanation)-progress_used,"\nFault: %s",fault);
    for(int i=0; i<24 && progress_used<sizeof(explanation); i++) {
        char key[96],missing[80];
        snprintf(key,sizeof(key),"$.motor_diagnostics.calibrated_motion.missing_verification[%d]",i);
        if(!ui_json_text(&bridge,bridge.state,key,missing,sizeof(missing))) break;
        progress_used+=(size_t)snprintf(explanation+progress_used,sizeof(explanation)-progress_used,"%s%s",i ? ", ":"\nRequired: ",missing);
    }
    label_value(motor_message, explanation);
    if(motor_details) {
        static const char *groups[]={"Motor direction map","Emitted STEP pulses/mm","Travel bounds","Speed / acceleration","Actual microstep mode","Square geometry / offsets","Pickup / release timing"};
        char details[2400]; size_t used=0;
        int mask=current_read ? (int)ui_json_int(&bridge,bridge.state,"$.motor_diagnostics.status.config",-1) : -1;
        used+=(size_t)snprintf(details,sizeof(details),"Calibration / configuration\nTap after an independent jog to record X/Y. Long press to APPLY the stored measured/evidenced profile. Manual reference / X/Y / Move to Square use confirmed calibration; origin returns to the last manual reference.\n");
        for(unsigned i=0;i<7 && used<sizeof(details);++i)
            used+=(size_t)snprintf(details+used,sizeof(details)-used,"%s: %s\n",groups[i],mask<0 ? "not read" : mask&(1<<i) ? "declared, not physical proof" : "not configured");
        for(int i=0;i<11 && used<sizeof(details);++i) {
            char path[96],missing[64];
            snprintf(path,sizeof(path),"$.motor_diagnostics.calibrated_motion.missing_verification[%d]",i);
            if(!ui_json_text(&bridge,bridge.state,path,missing,sizeof(missing))) break;
            used+=(size_t)snprintf(details+used,sizeof(details)-used,"Evidence required: %s\n",missing);
        }
        if(used<sizeof(details)) used+=(size_t)snprintf(details+used,sizeof(details)-used,
            "\nMotor A: DIR34 / STEP35\nMotor B: DIR36 / STEP37\nShared EN38 active LOW; magnet33 active HIGH.\n"
            "Numeric scales/limits/profile values are not exposed by MOTOR_STATUS.\n"
            "Tap to save measured calibration; saving does not apply controller settings.\n"
            "Automatic gameplay movement remains disabled.");
        for(int i=0;i<8 && used<sizeof(details);++i) {
            char path[96],motor[8],scale[64],dx[64],dy[64];
            snprintf(path,sizeof(path),"$.motor_diagnostics.saved_measurements[%d].motor",i);
            if(!ui_json_text(&bridge,bridge.state,path,motor,sizeof(motor))) break;
            snprintf(path,sizeof(path),"$.motor_diagnostics.saved_measurements[%d].steps_per_mm",i);
            ui_json_text(&bridge,bridge.state,path,scale,sizeof(scale));
            snprintf(path,sizeof(path),"$.motor_diagnostics.saved_measurements[%d].delta_x_mm",i);
            ui_json_text(&bridge,bridge.state,path,dx,sizeof(dx));
            snprintf(path,sizeof(path),"$.motor_diagnostics.saved_measurements[%d].delta_y_mm",i);
            ui_json_text(&bridge,bridge.state,path,dy,sizeof(dy));
            used+=(size_t)snprintf(details+used,sizeof(details)-used,"\n%s candidate %s STEP/mm, dX=%s dY=%s mm",motor,scale,dx,dy);
        }
        label_value(motor_details,details);
    }
    button_value(motor_authorize, state_flag("$.motor_diagnostics.authorized") ? "Authorize future tests: ON" : "Authorize future tests: OFF");
    if(motor_authorize) disable(motor_authorize, !owned || reason != NULL || strcmp(phase,"idle"));
    disable(motor_read, reason != NULL);
    disable(motor_stop, !owned || !service_online());
}
