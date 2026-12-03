static void button_value(lv_obj_t *, const char *);
/* Read-only framework; no UI control can enable unverified actuators. */
static lv_obj_t *motor_summary, *motor_message, *motor_authorize, *motor_stop;
static lv_obj_t *motor_read, *motor_details;
static bool motor_details_open;
static int motor_pending_screen = -1;
static struct { lv_obj_t *panel,*input[4],*keyboard,*error; int operation; } motor_form;
static void motor_focus(lv_event_t *event) {
    if(motor_form.keyboard) lv_keyboard_set_textarea(motor_form.keyboard,lv_event_get_target(event));
}
static void motor_prompt(int operation) {
    if(operation==5) { command("{\"cmd\":\"motor_diag_stop\"}"); return; }
    if(motor_form.panel) return;
    if(operation!=6 && !state_flag("$.motor_diagnostics.confirmation_available")) return;
    if(operation==6 && (!state_flag("$.motor_diagnostics.last_run.completed") || !state_flag("$.motor_diagnostics.owned"))) {
        label_value(motor_message,"Complete an independent A or B test first; then measure signed X/Y displacement.");return;
    }
    motor_form.operation=operation;
    motor_form.panel=box(root(),16,250,688,750,PAPER,12);
    text(motor_form.panel,operation==6 ? "Record measured displacement" : operation==4 ? "Confirm short magnet pulse" : "Confirm one independent motor jog",16,16,656,24,INK);
    motor_form.error=text(motor_form.panel,operation==6 ?
        "Signed X/Y in mm. Confirm standard CoreXY geometry; compare both directions for backlash. Saving does not enable gameplay." :
        "Before confirming: verify actual 1/16 mode, approved current/supply, clear travel and physical cutoff. Issued pulses are not physical motion proof.",16,60,656,20,MUTED);
    lv_obj_set_height(motor_form.error,100);
    const char *labels[]={"STEP pulses","Start STEP/s","Max STEP/s (<=10000)","Acceleration STEP/s2"};
    const char *defaults[]={"16","100","200","200"};
    int count=operation==6 ? 2 : operation==4 ? 1 : 4;
    for(int i=0;i<count;++i) {
        const char *label=operation==6 ? (i ? "Signed Y (mm)" : "Signed X (mm)") : operation==4 ? "Pulse duration (1..1000 ms)" : labels[i];
        int x=16+(i%2)*336,y=174+(i/2)*104;
        text(motor_form.panel,label,x,y,320,20,INK);
        lv_obj_t *input=lv_textarea_create(motor_form.panel); motor_form.input[i]=input;
        lv_obj_set_pos(input,x,y+28);lv_obj_set_size(input,320,60);
        lv_obj_set_style_text_font(input,font(24),0);
        lv_textarea_set_one_line(input,true);lv_textarea_set_max_length(input,12);
        lv_textarea_set_accepted_chars(input,operation==6 ? "-0123456789." : "0123456789");
        lv_textarea_set_text(input,operation==6 ? "" : operation==4 ? "100" : defaults[i]);
        lv_obj_add_event_cb(input,motor_focus,LV_EVENT_FOCUSED,NULL);
    }
    motor_form.keyboard=lv_keyboard_create(motor_form.panel);
    lv_obj_set_pos(motor_form.keyboard,8,400);lv_obj_set_size(motor_form.keyboard,672,230);
    lv_keyboard_set_mode(motor_form.keyboard,LV_KEYBOARD_MODE_NUMBER);
    lv_keyboard_set_textarea(motor_form.keyboard,motor_form.input[0]);
    button(motor_form.panel,"Cancel",16,650,200,64,false,"motor-form-cancel",A_MOTOR_FORM,0,NULL);
    lv_obj_t *confirm=button(motor_form.panel,operation==6 ? "Confirm measurement & save" : "Confirm safe & run once",232,650,440,64,true,"motor-form-confirm",A_MOTOR_FORM,1,NULL);
    lv_obj_set_style_text_font(confirm,font(20),0);
}
static void motor_form_action(bool confirm) {
    if(!motor_form.panel) return;
    if(!confirm) { scb_ui_show(UI_MOTOR_TEST); return; }
    int op=motor_form.operation,count=op==6 ? 2 : op==4 ? 1 : 4;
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

/* These conditions gate a safe hardware read/session, never page navigation.
 * Incomplete calibration intentionally does not prevent reading configuration. */
static const char *motor_read_block_reason(void) {
    if(!service_online()) return "Service disconnected: status unknown; this page remains viewable.";
    if(!state_flag("$.board_connected")) return "Board disconnected: motor/magnet states unknown. Connect through the existing board connection workflow.";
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
    motor_summary = text(root(), "Reading controller status...", 32, 270, 656, 24, INK);
    lv_obj_set_style_text_font(motor_summary,font(20),0);
    lv_obj_set_height(motor_summary, 170);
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
    } else {
        motor_authorize = button(root(), "Authorize future tests: OFF", 32, 628, 656, 56, false,
                                 "motor-authorize", A_MOTOR_AUTHORIZE, 0, NULL);
        lv_obj_set_style_text_font(motor_authorize, font(20), 0);
        const char *labels[] = {"Motor A +", "Motor A -", "Motor B +", "Motor B -", "Magnet ON", "Magnet OFF",
                                "X / Y jog", "Manual reference", "Move to Square", "Single-piece transfer"};
        for(int i=0;i<10;++i) {
            lv_obj_t *control = button(root(), labels[i], 32+(i%2)*336, 700+(i/2)*60, 320, 50, false,
                                       "motor-unavailable", i<6 ? A_MOTOR_RUN : A_NONE, i, NULL);
            lv_obj_set_style_text_font(control, font(20), 0);
            disable(control, true);
        }
    }
    motor_stop = button(root(), "STOP / disable both motors and magnet", 32, 1020, 656, 80, true,
                        "motor-stop", A_MOTOR_STOP, 0, NULL);
    lv_obj_set_style_text_font(motor_stop, font(24), 0);
    text(root(), "A/B + magnet: electrical/hardware checks pending.\nXY/reference: calibration/homing unverified.\nSquare/transfer: safe paths unverified.",
         32, 1130, 656, 20, MUTED);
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
    for(unsigned i=0;i<hit_count;++i) if(hits[i].action==A_MOTOR_RUN)
        disable(hits[i].obj,hits[i].value==5 ? !(owned && service_online() && state_flag("$.motor_diagnostics.status.test")) : !prompts);
    const char *magnet="unknown (no current controller report)";
    char magnet_value[8];
    if(current_read && ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.status.magnet",magnet_value,sizeof(magnet_value)))
        magnet=!strcmp(magnet_value,"0") ? "OFF (last safe read)" : "unknown";
    else if(connected && state_flag("$.board_known") && ui_json_text(&bridge,bridge.state,"$.board_status.magnet",magnet_value,sizeof(magnet_value)))
        magnet=!strcmp(magnet_value,"0") ? "OFF (last STATUS)" : !strcmp(magnet_value,"1") ? "ON (last STATUS)" : "unknown";
    snprintf(summary, sizeof(summary), "Board: %s\nMotors: %s\nMagnet: %s\nCalibration fields: %s / 127 (declarations)\nMicrosteps: %s\nReference: %s",
             !service_online() ? "service disconnected" : connected ? "connected" : "disconnected",
             current_read ? "disabled / idle (last safe read)" : "unknown; use Read safe status",
             magnet, current_read ? calibration : "not read",
             current_read && strcmp(microsteps,"0") && microsteps[0] ? microsteps : "not declared / not read",
             current_read && state_flag("$.motor_diagnostics.status.origin") ? "estimated only; not physically verified" : "no verified physical reference");
    label_value(motor_summary, summary);
    char explanation[1024];
    snprintf(explanation,sizeof(explanation),"%s\n%s",reason ? reason : "Read-only diagnostics; opening/calibration viewing never enables actuators.",
             service_online() && owned ? message : "Actuation disabled: electrical safety, calibration and path verification are incomplete.");
    char service_error[256];ui_json_text(&bridge,bridge.state,"$.error",service_error,sizeof(service_error));
    size_t progress_used=strlen(explanation);
    if(service_error[0]) progress_used+=(size_t)snprintf(explanation+progress_used,sizeof(explanation)-progress_used,"\n%s",service_error);
    for(int i=0;i<2 && progress_used<sizeof(explanation);++i) {
        char path[96];int64_t counts[4]; const char *keys[]={"requested","issued","remaining","sps"};
        for(int k=0;k<4;++k) {
            snprintf(path,sizeof(path),"$.motor_diagnostics.progress.%c.%s",'A'+i,keys[k]);
            counts[k]=ui_json_int(&bridge,bridge.state,path,-1);
        }
        if(counts[1]>=0) progress_used+=(size_t)snprintf(explanation+progress_used,sizeof(explanation)-progress_used,
            "\n%c req=%" PRId64 " issued=%" PRId64 " left=%" PRId64 " SPS=%" PRId64,'A'+i,counts[0],counts[1],counts[2],counts[3]);
    }
    label_value(motor_message, explanation);
    if(motor_details) {
        static const char *groups[]={"Motor direction map","Emitted STEP pulses/mm","Travel bounds","Speed / acceleration","Actual microstep mode","Square geometry / offsets","Pickup / release timing"};
        char details[2400]; size_t used=0;
        int mask=current_read ? (int)ui_json_int(&bridge,bridge.state,"$.motor_diagnostics.status.config",-1) : -1;
        used+=(size_t)snprintf(details,sizeof(details),"Calibration / configuration\nTap this text after a completed independent jog to record signed X/Y and confirm standard CoreXY geometry.\nNo completed calibration is required for independent tests.\n");
        for(unsigned i=0;i<7 && used<sizeof(details);++i)
            used+=(size_t)snprintf(details+used,sizeof(details)-used,"%s: %s\n",groups[i],mask<0 ? "not read" : mask&(1<<i) ? "declared, not physical proof" : "not configured");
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
