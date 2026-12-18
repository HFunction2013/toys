/**
 * @file HZFYVM.h
 * @brief A comprehensive stack-based virtual machine with rich basic instructions
 * @author StackVM Dev Team
 * @date 2026-01-19
 * @version 2.0
 *
 * Extended instruction set includes:
 * 1. Complete arithmetic (add/sub/mul/div/mod/inc/dec)
 * 2. Full comparison operations (eq/ne/lt/gt/le/ge)
 * 3. Logical operations (and/or/not)
 * 4. I/O (read/write int/string, newline)
 * 5. Stack operations (push/pop/dup/swap/peek)
 * 6. Flow control (jmp/jmp_if_zero/jmp_if_nonzero)
 * 7. Type conversion (bool to int, int to bool)
 */

#include <iostream>
#include <vector>
#include <stack>
#include <string>
#include <stdint.h>
#include <functional>
#include <stdexcept>
#include <iomanip>
#include <sstream>
#include <cctype>
#include <limits>

namespace HZFYVM {

	/**
	 * @brief Extended opcode enumeration (more comprehensive than basic assembly)
	 */
	enum class OpCode : uint8_t {
	    // Stack operations
	    PUSH_INT64,      // Push 64-bit integer
	    PUSH_BOOL,       // Push boolean (0=false, 1=true)
	    PUSH_NULL,       // Push null value (represented as -1)
	    POP,             // Pop top element
	    DUP,             // Duplicate top element
	    SWAP,            // Swap top two elements
	    PEEK,            // Peek top element (without pop)

	    // Arithmetic operations
	    ADD,             // Add (a + b)
	    SUB,             // Subtract (a - b)
	    MUL,             // Multiply (a * b)
	    DIV,             // Divide (a / b, integer division)
	    MOD,             // Modulus (a % b)
	    INC,             // Increment top element (+1)
	    DEC,             // Decrement top element (-1)

	    // Comparison operations
	    EQ,              // Equal (a == b ¡ú 1/0)
	    NE,              // Not equal (a != b ¡ú 1/0)
	    LT,              // Less than (a < b ¡ú 1/0)
	    GT,              // Greater than (a > b ¡ú 1/0)
	    LE,              // Less than or equal (a <= b ¡ú 1/0)
	    GE,              // Greater than or equal (a >= b ¡ú 1/0)

	    // Logical operations
	    AND,             // Logical AND (a && b ¡ú 1/0)
	    OR,              // Logical OR (a || b ¡ú 1/0)
	    NOT,             // Logical NOT (!a ¡ú 1/0)

	    // Flow control
	    JMP,             // Unconditional jump
	    JMP_IF_ZERO,     // Jump if top is zero (false)
	    JMP_IF_NONZERO,  // Jump if top is non-zero (true)

	    // I/O operations
	    READ_INT,        // Read integer from stdin ¡ú push
	    READ_STR,        // Read string from stdin ¡ú push (stored as length + bytes in stack)
	    PRINT_INT,       // Print top integer
	    PRINT_STR,       // Print string (from instruction stream)
	    PRINT_STACK_STR, // Print string from stack
	    PRINT_NEWLINE,   // Print newline
	    PRINT_PROMPT,    // Print prompt string (for input hints)

	    // Type conversion
	    BOOL_TO_INT,     // Convert bool top element to int (0/1)
	    INT_TO_BOOL,     // Convert int top element to bool (0=false, else true)

	    // System
	    HALT,            // Terminate VM
	    CLEAR_STACK      // Clear entire operand stack
	};

	/**
	 * @brief Helper function to convert int64_t to byte array (little-endian)
	 */
	std::vector<uint8_t> int64ToBytes(int64_t value) {
		std::vector<uint8_t> bytes(8);
		for (int i = 0; i < 8; ++i) {
			bytes[i] = static_cast<uint8_t>((value >> (8 * i)) & 0xFF);
		}
		return bytes;
	}

