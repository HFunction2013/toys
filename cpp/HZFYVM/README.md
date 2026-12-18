# HZFYVM

A tiny stack-based virtual machine in **one header**, `HZFYVM.h` (~480 lines, C++17,
no dependencies). You build a bytecode stream in C++, hand it to `HZFYVM::VM`, and `run()`.

No assembler, no parser, no build system — the "program" is a `std::vector<uint8_t>` you
assemble with the `Builder::*` helpers.

## Quick start

```cpp
#include "HZFYVM.h"
using namespace HZFYVM;

std::vector<uint8_t> code;
Builder::addOpcode(code, OpCode::PUSH_INT64);
Builder::addInt64(code, 40);
Builder::addOpcode(code, OpCode::PUSH_INT64);
Builder::addInt64(code, 2);
Builder::addOpcode(code, OpCode::ADD);
Builder::addOpcode(code, OpCode::PRINT_INT);
Builder::addOpcode(code, OpCode::PRINT_NEWLINE);
Builder::addOpcode(code, OpCode::HALT);

VM vm(std::move(code));
vm.run();   // 42
```

Compile with `g++ -std=c++17 -I. your.cpp` — that is the whole build.

## Instruction set

| Group | Opcodes |
|---|---|
| Stack | `PUSH_INT64`, `PUSH_BOOL`, `PUSH_NULL`, `POP`, `DUP`, `SWAP`, `PEEK` |
| Arithmetic | `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `INC`, `DEC` |
| Comparison | `EQ`, `NE`, `LT`, `GT`, `LE`, `GE` |
| Logic | `AND`, `OR`, `NOT` |
| Control flow | `JMP`, `JMP_IF_ZERO`, `JMP_IF_NONZERO` |
| I/O | `READ_INT`, `READ_STR`, `PRINT_INT`, `PRINT_STR`, `PRINT_STACK_STR`, `PRINT_NEWLINE`, `PRINT_PROMPT` |
| Conversion | `BOOL_TO_INT`, `INT_TO_BOOL` |
| System | `HALT`, `CLEAR_STACK` |

Values are `int64_t` on a `std::stack`; booleans and `null` ride along as 0/1 and -1.

## Jump offsets are yours to compute

There is no label resolution. A jump operand is a **signed 32-bit offset relative to the
byte after the operand**, so a loop looks like this (from `tests/VMTEST.cpp`):

```cpp
size_t loop_start = code.size();
// ... body ...
Builder::addOpcode(code, OpCode::JMP);
Builder::addInt32(code, static_cast<int32_t>(loop_start - (code.size() + sizeof(int32_t))));
```

Backpatching a forward jump means remembering the offset position and writing the four bytes
afterwards — `tests/VMTEST.cpp` does exactly that for its `JMP_IF_ZERO`.

## Test

```sh
g++ -std=c++17 -O2 -I. tests/VMTEST.cpp -o vmtest
echo 3 | ./vmtest
```

It reads one integer, then counts down printing it, a triangle-style loop built entirely from
hand-assembled bytecode.

## Limitations, honestly

- Fixed 64-bit integers only — no floats, no heap objects.
- No assembler or textual format, so a program is C++ code.
- Errors are exceptions thrown from `run()`; there is no debugger or disassembler.
- It really is a toy: the upstream description was *"A very very small StackVM which nearly
  cannot do anything."*

## License

MIT — see [LICENSE](LICENSE).
