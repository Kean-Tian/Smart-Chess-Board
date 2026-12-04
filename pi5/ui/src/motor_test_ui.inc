// 按住移动，松开或失焦就停。
static void button_value(lv_obj_t *, const char *);
/* Read-only framework; no UI control can enable unverified actuators. */
static lv_obj_t *motor_summary, *motor_stop;
static bool motor_held;
static int motor_mode; /* Advanced and directional hold */
static unsigned motor_speed=10000;
/* Shared across A+/A-/B+/B- forms for this UI session, including Cancel/reopen. */
static char motor_parameters[4][13]={"8192","3000","10000","4800"};
static void motor_parameter_edit(lv_event_t *event) {
    unsigned i=(unsigned)(uintptr_t)lv_event_get_user_data(event);
    if(i<4) snprintf(motor_parameters[i],sizeof(motor_parameters[i]),"%s",
                    lv_textarea_get_text(lv_event_get_target(event)));
}

// 按选定方向发送有限步数。
static bool motor_direction(int i) {
    /* One uninterrupted diagnostic, bounded by both pulses and duration. */
    unsigned start=motor_speed<3000 ? motor_speed : 3000;
    int pulses=start>32768/28 ? 32768 : (int)start*28;
    const int a[]={-pulses,0,0,pulses},b[]={0,-pulses,pulses,0};
    return command("{\"cmd\":\"motor_diag_run\",\"steps\":[%d,%d],\"start\":%u,\"maximum\":%u,\"acceleration\":4800,\"hold\":true,\"hardware_confirmed\":true}",a[i],b[i],start,motor_speed);
}
// 松开或离开窗口，就请求停止。
void scb_ui_release_jog(void) {
    if(motor_held) { motor_held=false; command("{\"cmd\":\"motor_diag_release\"}"); }
}
// 按住时续期，松开时停止。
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
// 让键盘输入当前选中的框。
static void motor_focus(lv_event_t *event) {
    if(motor_form.keyboard) lv_keyboard_set_textarea(motor_form.keyboard,lv_event_get_target(event));
}
// 显示电机参数和确认表单。
static void motor_prompt(int operation) {
    if(operation==5) { command("{\"cmd\":\"motor_diag_stop\"}"); return; }
    if(motor_form.panel) return;
    bool advanced=operation>=7 && operation!=18;
    if((operation<6 || operation==18) && !state_flag("$.motor_diagnostics.confirmation_available")) return;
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
    text(motor_form.panel,operation==18 ? "A1 to A8 - One Shot" : operation==15 ? "Direction speed" : operation==14 ? "Align carriage and confirm automatic movement" : operation==6 ? "Record measured displacement" : operation==8 ? "Apply stored measured calibration" : advanced ? "Confirm calibrated mechanical operation" : operation==4 ? "Confirm short magnet pulse" : "Confirm one independent motor jog",16,16,656,24,INK);
    motor_form.error=text(motor_form.panel,operation==18 ? "Up direction (A-). 122880 pulses = provisional 105 mm. Verify clear travel, 1/16 mode/current and cutoff. Saved separately; not a calibration." : operation==15 ? "Enter 1..65535 STEP/s." : operation==6 ?
        "Enter measured signed X/Y mm; one axis must be zero. Verify axis/direction and backlash. Saving does not enable gameplay." :
        operation==14 ? "With motors OFF, align at the named square. Confirm current, clearance and cutoff. An eligible pending Stockfish move may start immediately." :
        operation==12 && state_flag("$.motor_diagnostics.calibrated_motion.positioning_only") ? "Supervised: motors OFF; align carriage at source. One piece only. Verify clear adjacent-square corridor, electrical safety and cutoff. Confirm source alignment; automatic STOP follows." :
        operation==12 ? "Confirm actual piece types/colors match the prepared FEN and the carriage reference is valid. Verify electrical safety, clearance and cutoff. No game record will change." :
        advanced ? "Use only measured stored configuration. Reference: physically align at the named square first. Confirm clearance, 1/16 mode/current and cutoff. No blind homing." :
        "Before confirming: verify actual 1/16 mode, approved current/supply, clear travel and physical cutoff. Issued pulses are not physical motion proof.",16,60,656,20,MUTED);
    lv_obj_set_height(motor_form.error,100);
    const char *labels[]={"STEP pulses","Start STEP/s","Max STEP/s","Acceleration STEP/s2"};
    int count=operation==8 ? 0 : operation==9 || operation==6 ? 2 : advanced || operation==4 ? 1 : 4;
    for(int i=0;i<count;++i) {
        const char *label=operation==15 ? "Speed (STEP/s)" : operation==6 || operation==9 ? (i ? "Signed Y (mm)" : "Signed X (mm)") : operation==12 ? "Single-piece UCI (e.g. e2e4)" : operation==11 ? "Known square; blank uses held ref" : advanced ? "Known square / target (or origin)" : operation==4 ? "Pulse duration (1..1000 ms)" : labels[i];
        int x=16+(i%2)*336,y=174+(i/2)*104;
        text(motor_form.panel,label,x,y,320,20,INK);
        lv_obj_t *input=lv_textarea_create(motor_form.panel); motor_form.input[i]=input;
        lv_obj_set_pos(input,x,y+28);lv_obj_set_size(input,320,60);
        lv_obj_set_style_text_font(input,font(24),0);
        lv_textarea_set_one_line(input,true);lv_textarea_set_max_length(input,12);
        bool square_input=operation==7 || operation==10 || operation==11 || operation==12 || operation==14;
        lv_textarea_set_accepted_chars(input,square_input ? "abcdefghinor12345678" : operation==6 || operation==9 ? "-0123456789." : "0123456789");
        char speed[16]; snprintf(speed,sizeof(speed),"%u",motor_speed);
        char shot_value[16];
        const char *shot_keys[]={"pulses","start","maximum","acceleration"};
        const int shot_defaults[]={122880,6000,10000,4800};
        char shot_path[96];snprintf(shot_path,sizeof(shot_path),"$.motor_diagnostics.one_shot_defaults.%s",shot_keys[i]);
        snprintf(shot_value,sizeof(shot_value),"%d",(int)ui_json_int(&bridge,bridge.state,shot_path,shot_defaults[i]));
        lv_textarea_set_text(input,operation==18 ? shot_value : operation==15 ? speed : advanced || operation==6 ? "" : operation==4 ? "100" : motor_parameters[i]);
        if(operation<4) lv_obj_add_event_cb(input,motor_parameter_edit,LV_EVENT_VALUE_CHANGED,(void *)(uintptr_t)i);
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
    lv_obj_t *confirm=button(motor_form.panel,operation==15 ? "Set speed" : operation==6 ? "Confirm measurement & save" : "Confirm safe & run once",232,650,440,64,true,"motor-form-confirm",A_MOTOR_FORM,1,NULL);
    lv_obj_set_style_text_font(confirm,font(20),0);
}
// 检查参数，再把操作交给后台。
static void motor_form_action(bool confirm) {
    if(!motor_form.panel) return;
    if(!confirm) { scb_ui_show(motor_form.return_screen); return; }
    int op=motor_form.operation,count=op==6 ? 2 : op==4 ? 1 : 4;
    if(op>=7 && op!=18) {
        bool queued=false;
        if(op==15) {
            const char *raw=lv_textarea_get_text(motor_form.input[0]); char *end;
            errno=0; unsigned long speed=strtoul(raw,&end,10);
            if(!*raw || *end || errno || speed<1 || speed>65535) {
                label_value(motor_form.error,"Enter an integer from 1 to 65535."); return;
            }
            motor_speed=(unsigned)speed; scb_ui_show(UI_MOTOR_TEST); return;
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
    else if(op==18) queued=command("{\"cmd\":\"motor_diag_run\",\"operation\":\"one_shot\",\"parameters\":{\"pulses\":%.0f,\"start\":%.0f,\"maximum\":%.0f,\"acceleration\":%.0f},\"hardware_confirmed\":true}",values[0],values[1],values[2],values[3]);
    else if(op==4) queued=command("{\"cmd\":\"motor_diag_run\",\"operation\":\"magnet\",\"duration_ms\":%.0f,\"hardware_confirmed\":true}",values[0]);
    else {
        int a=op<2 ? (int)values[0]*(op==1 ? -1 : 1) : 0;
        int b=op>=2 ? (int)values[0]*(op==3 ? -1 : 1) : 0;
        queued=command("{\"cmd\":\"motor_diag_run\",\"steps\":[%d,%d],\"start\":%.0f,\"maximum\":%.0f,\"acceleration\":%.0f,\"hardware_confirmed\":true}",a,b,values[1],values[2],values[3]);
    }
    if(queued) scb_ui_show(UI_MOTOR_TEST);
}

/* These conditions gate a safe hardware read/session, never page navigation.
 * Incomplete calibration intentionally does not prevent reading configuration. */
// 检查现在能不能读取电机状态。
static const char *motor_read_block_reason(void) {
    if(!service_online()) return "Service disconnected: status unknown; this page remains viewable.";
    if(!state_flag("$.board_connected")) return "Board disconnected: motor/magnet states unknown. Choose a USB port and tap Connect board.";
    if(state_flag("$.setup_session")) return "Finish or leave New Game Setup before Motor Test.";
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

// 分派电机和电磁铁操作。
static void motor_simple_run(int op) {
    if(op==16 || op==17) {
        command("{\"cmd\":\"%s\",\"maximum\":%u}",op==16 ? "motor_diag_home" : "motor_diag_set_home",motor_speed); return;
    }
    if(op==5) { command("{\"cmd\":\"motor_diag_stop\"}"); return; }
    if(op==4) {
        command("{\"cmd\":\"motor_diag_magnet\",\"on\":%s}",
                state_flag("$.motor_diagnostics.magnet_active") ? "false" : "true"); return;
    }
    motor_prompt(op);
}
// 显示电机、速度和 STOP 控件。
static void motor_test_page(void) {
    shell("Motor & Magnet Test","");
    board_connector(250);
    motor_summary=text(root(),"",32,320,656,24,INK);
    if(motor_mode) lv_obj_set_height(motor_summary,60);
    motor_message=text(root(),"",32,385,656,20,MUTED);
    lv_obj_set_height(motor_message,100);
    button(root(),"Advanced",32,490,320,64,motor_mode==0,"advanced",A_MOTOR_MODE,0,NULL);
    button(root(),"Direction Control",368,490,320,64,motor_mode==1,"directions",A_MOTOR_MODE,1,NULL);
    if(!motor_mode) {
        const char *labels[]={"Motor A+","Motor A-","Motor B+","Motor B-"};
        for(int i=0;i<4;i++) button(root(),labels[i],32+i%2*336,590+i/2*100,320,80,false,"motor",A_MOTOR_RUN,i,NULL);
    } else {
        char caption[48]; snprintf(caption,sizeof(caption),"Speed: %u STEP/s",motor_speed);
        lv_obj_t *speed=button(root(),caption,32,880,320,64,false,"direction-speed",A_MOTOR_SPEED,0,NULL);
        lv_obj_set_style_text_font(speed,font(20),0);
        button(root(),"Home",253,680,212,90,true,"home",A_MOTOR_RUN,16,NULL);
        button(root(),"Set Home",368,880,320,64,false,"set-home",A_MOTOR_RUN,17,NULL);
        const char *labels[]={"Up","Left","Right","Down"};
        const int x[]={253,32,474,253},y[]={580,680,680,780};
        for(int i=0;i<4;i++) {
            lv_obj_t *b=button(root(),labels[i],x[i],y[i],212,90,true,"direction",A_NONE,0,NULL);
            lv_obj_remove_flag(b,LV_OBJ_FLAG_PRESS_LOCK);
            lv_obj_add_event_cb(b,motor_hold_event,LV_EVENT_ALL,(void *)(intptr_t)i);
        }
    }
    button(root(),"A1 to A8",32,motor_mode ? 556 : 800,200,motor_mode ? 64 : 72,false,"one-shot",A_MOTOR_RUN,18,NULL);
    button(root(),"Magnet: OFF | Tap ON",32,motor_mode ? 956 : 900,656,72,false,"magnet-toggle",A_MOTOR_RUN,4,NULL);
    motor_stop=button(root(),"STOP",32,motor_mode ? 1040 : 1010,656,90,true,"motor-stop",A_MOTOR_STOP,0,NULL);
    fault_reset_button=button(root(),"Reset fault",32,1130,656,64,false,"reset-fault",A_RESET_FAULT,0,NULL);
}
// 刷新状态，失联或故障就停。
static void refresh_motor_test(void) {
    if(current == UI_BOARD_TEST) {
        bool blocked = state_flag("$.active") || state_flag("$.paused") || state_flag("$.setup_session");
        for(unsigned i=0;i<hit_count;i++)
            if(hits[i].action == A_MOTOR_OPEN) disable(hits[i].obj, blocked);
        label_value(motor_message, blocked ? "Motor Test unavailable: end the active or paused game, or leave New Game Setup first." :
                    "Sensor Test keeps its existing mapping and live occupancy view.\n\nLED diagnostics require an idle board and no active or paused game.");
        return;
    }
    if(current!=UI_MOTOR_TEST) return;
    bool connected=service_online() && state_flag("$.board_connected");
    char fault[128],phase[32],message[512];
    ui_json_text(&bridge,bridge.state,"$.fault",fault,sizeof(fault));
    ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.phase",phase,sizeof(phase));
    ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.message",message,sizeof(message));
    bool ready=state_flag("$.motor_diagnostics.confirmation_available");
    if(motor_mode) {
        char status[96],duration[32],summary[256];
        ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.homing_status",status,sizeof(status));
        ui_json_text(&bridge,bridge.state,"$.motor_diagnostics.homing_duration",duration,sizeof(duration));
        char elapsed[32]="--";
        if(duration[0] && strcmp(duration,"null")) snprintf(elapsed,sizeof(elapsed),"%.2f",strtod(duration,NULL));
        snprintf(summary,sizeof(summary),"Home Reference: %s (estimated)\n%s | Last: %s s",
            state_flag("$.motor_diagnostics.home_valid") ? "Valid" : "Invalid",status,elapsed);
        label_value(motor_summary,summary);
    } else label_value(motor_summary,connected ? "Board connected":"Board disconnected");
    char service_error[512];
    ui_json_text(&bridge,bridge.state,"$.error",service_error,sizeof(service_error));
    if(!ready && service_error[0]) snprintf(message,sizeof(message),"%s",service_error);
    if(!ready && !message[0]) {
        char reason[256];
        if(ui_json_text(&bridge,bridge.state,"$.motor_test_blocked_reason",reason,sizeof(reason)) && reason[0])
            snprintf(message,sizeof(message),"%s",reason);
        else {
            const char *blocked = motor_read_block_reason();
            if(blocked) snprintf(message,sizeof(message),"%s",blocked);
        }
    }
    label_value(motor_message,fault[0] ? fault : !strcmp(phase,"running") ? "Moving / diagnostic active" : ready ? "Ready" : message);
    for(unsigned i=0;i<hit_count;i++) {
        if(!strcmp(hits[i].id,"magnet-toggle")) {
            bool busy=state_flag("$.motor_diagnostics.magnet_busy");
            button_value(hits[i].obj,!connected ? "Magnet: Unknown" :
                state_flag("$.motor_diagnostics.magnet_active") ? "Magnet: ON | Tap OFF" :
                busy ? "Magnet: Switching | Tap OFF" : "Magnet: OFF | Tap ON");
            disable(hits[i].obj,!connected || busy || (fault[0] && !state_flag("$.motor_diagnostics.magnet_active")));
        } else if(hits[i].action==A_MOTOR_RUN || !strcmp(hits[i].id,"direction"))
            disable(hits[i].obj,hits[i].action==A_MOTOR_RUN && hits[i].value==5 ? !connected : !motor_held && !ready);
    }
    if(motor_held && (!connected || fault[0])) scb_ui_release_jog();
    disable(motor_stop,!connected);
    if(fault[0]) lv_obj_remove_flag(fault_reset_button,LV_OBJ_FLAG_HIDDEN);
    else lv_obj_add_flag(fault_reset_button,LV_OBJ_FLAG_HIDDEN);
}