	/**
	 * @brief Helper function to convert int32_t to byte array (little-endian)
	 */
	std::vector<uint8_t> int32ToBytes(int32_t value) {
		std::vector<uint8_t> bytes(4);
		for (int i = 0; i < 4; ++i) {
			bytes[i] = static_cast<uint8_t>((value >> (8 * i)) & 0xFF);
		}
		return bytes;
	}

	/**
	 * @brief Core VM class with comprehensive instruction support
	 */
	class VM {
		private:
			std::stack<int64_t> m_operandStack;       // Main operand stack (int64 for all types)
			std::stack<std::string> m_stringStack;   // Separate stack for string storage
			std::vector<uint8_t> m_instructionStream; // Compiled instructions
			size_t m_pc = 0;                          // Program counter

			// Read helpers
			int64_t readInt64() {
				if (m_pc + sizeof(int64_t) > m_instructionStream.size()) {
					throw std::runtime_error("Insufficient bytes for int64_t");
				}
				int64_t value = 0;
				for (size_t i = 0; i < sizeof(int64_t); ++i) {
					value |= static_cast<int64_t>(m_instructionStream[m_pc + i]) << (8 * i);
				}
				m_pc += sizeof(int64_t);
				return value;
			}

			int32_t readInt32() {
				if (m_pc + sizeof(int32_t) > m_instructionStream.size()) {
					throw std::runtime_error("Insufficient bytes for int32_t");
				}
				int32_t value = 0;
				for (size_t i = 0; i < sizeof(int32_t); ++i) {
					value |= static_cast<int32_t>(m_instructionStream[m_pc + i]) << (8 * i);
				}
				m_pc += sizeof(int32_t);
				return value;
			}

			int64_t readBool() {
				if (m_pc + 1 > m_instructionStream.size()) {
					throw std::runtime_error("Insufficient bytes for bool");
				}
				return (m_instructionStream[m_pc++] != 0) ? 1 : 0;
			}

			std::string readStringFromStream() {
				int32_t len = readInt32();
				if (len < 0 || m_pc + static_cast<size_t>(len) > m_instructionStream.size()) {
					throw std::runtime_error("Invalid string length in instruction stream");
				}
				std::string str(reinterpret_cast<const char*>(&m_instructionStream[m_pc]), len);
				m_pc += len;
				return str;
			}

			// Arithmetic operation helper
			void executeBinaryOp(std::function<int64_t(int64_t, int64_t)> op) {
				if (m_operandStack.size() < 2) {
					throw std::runtime_error("Stack underflow for binary operation");
				}
				int64_t b = m_operandStack.top();
				m_operandStack.pop();
				int64_t a = m_operandStack.top();
				m_operandStack.pop();
				m_operandStack.push(op(a, b));
			}

			// Comparison operation helper
			void executeComparison(std::function<bool(int64_t, int64_t)> comp) {
				executeBinaryOp([&](int64_t a, int64_t b) {
					return comp(a, b) ? 1 : 0;
				});
			}

		public:
			explicit VM(std::vector<uint8_t> instructions)
				: m_instructionStream(std::move(instructions)) {}

			~VM() = default;
			VM(const VM&) = delete;
			VM& operator=(const VM&) = delete;

