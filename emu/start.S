.section .text.entry,"ax",@progbits
.globl _start
_start:
    cli
    sp = _stack_top
    ssp = _sstack_top
    call preview
    goto .
