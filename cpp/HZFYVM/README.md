# HZFYVM

A stack virtual machine in **one header** — `HZFYVM.h`, 481 lines, C++17, no dependencies
beyond the standard library.

You assemble a bytecode stream with `HZFYVM::Builder`, hand it to `HZFYVM::VM`, and call
`run()`. There is no assembler, no textual format, no parser, and no build system: a "program"
is a `std::vector<uint8_t>` you fill from C++.

Upstream described it as *"A very very small StackVM which nearly cannot do anything."* Take
that literally — it is a toy, but a small and complete one.

| | |
|---|---|
| File | `HZFYVM.h` (header-only) |
| Standard | C++17 (uses `std::function`, `enum class`) |
| Opcodes | 37, one byte each |
| Operand encoding | little-endian, fixed width |
| Value type | `int64_t` only |
| Stacks | two: an operand stack of `int64_t`, a separate stack of `std::string` |
| License | MIT |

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
vm.run();          // prints 42
```

```sh
g++ -std=c++17 -I. your.cpp -o your
```

That is the whole build. `VM` takes the vector by value and moves it, and is **not copyable** —
one VM owns one instruction stream.

## Bytecode format

Every instruction is a 1-byte opcode followed by zero or more operand bytes. All multi-byte
operands are **little-endian and fixed width** — the header does the shifting by hand, so the
encoding does not depend on the host's endianness.

| Operand kind | Width | Written by | Appears in |
|---|---|---|---|
| opcode | 1 byte | `addOpcode` | every instruction |
| `int64` | 8 bytes, signed | `addInt64` | `PUSH_INT64` |
| `int32` | 4 bytes, signed | `addInt32` | `JMP`, `JMP_IF_ZERO`, `JMP_IF_NONZERO`, string lengths |
| `bool` | 1 byte | raw byte | `PUSH_BOOL` (any non-zero value means true) |
| string | `int32` length + that many raw bytes, **no NUL terminator** | `addString` | `PRINT_STR`, `PRINT_PROMPT` |

There is no `.text`/`.data` split, no sections, no relocation, no header — the stream is the
program, executed straight through from offset 0.

## Opcodes

Byte values are fixed by the order of `enum class OpCode` and were verified with
`static_assert` against 0–36. Stack shapes are written bottom-to-top, **top on the right**.

### Stack (0–6)

| Byte | Opcode | Operands | Stack effect | Notes |
|---|---|---|---|---|
| 0 | `PUSH_INT64` | `int64` | `[] → [v]` | |
| 1 | `PUSH_BOOL` | `bool` | `[] → [0/1]` | |
| 2 | `PUSH_NULL` | — | `[] → [-1]` | null is just `-1`; nothing tags it |
| 3 | `POP` | — | `[a] → []` | throws if empty |
| 4 | `DUP` | — | `[…, a] → […, a, a]` | |
| 5 | `SWAP` | — | `[…, a, b] → […, b, a]` | |
| 6 | `PEEK` | — | `[…, a] → […, a]` | **prints `a` to stdout** — see traps |

### Arithmetic (7–13)

All binary ops pop `b` (top) then `a`, and push `op(a, b)` — so the **deeper** value is the left
operand. `DIV` and `MOD` throw on a zero divisor; `DIV` truncates toward zero (`-7 / 2 == -3`).

| Byte | Opcode | Stack effect | Notes |
|---|---|---|---|
| 7 | `ADD` | `[a, b] → [a+b]` | |
| 8 | `SUB` | `[a, b] → [a-b]` | |
| 9 | `MUL` | `[a, b] → [a*b]` | |
| 10 | `DIV` | `[a, b] → [a/b]` | truncates toward zero; throws `Division by zero` |
| 11 | `MOD` | `[a, b] → [a%b]` | throws `Modulus by zero` |
| 12 | `INC` | `[a] → [a+1]` | |
| 13 | `DEC` | `[a] → [a-1]` | |

### Comparison and logic (14–22)

Comparisons push `1` or `0`. Logical ops treat any non-zero as true and always push a
normalised `0`/`1` — there is no short-circuit, both operands are already on the stack.

| Byte | Opcode | Stack effect |
|---|---|---|
| 14 | `EQ` | `[a, b] → [a==b]` |
| 15 | `NE` | `[a, b] → [a!=b]` |
| 16 | `LT` | `[a, b] → [a<b]` |
| 17 | `GT` | `[a, b] → [a>b]` |
| 18 | `LE` | `[a, b] → [a<=b]` |
| 19 | `GE` | `[a, b] → [a>=b]` |
| 20 | `AND` | `[a, b] → [a&&b]` |
| 21 | `OR` | `[a, b] → [a OR b]` |
| 22 | `NOT` | `[a] → [!a]` |

### Control flow (23–25)

| Byte | Opcode | Operands | Stack effect | Notes |
|---|---|---|---|---|
| 23 | `JMP` | `int32` offset | `[] → []` | |
| 24 | `JMP_IF_ZERO` | `int32` offset | `[c] → []` | jumps when `c == 0`; **pops `c` either way** |
| 25 | `JMP_IF_NONZERO` | `int32` offset | `[c] → []` | jumps when `c != 0`; pops either way |

### I/O (26–32)

| Byte | Opcode | Operands | Effect |
|---|---|---|---|
| 26 | `READ_INT` | — | reads one integer with `std::cin >>`, pushes it |
| 27 | `READ_STR` | — | reads one line, pushes it on the **string** stack *and* its length on the operand stack |
| 28 | `PRINT_INT` | — | prints and **pops** the top |
| 29 | `PRINT_STR` | `string` | prints a literal embedded in the instruction stream |
| 30 | `PRINT_STACK_STR` | — | prints and **pops** the top of the *string* stack |
| 31 | `PRINT_NEWLINE` | — | `std::endl` on stdout |
| 32 | `PRINT_PROMPT` | `string` | prints a literal; identical to `PRINT_STR`, exists for readability |

### Conversion and system (33–36)

| Byte | Opcode | Stack effect | Notes |
|---|---|---|---|
| 33 | `BOOL_TO_INT` | `[a] → [a?1:0]` | |
| 34 | `INT_TO_BOOL` | `[a] → [a?1:0]` | **identical to 33** — both just normalise |
| 35 | `HALT` | — | sets the PC to the end of the stream and logs to `stderr` |
| 36 | `CLEAR_STACK` | — | clears **both** stacks, logs to `stderr` |

## The two stacks

This is the single most important thing to understand about the VM: **strings do not live on the
operand stack.**

```
   operand stack (std::stack<int64_t>)        string stack (std::stack<std::string>)
   ────────────────────────────────           ─────────────────────────────────
   only int64_t values                        only std::string values
   ← what all arithmetic/jumps use             ← what PRINT_STACK_STR pops
