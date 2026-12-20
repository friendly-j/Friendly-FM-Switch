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
    if !platform::hal_delay_us(10_000) { return -1; }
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
    let result=if display::init(expected) {
        // Single synchronous session. No board or display reference is held across C.
        unsafe {friendly_session(id)}
    } else {34};
    board::board_restore();
    result
}
