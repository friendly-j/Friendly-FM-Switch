// SPDX-License-Identifier: GPL-3.0-only
#![no_std]
use kit::{app, board, display, platform};
kit::app!(main);

unsafe extern "C" {
    fn friendly_session(id: u32) -> i32;
}
#[unsafe(no_mangle)]
pub extern "C" fn friendly_tick() -> i32 {
    app::feed();
    #[cfg(friendly_start)]
    {
        // Use the kit's normal FM-1 menu LED multiplexing between key scans.
        board::board_wait(10, true);
        if platform::hal_fault() { return -1; }
    }
    #[cfg(not(friendly_start))]
    if !platform::hal_delay_us(10_000) { return -1; }
    #[cfg(friendly_detect)]
    if !display::friendly_panel_active() {return -2;}
    board::board_keys() as i32
}
#[unsafe(no_mangle)]
pub unsafe extern "C" fn friendly_line(row: u32, color: u16, p: *const u8, n: u32) {
    if row < 15 && n <= 20 && !p.is_null() {
        // The C caller retains the live string for this synchronous call.
        display::line(row,color,unsafe {core::slice::from_raw_parts(p,n as usize)});
    }
}
#[unsafe(no_mangle)]
pub unsafe extern "C" fn friendly_marker(offset: u32, dest: *mut u8) -> i32 {
    if dest.is_null() || !matches!(offset,0xc1224 | 0xff000) { return -1; }
    let mut bytes=[0u8;8];
    if !platform::read(offset,&mut bytes) { return -1; }
    // marker_read always supplies eight writable bytes.
    unsafe {core::ptr::copy_nonoverlapping(bytes.as_ptr(),dest,8)};
    0
}
#[cfg(friendly_start)]
#[unsafe(no_mangle)]
pub extern "C" fn panel_event(stage:u32, tick:u32, keys:u32) -> i32 {
    let active = display::friendly_panel_active();
    kit::log!("panel stage ", stage, " tick ", tick, " keys ", keys,
              " active ", active as u32);
    active as i32
}
#[cfg(friendly_start)]
#[unsafe(no_mangle)]
pub extern "C" fn panel_bars() {
    display::rect(0, 0, 80, 48, 0xf800);
    display::rect(80, 0, 80, 48, 0x07e0);
    display::rect(160, 0, 80, 48, 0x001f);
}
#[cfg(friendly_detect)]
#[unsafe(no_mangle)]
pub extern "C" fn detect_report(result:i32, detail:i32, sectors:u32, bytes:u32) {
    kit::log!("USB detect result ", result, " host error ", detail,
              " sectors ", sectors, " bytes per sector ", bytes);
}
fn main(mhz:u32) -> i32 {
    // The kit's ROM route sets 48 MHz. Reject the 60 MHz menu path.
    if mhz != 48 || app::folder()!=0 {return 30;}
    let expected=if cfg!(friendly_smk) {2} else {1};
    if app::detect_board()!=expected {return 31;}
    let id=platform::flash_jedec() & 0xffffff;
    let mut a=[0u8;8];
    let mut b=[0u8;8];
    if !platform::read(0xc1224,&mut a) || !platform::read(0xff000,&mut b) {return 32;}
    let smk= &a==b"trimdat\0" || &b==b"TRIMCOPY";
    if smk!=(expected==2) || !matches!(id,0x856014 | 0xb36014) {return 33;}
    board::board_init(smk);
    let ready=display::init(expected);
    #[cfg(friendly_start)]
    kit::log!("FM-1 panel v2 init ", ready as u32);
    let result=if ready {
        // Single synchronous session. No board or display reference is held across C.
        unsafe {friendly_session(id)}
    } else {34};
    board::board_restore();
    result
}

#[cfg(friendly_browser)]
#[unsafe(no_mangle)]
pub unsafe extern "C" fn friendly_slot_sector(sector: u32, dest: *mut u8) -> i32 {
    if !(4..255).contains(&sector) || dest.is_null() || (dest as usize & 3) != 0 {
        return -1;
    }
    // Only the FM-1 browser links this. C supplies its exclusive aligned scratch.
    let buf = unsafe {core::slice::from_raw_parts_mut(dest,4096)};
    if platform::read(sector*4096,buf) { 0 } else { -1 }
}