			/**
			 * @brief Execute a single opcode
			 */
			void executeOpcode(OpCode opcode) {
				switch (opcode) {
						// Stack operations
					case OpCode::PUSH_INT64: {
						m_operandStack.push(readInt64());
						break;
					}
					case OpCode::PUSH_BOOL: {
						m_operandStack.push(readBool());
						break;
					}
					case OpCode::PUSH_NULL: {
						m_operandStack.push(-1); // Represent null as -1
						break;
					}
					case OpCode::POP: {
						if (m_operandStack.empty()) throw std::runtime_error("Pop from empty stack");
						m_operandStack.pop();
						break;
					}
					case OpCode::DUP: {
						if (m_operandStack.empty()) throw std::runtime_error("Dup on empty stack");
						m_operandStack.push(m_operandStack.top());
						break;
					}
					case OpCode::SWAP: {
						if (m_operandStack.size() < 2) throw std::runtime_error("Swap needs 2 elements");
						int64_t a = m_operandStack.top();
						m_operandStack.pop();
						int64_t b = m_operandStack.top();
						m_operandStack.pop();
						m_operandStack.push(a);
						m_operandStack.push(b);
						break;
					}
					case OpCode::PEEK: {
						if (m_operandStack.empty()) throw std::runtime_error("Peek on empty stack");
						std::cout << m_operandStack.top() << std::endl;
						break;
					}

					// Arithmetic operations
					case OpCode::ADD:
						executeBinaryOp([](int64_t a, int64_t b) {
							return a + b;
						});
						break;
					case OpCode::SUB:
						executeBinaryOp([](int64_t a, int64_t b) {
							return a - b;
						});
						break;
					case OpCode::MUL:
						executeBinaryOp([](int64_t a, int64_t b) {
							return a * b;
						});
						break;
					case OpCode::DIV:
						executeBinaryOp([](int64_t a, int64_t b) {
							if (b == 0) throw std::runtime_error("Division by zero");
							return a / b;
						});
						break;
					case OpCode::MOD:
						executeBinaryOp([](int64_t a, int64_t b) {
							if (b == 0) throw std::runtime_error("Modulus by zero");
							return a % b;
						});
						break;
					case OpCode::INC: {
						if (m_operandStack.empty()) throw std::runtime_error("Inc on empty stack");
						int64_t val = m_operandStack.top();
						m_operandStack.pop();
						m_operandStack.push(val + 1);
						break;
					}
					case OpCode::DEC: {
						if (m_operandStack.empty()) throw std::runtime_error("Dec on empty stack");
						int64_t val = m_operandStack.top();
						m_operandStack.pop();
						m_operandStack.push(val - 1);
						break;
					}

					// Comparison operations
					case OpCode::EQ:
						executeComparison([](int64_t a, int64_t b) {
							return a == b;
						});
						break;
					case OpCode::NE:
						executeComparison([](int64_t a, int64_t b) {
							return a != b;
						});
						break;
					case OpCode::LT:
						executeComparison([](int64_t a, int64_t b) {
							return a < b;
						});
						break;
					case OpCode::GT:
						executeComparison([](int64_t a, int64_t b) {
							return a > b;
						});
						break;
					case OpCode::LE:
						executeComparison([](int64_t a, int64_t b) {
							return a <= b;
						});
						break;
					case OpCode::GE:
						executeComparison([](int64_t a, int64_t b) {
							return a >= b;
						});
						break;

						// Logical operations
					case OpCode::AND:
						executeBinaryOp([](int64_t a, int64_t b) {
							return (a != 0 && b != 0) ? 1 : 0;
						});
						break;
					case OpCode::OR:
						executeBinaryOp([](int64_t a, int64_t b) {
							return (a != 0 || b != 0) ? 1 : 0;
						});
						break;
					case OpCode::NOT: {
						if (m_operandStack.empty()) throw std::runtime_error("Not on empty stack");
						int64_t val = m_operandStack.top();
						m_operandStack.pop();
						m_operandStack.push(val == 0 ? 1 : 0);
						break;
					}

					// Flow control
					case OpCode::JMP: {
						int32_t offset = readInt32();
						m_pc += static_cast<size_t>(offset);
						break;
					}
					case OpCode::JMP_IF_ZERO: {
						if (m_operandStack.empty()) throw std::runtime_error("JMP_IF_ZERO on empty stack");
						int64_t cond = m_operandStack.top();
						m_operandStack.pop();
						int32_t offset = readInt32();
						if (cond == 0) m_pc += static_cast<size_t>(offset);
						break;
					}
					case OpCode::JMP_IF_NONZERO: {
						if (m_operandStack.empty()) throw std::runtime_error("JMP_IF_NONZERO on empty stack");
						int64_t cond = m_operandStack.top();
						m_operandStack.pop();
						int32_t offset = readInt32();
						if (cond != 0) m_pc += static_cast<size_t>(offset);
						break;
					}

					// I/O operations
					case OpCode::READ_INT: {
						int64_t input;
						if (!(std::cin >> input)) {
							std::cin.clear();
							std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
							throw std::runtime_error("Invalid integer input");
						}
						m_operandStack.push(input);
						break;
					}
					case OpCode::READ_STR: {
						std::string input;
						std::cin.ignore(); // Clear newline buffer
						std::getline(std::cin, input);
						m_stringStack.push(input);
						// Push string length to operand stack for reference
						m_operandStack.push(static_cast<int64_t>(input.length()));
						break;
					}
					case OpCode::PRINT_INT: {
						if (m_operandStack.empty()) throw std::runtime_error("Print int on empty stack");
						std::cout << m_operandStack.top();
						m_operandStack.pop();
						break;
					}
					case OpCode::PRINT_STR: {
						std::string str = readStringFromStream();
						std::cout << str;
						break;
					}
					case OpCode::PRINT_STACK_STR: {
						if (m_stringStack.empty()) throw std::runtime_error("Print string on empty string stack");
						std::cout << m_stringStack.top();
						m_stringStack.pop();
						break;
					}
					case OpCode::PRINT_NEWLINE: {
						std::cout << std::endl;
						break;
					}
					case OpCode::PRINT_PROMPT: {
						std::string prompt = readStringFromStream();
						std::cout << prompt;
						break;
					}

					// Type conversion
					case OpCode::BOOL_TO_INT: {
						if (m_operandStack.empty()) throw std::runtime_error("BOOL_TO_INT on empty stack");
						int64_t val = m_operandStack.top();
						m_operandStack.pop();
						m_operandStack.push(val ? 1 : 0);
						break;
					}
					case OpCode::INT_TO_BOOL: {
						if (m_operandStack.empty()) throw std::runtime_error("INT_TO_BOOL on empty stack");
						int64_t val = m_operandStack.top();
						m_operandStack.pop();
						m_operandStack.push(val != 0 ? 1 : 0);
						break;
					}

					// System operations
					case OpCode::HALT: {
						m_pc = m_instructionStream.size(); // Terminate execution
						std::clog << "\nLog: [VM] Execution halted" << std::endl;
						break;
					}
					case OpCode::CLEAR_STACK: {
						while (!m_operandStack.empty()) m_operandStack.pop();
						while (!m_stringStack.empty()) m_stringStack.pop();
						std::clog << "Log [VM] Stacks cleared" << std::endl;
						break;
					}

					default:
						throw std::runtime_error("Unknown opcode: " + std::to_string(static_cast<uint8_t>(opcode)));
				}
			}

