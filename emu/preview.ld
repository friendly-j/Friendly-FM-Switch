ENTRY(_start)
MEMORY {
    XIP (rx) : ORIGIN = 0x02000120, LENGTH = 64K
    RAM (rw) : ORIGIN = 0x01C30000, LENGTH = 64K
}
SECTIONS {
    .text : {
        KEEP(*(.text.entry)) *(.text*) *(.ram_text*) *(.rodata*) *(.pool*)
        . = ALIGN(4);
        LONG(0)
    } > XIP
    .data : { *(.data*) *(.sdata*) } > RAM
    ASSERT(SIZEOF(.data) == 0, "Preview requires zero-initialized state")
    .bss (NOLOAD) : {
        _bss_start = .;
        *(.bss*) *(.sbss*) *(COMMON)
        . = ALIGN(4);
        _bss_end = .;
    } > RAM
    _stack_top = 0x01C70000;
    _sstack_top = 0x01C72000;
    /DISCARD/ : { *(.comment) *(.note*) *(.noinit*) }
}
