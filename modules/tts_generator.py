"""
Edge-TTS配音模块
使用edge-tts生成语音
"""
import os
import json
import asyncio
import subprocess
from typing import Dict, Optional
from pathlib import Path


class TTSGenerator:
    """TTS语音生成器"""

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.json')

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)

        self.tts_config = self.config['tts_config']
        self.temp_dir = self.config['temp_dir']
        self.constraints = self.config['constraints']

        # 确保临时目录存在
        Path(self.temp_dir).mkdir(parents=True, exist_ok=True)

    def check_edge_tts_installed(self) -> bool:
        """检查edge-tts是否已安装"""
        try:
            result = subprocess.run(['edge-tts', '--version'], capture_output=True, text=True)
            return result.returncode == 0
        except FileNotFoundError:
            return False

    def install_edge_tts(self) -> bool:
        """安装edge-tts"""
        try:
            print("正在安装edge-tts...")
            result = subprocess.run(['pip', 'install', 'edge-tts'], capture_output=True, text=True)
            if result.returncode == 0:
                print("edge-tts安装成功")
                return True
            else:
                print(f"edge-tts安装失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"安装edge-tts时出错: {str(e)}")
            return False

    def generate_audio_sync(self, text: str, output_path: str, voice: str = None) -> bool:
        """
        同步生成音频文件
        """
        if voice is None:
            voice = self.tts_config.get('voice', 'zh-CN-XiaoxiaoNeural')

        rate = self.tts_config.get('rate', '+0%')
        volume = self.tts_config.get('volume', '+0%')

        try:
            # 构建edge-tts命令
            cmd = [
                'edge-tts',
                '--text', text,
                '--write-media', output_path,
                '--voice', voice,
                '--rate=' + rate,
                '--volume=' + volume
            ]

            print(f"正在生成音频: {text[:30]}...")

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

            if result.returncode == 0:
                print(f"音频生成成功: {output_path}")
                return True
            else:
                print(f"音频生成失败: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            print("音频生成超时")
            return False
        except Exception as e:
            print(f"生成音频时出错: {str(e)}")
            return False

    async def generate_audio_async(self, text: str, output_path: str, voice: str = None) -> bool:
        """
        异步生成音频文件
        """
        import edge_tts

        if voice is None:
            voice = self.tts_config.get('voice', 'zh-CN-XiaoxiaoNeural')

        rate = self.tts_config.get('rate', '+0%')
        volume = self.tts_config.get('volume', '+0%')

        try:
            print(f"正在生成音频: {text[:30]}...")

            communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
            await communicate.save(output_path)

            print(f"音频生成成功: {output_path}")
            return True

        except Exception as e:
            print(f"生成音频时出错: {str(e)}")
            return False

    def generate_audio(self, text: str, output_path: str, voice: str = None) -> bool:
        """
        生成音频主入口
        优先使用同步方式，失败则尝试异步方式
        """
        # 检查edge-tts是否安装
        if not self.check_edge_tts_installed():
            if not self.install_edge_tts():
                print("无法安装edge-tts，请手动安装: pip install edge-tts")
                return False

        # 尝试同步方式
        success = self.generate_audio_sync(text, output_path, voice)

        if not success:
            # 尝试异步方式
            try:
                success = asyncio.run(self.generate_audio_async(text, output_path, voice))
            except Exception as e:
                print(f"异步生成音频失败: {str(e)}")
                success = False

        return success

    def get_audio_duration(self, audio_path: str) -> float:
        """
        获取音频时长（秒）
        使用ffprobe
        """
        try:
            cmd = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                audio_path
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                return float(result.stdout.strip())
            else:
                return 0.0

        except Exception as e:
            print(f"获取音频时长失败: {str(e)}")
            return 0.0

    def generate_audios_for_content(self, content_list: list, output_dir: str) -> Dict[str, str]:
        """
        为文案列表批量生成音频
        返回: {文案索引: 音频路径}
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        audio_paths = {}

        for item in content_list:
            index = item.get('index', 0)
            full_text = item.get('full_text', item.get('content', ''))
            content_type = item.get('type', 'unknown')

            # 生成音频文件名
            audio_name = f"{content_type}_{index:02d}.mp3"
            audio_path = os.path.join(output_dir, audio_name)

            # 生成音频
            success = self.generate_audio(full_text, audio_path)

            if success:
                audio_paths[f"{content_type}_{index}"] = audio_path
                # 获取音频时长
                duration = self.get_audio_duration(audio_path)
                print(f"音频时长: {duration:.2f}秒")
            else:
                print(f"警告: 音频生成失败 - {content_type}_{index}")

        return audio_paths


if __name__ == '__main__':
    # 测试代码
    tts = TTSGenerator()
    print("TTS模块初始化成功")

    # 检查edge-tts是否安装
    if tts.check_edge_tts_installed():
        print("edge-tts已安装")
    else:
        print("edge-tts未安装，请运行: pip install edge-tts")