			/**
			 * @brief Run the VM execution loop
			 */
			void run() {
				try {
					while (m_pc < m_instructionStream.size()) {
						OpCode opcode = static_cast<OpCode>(m_instructionStream[m_pc++]);
						executeOpcode(opcode);
					}
				} catch (const std::exception& e) {
					std::cerr << "\n[VM Error] PC=" << m_pc << ": " << e.what() << std::endl;
					throw;
				}
			}

			/**
			 * @brief Helper to build instruction stream (for easy usage)
			 */
			static std::vector<uint8_t> buildInstruction(const std::vector<uint8_t>& parts) {
				return parts;
			}
	};

	// Helper functions to build instruction streams easily
	namespace Builder {
		// Add opcode to stream
		inline void addOpcode(std::vector<uint8_t>& stream, OpCode opcode) {
			stream.push_back(static_cast<uint8_t>(opcode));
		}

		// Add int64 to stream
		inline void addInt64(std::vector<uint8_t>& stream, int64_t value) {
			auto bytes = int64ToBytes(value);
			stream.insert(stream.end(), bytes.begin(), bytes.end());
		}

		// Add int32 to stream
		inline void addInt32(std::vector<uint8_t>& stream, int32_t value) {
			auto bytes = int32ToBytes(value);
			stream.insert(stream.end(), bytes.begin(), bytes.end());
		}

		// Add string to stream (length + bytes)
		inline void addString(std::vector<uint8_t>& stream, const std::string& str) {
			addInt32(stream, static_cast<int32_t>(str.length()));
			stream.insert(stream.end(), str.begin(), str.end());
		}
	}
}
