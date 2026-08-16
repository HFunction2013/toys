#include "HZFYVM.h"
using namespace HZFYVM;

int main() {
    try {
        std::vector<uint8_t> stream;
        Builder::addOpcode(stream, OpCode::READ_INT);

        Builder::addOpcode(stream, OpCode::PUSH_INT64);
        Builder::addInt64(stream, 3);

        size_t loop_start = stream.size();
        Builder::addOpcode(stream, OpCode::DUP);
        Builder::addOpcode(stream, OpCode::JMP_IF_ZERO);
        size_t jump_if_zero_offset_pos = stream.size();
        Builder::addInt32(stream, 0);

        Builder::addOpcode(stream, OpCode::PUSH_INT64);
        Builder::addInt64(stream, 1);
        Builder::addOpcode(stream, OpCode::SUB);

        Builder::addOpcode(stream, OpCode::SWAP);
        Builder::addOpcode(stream, OpCode::DUP);
        Builder::addOpcode(stream, OpCode::PRINT_INT);
        Builder::addOpcode(stream, OpCode::PRINT_NEWLINE);
        Builder::addOpcode(stream, OpCode::SWAP);

        Builder::addOpcode(stream, OpCode::JMP);
        int32_t jmp_offset = static_cast<int32_t>(loop_start - (stream.size() + sizeof(int32_t)));
        Builder::addInt32(stream, jmp_offset);
        size_t loop_end = stream.size();
        int32_t jmp_if_zero_offset = static_cast<int32_t>(loop_end - (jump_if_zero_offset_pos + sizeof(int32_t)));
        for (int i = 0; i < 4; ++i) {
            stream[jump_if_zero_offset_pos + i] = static_cast<uint8_t>((jmp_if_zero_offset >> (8 * i)) & 0xFF);
        }
        Builder::addOpcode(stream, OpCode::POP);
        Builder::addOpcode(stream, OpCode::POP);
        Builder::addOpcode(stream, OpCode::HALT);
        HZFYVM::VM vm(std::move(stream));
        vm.run();
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "VM Error: " << e.what() << std::endl;
        return 1;
    }
}
