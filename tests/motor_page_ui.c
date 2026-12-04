#include <assert.h>
#include <stdio.h>
#include "../pi5/ui/src/scb_ui.c"
static void state(const char *json) {
    snprintf(bridge.state,sizeof(bridge.state),"%s",json);
    bridge.connected=true;bridge.last_state=lv_tick_get();
    bridge.outgoing_size=0;bridge.outgoing[0]=0;
}
int main(int argc,char **argv) {
    assert(argc==2);lv_init();lv_display_t *display=lv_display_create(720,1280);
    scb_ui_init(argv[1]);
    state("{}");scb_ui_show(UI_BOARD_TEST);scb_ui_show(UI_MOTOR_TEST);
    assert(current==UI_MOTOR_TEST && strstr(bridge.outgoing,"motor_diag_setup"));
    bridge.outgoing_size=0;bridge.outgoing[0]=0;
    refresh_motor_test();assert(!strstr(bridge.outgoing,"motor_diag_setup"));
    state("{\"motor_diagnostics\":{\"owned\":true,\"phase\":\"error\"}}");
    scb_ui_show(UI_HOME);assert(current==UI_MOTOR_TEST && motor_pending_screen==UI_HOME);
    assert(strstr(bridge.outgoing,"motor_diag_exit"));
    state("{\"motor_diagnostics\":{\"owned\":false}}");
    motor_pending_screen=-1;scb_ui_show(UI_HOME);assert(current==UI_HOME);
    const char *blocked[]={"{\"active\":true}","{\"paused\":true}","{\"setup_session\":true}"};
    for(unsigned i=0;i<3;++i) {
        state(blocked[i]);scb_ui_show(UI_BOARD_TEST);scb_ui_show(UI_MOTOR_TEST);
        assert(current==UI_BOARD_TEST && !strstr(bridge.outgoing,"motor_diag_setup"));
    }
    state("{}");scb_ui_show(UI_SETUP);assert(strstr(bridge.outgoing,"setup_session"));
    scb_ui_show(UI_MOTOR_TEST);assert(current==UI_SETUP);
    bridge.outgoing_size=0;bridge.outgoing[0]=0;scb_ui_show(UI_HOME);
    assert(strstr(bridge.outgoing,"setup_session") && strstr(bridge.outgoing,"false"));
    scb_ui_shutdown();lv_display_delete(display);lv_deinit();puts("Motor page UI lifecycle passed");
}