```

`READ_STR` pushes onto **both**: the text goes to the string stack, and the text's length (as an
`int64_t`) goes to the operand stack. That length is *not* cleaned up for you — a program that
reads a line and prints it back still has the length sitting on the operand stack:

```cpp
Builder::addOpcode(code, OpCode::PRINT_PROMPT);
Builder::addString(code, "type> ");
Builder::addOpcode(code, OpCode::READ_STR);
Builder::addOpcode(code, OpCode::PRINT_STACK_STR);   // prints the line
Builder::addOpcode(code, OpCode::PRINT_NEWLINE);
Builder::addOpcode(code, OpCode::PRINT_INT);         // prints its length
```

The two stacks are only linked by convention. Nothing stops you from popping strings twice or
reading an int where a length was expected.

## Jumps and offsets

Jump offsets are **signed 32-bit, relative to the byte immediately after the operand** — not to
the start of the instruction, and there are no labels. After `run()` fetches the opcode and the
offset, the program counter already points past the operand, so:

```
target = (position just after the operand) + offset
```

Two consequences:

**Backward jumps are easy** — you already know the target address:

```cpp
size_t loop_start = code.size();
// ... loop body ...
Builder::addOpcode(code, OpCode::JMP);
Builder::addInt32(code, static_cast<int32_t>(loop_start - (code.size() + sizeof(int32_t))));
```

**Forward jumps need backpatching** — you do not know the target yet, so write a placeholder,
remember where it is, and fix up the four bytes later:

```cpp
Builder::addOpcode(code, OpCode::JMP_IF_ZERO);
size_t patch = code.size();
Builder::addInt32(code, 0);                 // placeholder
// ... body that might be skipped ...
int32_t delta = static_cast<int32_t>(code.size() - (patch + sizeof(int32_t)));
for (int i = 0; i < 4; ++i)
    code[patch + i] = static_cast<uint8_t>((delta >> (8 * i)) & 0xFF);
