import os
import sys
import struct
import json
import base64
from Crypto.Cipher import AES

def decrypt_ncm(input_file, output_prefix):
    """
    旗舰版：支持自动识别后缀(MP3/FLAC) + 内存优化 + 精准偏移
    output_prefix: 传入不带后缀的路径，函数会自动补全 .mp3 或 .flac
    """
    CORE_KEY = bytes([0x68, 0x7A, 0x48, 0x52, 0x41, 0x6D, 0x73, 0x6F, 0x35, 0x6B, 0x49, 0x6E, 0x62, 0x61, 0x78, 0x57])
    META_KEY = bytes([0x23, 0x31, 0x34, 0x6C, 0x6A, 0x6B, 0x5F, 0x21, 0x5C, 0x5D, 0x26, 0x30, 0x55, 0x3C, 0x27, 0x28])
    
    try:
        with open(input_file, 'rb') as f:
            # 1. 验证文件头
            if f.read(8) != b'CTENFDAM': return False
            f.seek(2, 1) 
            
            # 2. 密钥盒处理
            key_len = struct.unpack('<I', f.read(4))[0]
            key_raw = bytearray(f.read(key_len))
            for i in range(len(key_raw)): key_raw[i] ^= 0x64
            cipher = AES.new(CORE_KEY, AES.MODE_ECB)
            decrypted_key = cipher.decrypt(bytes(key_raw))[17:]
            padding = decrypted_key[-1]
            key_buffer = decrypted_key[:-padding] if padding <= 16 else decrypted_key
            
            key_box = bytearray(range(256))
            j = 0
            for i in range(256):
                j = (j + key_box[i] + key_buffer[i % len(key_buffer)]) & 0xff
                key_box[i], key_box[j] = key_box[j], key_box[i]
            
            # 3. 元数据解析（用于获取歌曲信息）
            meta_len = struct.unpack('<I', f.read(4))[0]
            if meta_len > 0:
                meta_raw = bytearray(f.read(meta_len))
                for i in range(len(meta_raw)): meta_raw[i] ^= 0x63
                try:
                    meta_encrypted = base64.b64decode(meta_raw[22:])
                    meta_cipher = AES.new(META_KEY, AES.MODE_ECB)
                    decrypted_meta = meta_cipher.decrypt(meta_encrypted)
                    # 寻找JSON边界
                    meta_json_str = decrypted_meta[decrypted_meta.find(b'{'):decrypted_meta.rfind(b'}')+1].decode('utf-8')
                    meta_obj = json.loads(meta_json_str)
                    print(f"解析成功: {meta_obj.get('musicName')} - {meta_obj.get('artist')[0][0]}")
                except: pass
            
            # 4. 跳过封面
            f.seek(9, 1) 
            img_len = struct.unpack('<I', f.read(4))[0]
            f.seek(img_len, 1) 
            
            # 5. 探测文件格式 (读取前4个解密字节)
            pos_before_audio = f.tell()
            first_4_bytes = bytearray(f.read(4))
            for k in range(4):
                idx = (k + 1) & 0xff
                first_4_bytes[k] ^= key_box[(key_box[idx] + key_box[(idx + key_box[idx]) & 0xff]) & 0xff]
            
            # 判断后缀：fLaC 为无损，ID3/0xFF 为MP3
            ext = ".flac" if first_4_bytes[:4] == b'fLaC' else ".mp3"
            final_output = output_prefix + ext
            
            # 6. 回到位点，正式开始分块解密
            f.seek(pos_before_audio)
            with open(final_output, 'wb') as m:
                i = 0
                while True:
                    chunk = f.read(32768)
                    if not chunk: break
                    chunk_arr = bytearray(chunk)
                    for k in range(len(chunk_arr)):
                        i = (i + 1) & 0xff
                        si = key_box[i]
                        sj = key_box[(i + si) & 0xff]
                        chunk_arr[k] ^= key_box[(si + sj) & 0xff]
                    m.write(chunk_arr)
                    
        return True, final_output
    except Exception as e:
        print(f"错误: {e}")
        return False, None
        
def batch_convert(input_dir):
    """
    批量转换目录下的所有NCM文件
    """
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            if file.lower().endswith('.ncm'):
                input_file = os.path.join(root, file)
                output_file = os.path.join(root, os.path.splitext(file)[0] + '.mp3')
                decrypt_ncm(input_file, output_file)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法：")
        print("1. 转换单个文件：python ncm_to_mp3.py input.ncm")
        print("2. 批量转换目录：python ncm_to_mp3.py /path/to/ncm/files")
        sys.exit(1)
    
    input_path = sys.argv[1]
    
    if os.path.isfile(input_path) and input_path.lower().endswith('.ncm'):
        output_file = os.path.splitext(input_path)[0] + '.mp3'
        decrypt_ncm(input_path, output_file)
    elif os.path.isdir(input_path):
        batch_convert(input_path)
    else:
        print("无效的输入路径，请提供NCM文件或包含NCM文件的目录")
