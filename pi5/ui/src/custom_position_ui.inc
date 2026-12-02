/* Product custom-position pages; chess validity and gameplay stay in the service.
 * Local edits are drafts. Validation replies carry a revision to discard old work. */
static const char *standard_position = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
static const char *piece_symbols = "KQRBNPkqrbnp.";
static void position_load(const char *fen) {
    memset(position.cells, '.', sizeof(position.cells));
    unsigned index=0;
    for(const char *p=fen; *p && *p!=' ' && index<64; ++p) {
        if(*p>='1' && *p<='8') index+=(unsigned)(*p-'0');
        else if(*p!='/') position.cells[index++]=*p;
    }
    char side[4];
    if(sscanf(fen, "%*s %3s %7s %3s %15s %15s", side,position.rights,position.ep,position.half,position.full)==5)
        position.side=side[0];
    snprintf(position.fen,sizeof(position.fen),"%s",fen);
}
static void position_reset(void) {
    memset(&position,0,sizeof(position));
    position_load("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w - - 0 1");
}
static void position_build(void) {
    char board[80]; int n=0;
    for(int row=0;row<8;++row) {
        int empty=0;
        for(int col=0;col<8;++col) {
            char p=position.cells[row*8+col];
            if(p=='.') ++empty;
            else { if(empty) board[n++]=(char)('0'+empty); empty=0; board[n++]=p; }
        }
        if(empty) board[n++]=(char)('0'+empty);
        if(row!=7) board[n++]='/';
    }
    board[n]=0;
    snprintf(position.fen,sizeof(position.fen),"%s %c %s %s %s %s",board,position.side,position.rights,position.ep,position.half,position.full);
}
static void position_dirty(void) {
    ++position.revision;
    position.valid=false;
    position.continue_after_validate=false;
    config.verified=false;
    snprintf(position.message,sizeof(position.message),"Position changed. Validate before continuing.");
    if(service_online()) command("{\"cmd\":\"position_edit\"}");
}
static void position_validate(bool proceed) {
    char quoted[450];
    position.continue_after_validate=proceed;
    if(ui_json_quote(&bridge,position.fen,quoted,sizeof(quoted)) &&
       command("{\"cmd\":\"position_validate\",\"revision\":%u,\"fen\":%s}",position.revision,quoted))
        snprintf(position.message,sizeof(position.message),"Validating with the native chess rules engine...");
    else snprintf(position.message,sizeof(position.message),"Game service unavailable. Validation requires the native backend.");
    if(status_label) label_value(status_label,position.message);
}
static void position_reply(void) {
    char requested[201],fen[201],status[256];
    ui_json_text(&bridge,bridge.position,"$.requested_fen",requested,sizeof(requested));
    if(ui_json_int(&bridge,bridge.position,"$.revision",-1)!=(int64_t)position.revision || strcmp(requested,current==UI_FEN_IMPORT ? position.import_fen:position.fen)) return;
    position.valid=ui_json_int(&bridge,bridge.position,"$.valid",0)!=0;
    if(position.valid) {
        ui_json_text(&bridge,bridge.position,"$.fen",fen,sizeof(fen));
        ui_json_text(&bridge,bridge.position,"$.status",status,sizeof(status));
        position_load(fen);
        if(current==UI_FEN_IMPORT) { config.verified=false; if(service_online()) command("{\"cmd\":\"position_edit\"}"); }
        snprintf(position.message,sizeof(position.message),"Valid position.%s%.220s",status[0] ? " " : "",status);
        if(position.continue_after_validate) { position.continue_after_validate=false; scb_ui_show(UI_SETUP); return; }
    } else ui_json_text(&bridge,bridge.position,"$.error",position.message,sizeof(position.message));
    if(current==UI_CUSTOM_EDITOR) label_value(status_label,position.message);
    if(current==UI_FEN_IMPORT && position.valid) scb_ui_show(UI_CUSTOM_EDITOR);
    else if(current==UI_FEN_IMPORT) label_value(form_error,position.message);
}
static void occupancy_borders(lv_obj_t **tiles, uint64_t expected, char *status, size_t size) {
    char payload[20];
    bool known = service_online() && state_flag("$.board_connected") && state_flag("$.board_known") &&
        ui_json_text(&bridge,bridge.state,"$.board",payload,sizeof(payload)) &&
        strlen(payload)==16 && strspn(payload,"0123456789abcdefABCDEF")==16;
    uint64_t sensed = known ? strtoull(payload,NULL,16) : 0;
    int differences = 0;
    for(int square=0;square<64;++square) {
        bool mismatch=known && (((expected^sensed)>>square)&1)!=0;
        if(mismatch) ++differences;
        if(tiles[square]) {
            /* 只比较占用；无新鲜数据时清除红框，不能把它当成空盘。 */
            lv_obj_set_style_border_width(tiles[square],mismatch ? 3:0,0);
            lv_obj_set_style_border_color(tiles[square],lv_color_hex(RED),0);
            lv_obj_set_style_border_opa(tiles[square],LV_OPA_COVER,0);
        }
    }
    if(!known) snprintf(status,size,"Sensor data unavailable / connect in Board Test.");
    else if(differences) snprintf(status,size,"Red border = occupancy mismatch (%d squares).",differences);
    else snprintf(status,size,"Sensor occupancy matches the target.");
}
static void custom_sensor_refresh(char *status, size_t size) {
    uint64_t expected=0;
    for(int square=0;square<64;++square)
        if(position.cells[(7-square/8)*8+square%8]!='.') expected|=UINT64_C(1)<<square;
    occupancy_borders(custom_tiles,expected,status,size);
}
static void custom_editor(void) {
    shell("Custom Position", "Choose a piece, then tap a square to place or erase.");
    /* 可主动请求同一后台串口的新扫描，不创建第二个串口连接。 */
    scan_button=button(root(),"Scan now",480,16,208,56,false,"scan-board",A_SCAN,0,NULL);
    lv_obj_set_style_text_font(scan_button,font(24),0);
    const char *names[]={"W K","W Q","W R","W B","W N","W P","B K","B Q","B R","B B","B N","B P","Erase"};
    for(int i=0;i<13;++i) {
        int row=i<6 ? 0:1, col=i<6 ? i:i-6;
        lv_obj_t *b=button(root(),names[i],32+col*94,252+row*66,90,56,position.piece==i,"custom-piece",A_CUSTOM_PIECE,i,NULL);
        lv_obj_set_style_text_font(b,font(20),0);
    }
    draw_position(128,396,464,position.fen);
    for(int row=0;row<8;++row) for(int col=0;col<8;++col) {
        int square=diagnostic_square(row,col,config.diagnostic_rotation);
        int index=(7-square/8)*8+square%8;
        lv_obj_t *b=button(root(),"",128+col*58,396+row*58,58,58,false,"custom-square",A_CUSTOM_SQUARE,index,NULL);
        custom_tiles[square]=b;
        lv_obj_set_style_bg_opa(b,LV_OPA_TRANSP,0);
        lv_obj_set_style_radius(b,0,0);
    }
    button(root(),"White to move",32,912,320,56,position.side=='w',"custom-white",A_CUSTOM_TURN,'w',NULL);
    button(root(),"Black to move",368,912,320,56,position.side=='b',"custom-black",A_CUSTOM_TURN,'b',NULL);
    button(root(),"Clear Board",32,986,208,60,false,"custom-clear",A_CUSTOM_CLEAR,0,NULL);
    button(root(),"Standard",256,986,208,60,false,"custom-standard",A_CUSTOM_STANDARD,0,NULL);
    button(root(),"Advanced",480,986,208,60,false,"custom-advanced",A_NAV,UI_POSITION_ADVANCED,"position-advanced");
    button(root(),"Presets",32,1060,208,60,false,"custom-presets",A_NAV,UI_POSITION_PRESETS,"position-presets");
    button(root(),"Import FEN",256,1060,208,60,false,"custom-fen",A_NAV,UI_FEN_IMPORT,"fen-import");
    button(root(),"Validate",480,1060,208,60,false,"custom-validate",A_CUSTOM_VALIDATE,0,NULL);
    button(root(),"Continue to game settings",32,1136,656,64,true,"custom-continue",A_CUSTOM_VALIDATE,1,"setup");
    status_label=text(root(),position.message[0] ? position.message : "White/Black pieces shown above. Physical pieces are verified next.",32,1212,656,20,MUTED);
    lv_obj_set_height(status_label,54); lv_label_set_long_mode(status_label,LV_LABEL_LONG_DOT);
}
static void preset_positions(void) {
    shell("Preset Positions", "Load a complete position, then edit it or continue.");
    int count=0;
    for(int i=0;i<64;++i) { char path[80]; snprintf(path,sizeof(path),"$.position_presets[%d].id",i); char id[80]; if(!ui_json_text(&bridge,bridge.state,path,id,sizeof(id))) break; ++count; }
    if(position.preset_offset>=count) position.preset_offset=0;
    for(int i=0;i<4 && i+position.preset_offset<count;++i) {
        int index=i+position.preset_offset;
        char path[80],name[100],desc[200];
        snprintf(path,sizeof(path),"$.position_presets[%d].name",index); ui_json_text(&bridge,bridge.state,path,name,sizeof(name));
        snprintf(path,sizeof(path),"$.position_presets[%d].description",index); ui_json_text(&bridge,bridge.state,path,desc,sizeof(desc));
        lv_obj_t *b=button(root(),"",32,280+i*188,656,168,false,"preset-load",A_PRESET_LOAD,index,NULL);
        text(b,name,20,18,616,28,INK); text(b,desc,20,76,616,24,MUTED);
    }
    if(!count) text(root(),"Connect to the local game service to load the preset library.",32,300,656,28,MUTED);
    disable(button(root(),"Previous",32,1120,320,72,false,"preset-prev",A_CUSTOM_PAGE,-4,NULL),position.preset_offset==0);
    disable(button(root(),"Next",368,1120,320,72,false,"preset-next",A_CUSTOM_PAGE,4,NULL),position.preset_offset+4>=count);
}
static void input_focus(lv_event_t *event) {
    name_input=lv_event_get_target(event);
    lv_keyboard_set_textarea(position.keyboard,name_input);
}
static lv_obj_t *position_input(const char *value,int x,int y,int w,int max) {
    lv_obj_t *input=lv_textarea_create(root());
    lv_obj_set_pos(input,x,y); lv_obj_set_size(input,w,84);
    lv_obj_set_style_text_font(input,font(24),0);
    lv_textarea_set_one_line(input,true); lv_textarea_set_max_length(input,max);
    lv_textarea_set_text(input,value);
    return input;
}
static void position_keyboard(lv_obj_t *input) {
    position.keyboard=lv_keyboard_create(root());
    lv_obj_set_align(position.keyboard,LV_ALIGN_TOP_LEFT);
    lv_obj_set_pos(position.keyboard,16,694); lv_obj_set_size(position.keyboard,688,410);
    lv_obj_set_style_text_font(position.keyboard,font(24),0);
    lv_keyboard_set_textarea(position.keyboard,input);
    name_input=input;
}
static void fen_import(void) {
    shell("Import FEN", "Enter all six fields. Import validates before replacing the draft.");
    name_input=position_input(position.fen,32,296,656,200);
    lv_textarea_set_one_line(name_input,false); lv_obj_set_height(name_input,160);
    text(root(),"Placement / turn / castling / en passant / halfmove / fullmove",32,488,656,24,MUTED);
    form_error=text(root(),"",32,560,656,24,RED); lv_obj_set_height(form_error,110); lv_label_set_long_mode(form_error,LV_LABEL_LONG_DOT);
    position_keyboard(name_input);
    button(root(),"Import and validate",32,1140,656,88,true,"fen-apply",A_FEN_APPLY,0,NULL);
}
static void position_advanced(void) {
    shell("Advanced Settings", "Rights describe actual history; placement never grants them.");
    position.castle_bits=0;
    for(int i=0;i<4;++i) if(strchr(position.rights,"KQkq"[i])) position.castle_bits|=1<<i;
    const char *names[]={"White O-O","White O-O-O","Black O-O","Black O-O-O"};
    for(int i=0;i<4;++i) {
        lv_obj_t *b=button(root(),names[i],32+(i%2)*336,266+(i/2)*80,320,64,position.castle_bits&(1<<i),"custom-castle",A_CUSTOM_CASTLE,i,NULL);
        lv_obj_set_style_text_font(b,font(24),0);
    }
    text(root(),"EN PASSANT (- or square)",32,438,656,20,MUTED);
    position.ep_input=position_input(position.ep,32,472,656,2);
    text(root(),"HALFMOVE",32,578,320,20,MUTED); text(root(),"FULLMOVE",368,578,320,20,MUTED);
    position.half_input=position_input(position.half,32,608,320,7);
    position.full_input=position_input(position.full,368,608,320,7);
    position_keyboard(position.ep_input);
    lv_obj_set_y(position.keyboard,724); lv_obj_set_height(position.keyboard,350);
    lv_obj_add_event_cb(position.ep_input,input_focus,LV_EVENT_FOCUSED,NULL);
    lv_obj_add_event_cb(position.half_input,input_focus,LV_EVENT_FOCUSED,NULL);
    lv_obj_add_event_cb(position.full_input,input_focus,LV_EVENT_FOCUSED,NULL);
    button(root(),"Apply settings",32,1140,656,88,true,"advanced-apply",A_ADVANCED_APPLY,0,NULL);
}
static void required_pieces(void) {
    shell("Required Pieces", "Confirm actual piece types/colors; sensors detect occupancy only.");
    char fen[201],cells[64]; memset(cells,'.',sizeof(cells));
    bool live=config.reconnecting && ui_json_text(&bridge,bridge.state,"$.fen",fen,sizeof(fen));
    const char *target=live ? fen : position.custom ? position.fen : standard_position;
    int n=0;
    for(const char *p=target;*p && *p!=' ' && n<64;++p) {
        if(*p>='1' && *p<='8') n+=*p-'0'; else if(*p!='/') cells[n++]=*p;
    }
    char mask_text[20]; ui_json_text(&bridge,bridge.state,"$.board",mask_text,sizeof(mask_text));
    uint64_t mask=strtoull(mask_text,NULL,16); bool known=state_flag("$.board_known");
    position.displayed_known=known; position.displayed_mask=mask;
    const char *codes="pnbrqk"; const char *names[]={"pawn","knight","bishop","rook","queen","king"};
    for(int i=0;i<8;++i) {
        int sq=position.required_offset+i, index=(7-sq/8)*8+sq%8;
        char p=cells[index],line[150],piece[60];
        if(p=='.') snprintf(piece,sizeof(piece),"empty");
        else {
            bool white=p>='A' && p<='Z'; char lower=white ? (char)(p+32):p;
            const char *found=strchr(codes,lower);
            snprintf(piece,sizeof(piece),"%s %s",white ? "White":"Black",found ? names[found-codes]:"piece");
        }
        bool sensed=(mask>>sq)&1;
        const char *difference=!known ? "sensor unavailable" : p!='.' && !sensed ? "MISSING" : p=='.' && sensed ? "UNEXPECTED" : "occupancy matches";
        snprintf(line,sizeof(line),"%c%d: %s / %s",'a'+sq%8,sq/8+1,piece,difference);
        text(root(),line,32,302+i*80,656,24,INK);
    }
    text(root(),"Review all 64 squares. Return to Check position, then confirm piece identities on the physical board.",32,1000,656,24,MUTED);
    disable(button(root(),"Previous",32,1136,320,80,false,"pieces-prev",A_CUSTOM_PAGE,-8,NULL),position.required_offset==0);
    disable(button(root(),"Next",368,1136,320,80,false,"pieces-next",A_CUSTOM_PAGE,8,NULL),position.required_offset==56);
}
static void position_action(Hit hit) {
    switch(hit.action) {
        case A_POSITION_KIND:
            position.custom=hit.value!=0; position_dirty();
            scb_ui_show(position.custom ? UI_CUSTOM_EDITOR:UI_SETUP); break;
        case A_CUSTOM_PIECE: position.piece=(int)hit.value; scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_SQUARE: position.cells[hit.value]=piece_symbols[position.piece]; position_build(); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_CLEAR:
            position_load("8/8/8/8/8/8/8/8 w - - 0 1"); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_STANDARD: position_load(standard_position); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_TURN: position.side=(char)hit.value; position_build(); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        case A_CUSTOM_VALIDATE: position_validate(hit.value!=0); break;
        case A_PRESET_LOAD: {
            char path[80],fen[201]; snprintf(path,sizeof(path),"$.position_presets[%lld].fen",(long long)hit.value);
            if(ui_json_text(&bridge,bridge.state,path,fen,sizeof(fen))) { position_load(fen); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); }
            break;
        }
        case A_FEN_APPLY: {
            char quoted[450]; const char *draft=lv_textarea_get_text(name_input);
            // Keep the previous editor board intact on failed import.
            if(ui_json_quote(&bridge,draft,quoted,sizeof(quoted))) {
                ++position.revision; position.continue_after_validate=false;
                command("{\"cmd\":\"position_validate\",\"revision\":%u,\"fen\":%s}",position.revision,quoted);
                snprintf(position.import_fen,sizeof(position.import_fen),"%s",draft);
            }
            break;
        }
        case A_CUSTOM_CASTLE:
            position.castle_bits^=1<<hit.value;
            for(unsigned i=0;i<hit_count;++i) if(hits[i].action==A_CUSTOM_CASTLE) {
                bool enabled=(position.castle_bits&(1<<hits[i].value))!=0;
                lv_obj_set_style_bg_color(hits[i].obj,lv_color_hex(enabled ? INK:SOFT),0);
                lv_obj_set_style_text_color(hits[i].obj,lv_color_hex(enabled ? PAPER:INK),0);
            }
            break;
        case A_ADVANCED_APPLY: {
            int n=0; for(int i=0;i<4;++i) if(position.castle_bits&(1<<i)) position.rights[n++]="KQkq"[i];
            if(!n) position.rights[n++]='-';
            position.rights[n]=0;
            snprintf(position.ep,sizeof(position.ep),"%s",lv_textarea_get_text(position.ep_input));
            snprintf(position.half,sizeof(position.half),"%s",lv_textarea_get_text(position.half_input));
            snprintf(position.full,sizeof(position.full),"%s",lv_textarea_get_text(position.full_input));
            position_build(); position_dirty(); scb_ui_show(UI_CUSTOM_EDITOR); break;
        }
        case A_CUSTOM_PAGE:
            if(current==UI_REQUIRED_PIECES) { position.required_offset+=(int)hit.value; scb_ui_show(UI_REQUIRED_PIECES); }
            else { position.preset_offset+=(int)hit.value; scb_ui_show(UI_POSITION_PRESETS); }
            break;
        default: break;
    }
}
