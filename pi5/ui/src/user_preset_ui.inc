// 保存、选择和管理用户预设。
/* Small persistent-library extension to the existing Custom Position editor.
 * Advanced settings remain on their existing optional page, closed by default. */
// 向后台要一页预设。
static void preset_request_list(void) {
    position.preset_loading=true;
    ++position.preset_request_id;
    if(!command("{\"cmd\":\"preset_list\",\"section\":\"%s\",\"offset\":%d,\"request_id\":%u}",
                position.preset_section ? "user":"builtin",position.preset_offset,position.preset_request_id))
        position.preset_loading=false;
}
// 显示预设，选中后载入草稿。
static void preset_positions(void) {
    shell("Preset Positions", "Load a position; manage your own saved presets here.");
    button(root(),"Built-in Presets",32,252,320,64,!position.preset_section,"presets-builtin",A_PRESET_SECTION,0,NULL);
    button(root(),"My Presets",368,252,320,64,position.preset_section!=0,"presets-user",A_PRESET_SECTION,1,NULL);
    bool ready=!position.preset_loading && ui_json_int(&bridge,bridge.presets,"$.success",0) &&
        ui_json_int(&bridge,bridge.presets,"$.request_id",-1)==(int64_t)position.preset_request_id;
    int count=ready ? (int)ui_json_int(&bridge,bridge.presets,"$.total",0):0;
    for(int i=0;i<4 && ready;++i) {
        char path[80],name[100],side[8],title[180];
        snprintf(path,sizeof(path),"$.presets[%d].name",i);
        if(!ui_json_text(&bridge,bridge.presets,path,name,sizeof(name))) break;
        snprintf(path,sizeof(path),"$.presets[%d].starting_player",i); ui_json_text(&bridge,bridge.presets,path,side,sizeof(side));
        snprintf(path,sizeof(path),"$.presets[%d].piece_count",i); int pieces=(int)ui_json_int(&bridge,bridge.presets,path,0);
        snprintf(title,sizeof(title),"%s\n%d pieces / %s to move",name,pieces,side[0]=='b' ? "Black":"White");
        lv_obj_t *card=box(root(),32,340+i*174,656,160,PAPER,20);
        text(card,title,18,12,620,24,INK);
        int width=position.preset_section ? 192:620;
        lv_obj_t *load=button(card,"Load",18,94,width,52,true,"preset-load",A_PRESET_LOAD,i,NULL);
        lv_obj_set_style_text_font(load,font(20),0);
        if(position.preset_section) {
            lv_obj_t *rename=button(card,"Rename",230,94,192,52,false,"preset-rename",A_PRESET_RENAME,i,NULL);
            lv_obj_t *del=button(card,"Delete",442,94,192,52,false,"preset-delete",A_PRESET_DELETE,i,NULL);
            lv_obj_set_style_text_font(rename,font(20),0); lv_obj_set_style_text_font(del,font(20),0);
        }
    }
    char error[512];
    ui_json_text(&bridge,bridge.presets,"$.storage_error",error,sizeof(error));
    if(!ready) text(root(),position.preset_loading ? "Loading preset library..." : local_notice[0] ? local_notice : "Preset library unavailable.",32,356,656,24,MUTED);
    else if(!count) text(root(),error[0] ? "My Presets could not be loaded." : "No saved presets yet. Use Save as Preset in the editor.",32,356,656,28,MUTED);
    status_label=text(root(),error[0] ? error:position.message,32,1048,656,20,error[0] ? RED:MUTED);
    lv_obj_set_height(status_label,72);lv_label_set_long_mode(status_label,LV_LABEL_LONG_DOT);
    disable(button(root(),"Previous",32,1140,320,72,false,"preset-prev",A_CUSTOM_PAGE,-4,NULL),!ready || position.preset_offset==0);
    disable(button(root(),"Next",368,1140,320,72,false,"preset-next",A_CUSTOM_PAGE,4,NULL),!ready || position.preset_offset+4>=count);
}
// 读取预设 ID 和名字。
static void preset_identity(int index,char *name,size_t capacity) {
    char path[80];
    snprintf(path,sizeof(path),"$.presets[%d].id",index); ui_json_text(&bridge,bridge.presets,path,position.preset_target,sizeof(position.preset_target));
    snprintf(path,sizeof(path),"$.presets[%d].name",index); ui_json_text(&bridge,bridge.presets,path,name,capacity);
}
// 创建保存或改名表单。
static void preset_dialog(bool rename,int index) {
    char name[40]="";
    if(rename) preset_identity(index,name,sizeof(name));
    position.preset_dialog=rename ? 2:1;
    position.preset_pending=false;
    lv_obj_t *overlay=box(root(),0,0,720,1280,BG,0);
    text(overlay,rename ? "Rename Preset":"Save as Preset",32,104,656,40,INK);
    text(overlay,"Use a unique name. Saving creates a new preset; it never overwrites another position.",32,196,656,24,MUTED);
    name_input=lv_textarea_create(overlay);
    lv_obj_set_pos(name_input,32,316);lv_obj_set_size(name_input,656,88);
    lv_obj_set_style_text_font(name_input,font(28),0);
    lv_textarea_set_one_line(name_input,true);lv_textarea_set_max_length(name_input,24);lv_textarea_set_text(name_input,name);
    lv_textarea_set_placeholder_text(name_input,"Preset name");
    position.preset_error=text(overlay,"",32,448,656,24,RED);
    lv_obj_set_height(position.preset_error,160);lv_label_set_long_mode(position.preset_error,LV_LABEL_LONG_DOT);
    lv_obj_t *keyboard=lv_keyboard_create(overlay);
    lv_obj_set_align(keyboard,LV_ALIGN_TOP_LEFT);lv_obj_set_pos(keyboard,16,684);lv_obj_set_size(keyboard,688,420);
    lv_obj_set_style_text_font(keyboard,font(24),0);lv_keyboard_set_textarea(keyboard,name_input);
    position.preset_submit=button(overlay,rename ? "Rename":"Save",32,1140,320,88,true,"preset-submit",A_PRESET_SUBMIT,0,NULL);
    position.preset_cancel=button(overlay,"Cancel",368,1140,320,88,false,"preset-cancel",A_PRESET_CANCEL,0,NULL);
}
// 先确认，再删除预设。
static void preset_delete_dialog(int index) {
    char name[40],message[240];preset_identity(index,name,sizeof(name));
    position.preset_dialog=3;position.preset_pending=false;
    lv_obj_t *overlay=box(root(),0,0,720,1280,BG,0);
    text(overlay,"Delete Preset?",32,200,656,40,INK);
    snprintf(message,sizeof(message),"Delete \"%s\" from My Presets?\nThis does not delete any saved game records.",name);
    text(overlay,message,32,330,656,28,INK);
    position.preset_error=text(overlay,"",32,550,656,24,RED);
    lv_obj_set_height(position.preset_error,200);lv_label_set_long_mode(position.preset_error,LV_LABEL_LONG_DOT);
    position.preset_submit=button(overlay,"Delete preset",32,900,320,88,true,"preset-submit",A_PRESET_SUBMIT,0,NULL);
    position.preset_cancel=button(overlay,"Cancel",368,900,320,88,false,"preset-cancel",A_PRESET_CANCEL,0,NULL);
}
// 处理当前回复，忽略旧结果。
static void preset_reply(void) {
    if(ui_json_int(&bridge,bridge.presets,"$.request_id",-1)!=(int64_t)position.preset_request_id) return;
    char operation[24];ui_json_text(&bridge,bridge.presets,"$.operation",operation,sizeof(operation));
    bool ok=ui_json_int(&bridge,bridge.presets,"$.success",0)!=0;
    if(!strcmp(operation,"list")) {
        position.preset_loading=false;
        if(!ok) ui_json_text(&bridge,bridge.presets,"$.error",position.message,sizeof(position.message));
        if(current==UI_POSITION_PRESETS && !position.preset_dialog) scb_ui_show(UI_POSITION_PRESETS);
        return;
    }
    position.preset_pending=false;
    if(!position.preset_dialog) return;  // An abandoned dialog never redirects a later page.
    if(!ok) {
        char error[512];ui_json_text(&bridge,bridge.presets,"$.error",error,sizeof(error));
        if(position.preset_dialog) {
            label_value(position.preset_error,error);
            disable(position.preset_submit,false);disable(position.preset_cancel,false);
        }
        return;
    }
    char name[40];ui_json_text(&bridge,bridge.presets,"$.name",name,sizeof(name));
    snprintf(position.message,sizeof(position.message),"Preset %s: %s",!strcmp(operation,"save") ? "saved":!strcmp(operation,"rename") ? "renamed":"deleted",name);
    if(!strcmp(operation,"save")) scb_ui_show(UI_CUSTOM_EDITOR);
    else { preset_request_list();scb_ui_show(UI_POSITION_PRESETS); }
}
// 处理预设按钮操作。
static void preset_action(Hit hit) {
    switch(hit.action) {
        case A_PRESET_SAVE:
            position.save_after_validate=true;
            position_validate(false);break;
        case A_PRESET_SECTION:
            position.preset_section=(int)hit.value;position.preset_offset=0;
            preset_request_list();scb_ui_show(UI_POSITION_PRESETS);break;
        case A_PRESET_RENAME:
            if(position.preset_section && !position.preset_loading) {
                preset_dialog(true,(int)hit.value);
            }
            break;
        case A_PRESET_DELETE:
            if(position.preset_section && !position.preset_loading) {
                preset_delete_dialog((int)hit.value);
            }
            break;
        case A_PRESET_CANCEL:
            if(!position.preset_pending) {
                scb_ui_show(current);
            }
            break;
        case A_PRESET_SUBMIT: {
            if(position.preset_pending || !position.preset_dialog) break;
            char name[100],fen[450],ident[100];
            if(!ui_json_quote(&bridge,position.fen,fen,sizeof(fen)) ||
               !ui_json_quote(&bridge,position.preset_target,ident,sizeof(ident))) break;
            ++position.preset_request_id;
            bool sent;
            if(position.preset_dialog==3)
                sent=command("{\"cmd\":\"preset_delete\",\"id\":%s,\"confirmed\":true,\"request_id\":%u}",ident,position.preset_request_id);
            else {
                if(!ui_json_quote(&bridge,lv_textarea_get_text(name_input),name,sizeof(name))) break;
                if(position.preset_dialog==1)
                    sent=command("{\"cmd\":\"preset_save\",\"name\":%s,\"fen\":%s,\"request_id\":%u}",name,fen,position.preset_request_id);
                else sent=command("{\"cmd\":\"preset_rename\",\"id\":%s,\"name\":%s,\"request_id\":%u}",ident,name,position.preset_request_id);
            }
            position.preset_pending=sent;
            disable(position.preset_submit,sent);disable(position.preset_cancel,sent);
            label_value(position.preset_error,sent ? "Saving preset changes...":local_notice);
            break;
        }
        default:break;
    }
}