```

There is **no bounds checking on jumps**: jumping past the end simply ends the program (the
`while (pc < stream.size())` loop exits, and no `HALT` log is printed), and jumping backwards to
a point that does not advance your state loops forever. Nothing detects a bad target.

## A worked example

`tests/VMTEST.cpp` is the only example, and it is worth reading instruction by instruction. It
reads one integer, then loops three times printing it. Assembled, it is **39 bytes**:

```
1a 000300000000000000 04 1814000000 000100000000000000 08 05 04 1c 1f 05 17e6ffffff 03 03 23
```

Disassembled (offsets are byte positions in the stream):

| Offset | Bytes | Instruction | Target |
|---|---|---|---|
| 0 | `1a` | `READ_INT` | |
| 1 | `00 0300000000000000` | `PUSH_INT64 3` | |
| 10 | `04` | `DUP` | (loop head) |
| 11 | `18 14000000` | `JMP_IF_ZERO 20` | 36 |
| 16 | `00 0100000000000000` | `PUSH_INT64 1` | |
| 25 | `08` | `SUB` | |
| 26 | `05` | `SWAP` | |
| 27 | `04` | `DUP` | |
| 28 | `1c` | `PRINT_INT` | |
| 29 | `1f` | `PRINT_NEWLINE` | |
| 30 | `05` | `SWAP` | |
| 31 | `17 e6ffffff` | `JMP -26` | 10 |
| 36 | `03` | `POP` | |
| 37 | `03` | `POP` | |
| 38 | `23` | `HALT` | |

`-26` is `0xffffffe6`; `e6ffffff` is its little-endian form.

Tracing it with input `7`. The stack invariant across the loop is `[n, counter]` — the input gets
parked at the bottom and the counter lives on top:

| PC | Instruction | Operand stack after | Output |
|---|---|---|---|
| 0 | `READ_INT` | `[7]` | |
| 1 | `PUSH_INT64 3` | `[7, 3]` | |
| 10 | `DUP` | `[7, 3, 3]` | |
| 11 | `JMP_IF_ZERO` (pops 3, not zero) | `[7, 3]` | |
| 16 | `PUSH_INT64 1` | `[7, 3, 1]` | |
| 25 | `SUB` | `[7, 2]` | |
| 26 | `SWAP` | `[2, 7]` | |
| 27 | `DUP` | `[2, 7, 7]` | |
| 28 | `PRINT_INT` | `[2, 7]` | `7` |
| 29 | `PRINT_NEWLINE` | `[2, 7]` | newline |
| 30 | `SWAP` | `[7, 2]` | |
| 31 | `JMP -26` → 10 | `[7, 2]` | |

…two more passes leave `[7, 1]` then `[7, 0]`; the next pass takes the zero branch at PC 11 to
36, where the two `POP`s clean up and `HALT` ends it.

The `SWAP`s are what make the output slightly surprising: the **counter** is decremented, but the
**input** is what gets printed. So the program prints its input exactly three times, whatever you
type — `7` gives `7 7 7`, and so do `100`, `0` and `-2`.

## I/O behaviour

- **`READ_INT`** uses `std::cin >>` on an `int64_t`. On bad input it clears the stream, discards
  the rest of the line, and throws `Invalid integer input`. It leaves the trailing newline in the
  buffer.
- **`READ_STR`** calls `std::cin.ignore()` **unconditionally** before `std::getline`, i.e. it
  discards one character. After a `READ_INT` that is exactly right — it eats the leftover
  newline. As the **first** input operation it eats the first character of the line you type:
  typing `hello world` yields `ello world`. This is a bug, not a documented design choice; it is
  described here rather than fixed.
- **`PRINT_STR` / `PRINT_PROMPT`** print literals stored inline in the instruction stream. The
  two opcodes behave identically; the distinction is only for readability.
- **`HALT` and `CLEAR_STACK` log to `std::clog` (stderr)** — `Log: [VM] Execution halted` and
  `Log [VM] Stacks cleared` (note the inconsistent colon). Because `std::clog` is buffered, those
  lines usually appear *after* all stdout output.

## Error handling

`run()` catches every `std::runtime_error`, prints a line to `stderr`, and **rethrows** — so a
caller that also has a `try` will see the message twice:

```
[VM Error] PC=1: Invalid integer input
```

`PC` is the program counter *after* the faulting opcode byte, which is why a failure on the very
first instruction reports `PC=1`, not `0`.

| Thrown message | Cause |
|---|---|
| `Insufficient bytes for int64_t` / `int32_t` / `bool` | operand runs past the end of the stream |
| `Invalid string length in instruction stream` | negative or oversized string length |
| `Stack underflow for binary operation` | fewer than two values for an arithmetic/comparison/logic op |
| `Pop from empty stack` / `Dup on empty stack` / `Swap needs 2 elements` | stack too shallow |
| `Peek on empty stack`, `Inc on empty stack`, `Dec on empty stack`, `Not on empty stack` | stack empty |
| `Print int on empty stack` / `Print string on empty string stack` | nothing to print |
| `JMP_IF_ZERO on empty stack` / `JMP_IF_NONZERO on empty stack` | no condition to test |
| `Division by zero` / `Modulus by zero` | division by zero |
| `Invalid integer input` | `READ_INT` could not parse |
| `Unknown opcode: N` | byte outside 0–36 |

## Traps worth knowing before you write code

1. **`PEEK` prints.** Its comment says "peek top element (without pop)", and it is indeed
   non-destructive — but it also writes the value to `stdout` followed by a newline. There is no
   silent peek in this instruction set.
2. **`BOOL_TO_INT` and `INT_TO_BOOL` are the same instruction.** Both compute `a ? 1 : 0`. There
   is no boolean type, so the pair only exists for readability.
3. **`null` is `-1`.** `PUSH_NULL` is indistinguishable from `PUSH_INT64 -1` afterwards.
4. **`JMP_IF_*` always pop the condition**, whether or not they jump. Reading them as
   "peek and branch" will silently eat a value.
5. **Strings are on a second stack** and `READ_STR` also pushes the length onto the operand
   stack. Mixing the two is on you.
6. **This header breaks the one-definition rule.** `int64ToBytes` and `int32ToBytes` are free
   functions in `namespace HZFYVM` and are **not `inline`**. Including `HZFYVM.h` in two
   translation units fails to link with `multiple definition of 'HZFYVM::int64ToBytes(long)'`. In
   a single-TU toy that is fine; in a real program you must mark them `inline` (or wrap the
   header in an anonymous namespace in exactly one place). `Builder::*` is `inline` and
   unaffected.
7. **`VM::buildInstruction` is an identity function** — `return parts;`. Dead API; use
   `Builder::*` instead.
8. **The source is not UTF-8.** `HZFYVM.h` is GBK-encoded with CRLF line endings, so its arrows
   render as `\xa1\xfa` mojibake in a UTF-8 editor. Harmless to the compiler (they are inside
   comments), but do not treat the file as UTF-8.

## Build and test

```sh
g++ -std=c++17 -O2 -I. tests/VMTEST.cpp -o vmtest
echo 3 | ./vmtest
```

```
3
3
3

Log: [VM] Execution halted
```

Any C++17 compiler works; the header uses only `<iostream>`, `<stack>`, `<vector>`, `<string>`,
`<functional>`, `<stdexcept>`, `<sstream>`, `<iomanip>`, `<cctype>`, `<limits>` and
`<stdint.h>`. Several of those it does not actually need — the header includes more than it uses.

## What it cannot do

- No floating point, no strings as first-class values on the operand stack, no arrays, no heap.
- No assembler, no disassembler, no debugger, no stepping API — `run()` is all-or-nothing.
- No `CALL`/`RET`, therefore no functions: control flow is `JMP` plus offsets you compute.
- No sandboxing: a bad jump can spin forever, and there is no instruction limit.
- One size fits all: every value is 8 bytes, and the operand stack grows without bound.

## License

MIT — see [LICENSE](LICENSE).
