import sys

def zip_pseudo_crypt(input_zip_path, output_zip_path, mode):
    """
    完整 ZIP 伪加密/去除工具（同时修改本地文件头 + 中央目录项）
    :param input_zip_path: 输入 ZIP 路径
    :param output_zip_path: 输出 ZIP 路径
    :param mode: 0=去除伪加密，1=添加伪加密
    """
    if mode not in (0, 1):
        raise ValueError("模式错误！mode 必须是 0（去除）或 1（添加）")

    # 读取二进制数据
    try:
        with open(input_zip_path, 'rb') as f:
            data = bytearray(f.read())
    except FileNotFoundError:
        raise FileNotFoundError(f"找不到文件：{input_zip_path}")

    # 定义需要修改的 ZIP 结构（签名 + 加密标志位偏移）
    # 1. 本地文件头：签名 50 4B 03 04，加密标志位偏移 6
    # 2. 中央目录项：签名 50 4B 01 02，加密标志位偏移 8
    zip_structures = [
        (b'\x50\x4B\x03\x04', 6, "本地文件头"),
        (b'\x50\x4B\x01\x02', 8, "中央目录项")
    ]

    target_flag = 0x01 if mode == 1 else 0x00
    operation = "添加伪加密" if mode == 1 else "去除伪加密"
    total_modified = 0

    # 遍历所有需要修改的结构
    for signature, flag_offset, struct_name in zip_structures:
        sig_len = len(signature)
        data_len = len(data)
        offset = 0
        modified = 0

        print(f"\n===== 扫描 {struct_name}（签名：{signature.hex().upper()}）=====")
        while offset <= data_len - sig_len:
            if data[offset:offset+sig_len] == signature:
                # 计算加密标志位的绝对偏移
                abs_flag_offset = offset + flag_offset
                if abs_flag_offset < data_len:
                    current_flag = data[abs_flag_offset]
                    if current_flag != target_flag:
                        data[abs_flag_offset] = target_flag
                        modified += 1
                        print(f"偏移 {offset:#08x}：标志位 0x{current_flag:02x} → 0x{target_flag:02x}")
                    else:
                        print(f"偏移 {offset:#08x}：已为 0x{target_flag:02x}，无需修改")

            offset += 1

        print(f"该结构共修改 {modified} 个标志位")
        total_modified += modified

    # 保存文件
    with open(output_zip_path, 'wb') as f:
        f.write(data)

    print(f"\n{operation} 完成！总计修改 {total_modified} 个标志位")
    print(f"输入：{input_zip_path}")
    print(f"输出：{output_zip_path}")
    print("\n验证：用 WinRAR/7-Zip 打开输出文件，会提示需要密码")

# 命令行调用
def main():
    if len(sys.argv) != 4:
        print("参数错误！正确用法：")
        print(f"python {sys.argv[0]} <输入ZIP> <输出ZIP> <模式(0/1)>")
        print("示例1：添加伪加密 → python zip_crypt.py original.zip encrypt.zip 1")
        print("示例2：去除伪加密 → python zip_crypt.py encrypt.zip restore.zip 0")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    try:
        mode = int(sys.argv[3])
    except ValueError:
        print("模式必须是 0 或 1！")
        sys.exit(1)

    try:
        zip_pseudo_crypt(input_path, output_path, mode)
    except Exception as e:
        print(f"失败：{str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
