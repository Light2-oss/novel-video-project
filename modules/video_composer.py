"""
FFmpeg视频合成模块
将图片和音频合成为视频
"""
import os
import json
import subprocess
from typing import Dict, Optional
from pathlib import Path

# 优先使用完整版 ffmpeg
_FFMPEG_PATH = os.environ.get('FFMPEG_PATH', 'ffmpeg')
_FFPROBE_PATH = os.environ.get('FFPROBE_PATH', 'ffprobe')

# 检查是否存在完整版 ffmpeg
_FULL_BUILD_PATHS = [
    r'D:\ffmpeg-2026-06-08-git-6028720d70-full_build\bin\ffmpeg.exe',
    r'D:\ffmpeg\bin\ffmpeg.exe',
    r'C:\ffmpeg\bin\ffmpeg.exe',
]
_FFPROBE_FULL_BUILD_PATHS = [
    r'D:\ffmpeg-2026-06-08-git-6028720d70-full_build\bin\ffprobe.exe',
    r'D:\ffmpeg\bin\ffprobe.exe',
    r'C:\ffmpeg\bin\ffprobe.exe',
]

for path in _FULL_BUILD_PATHS:
    if os.path.exists(path):
        _FFMPEG_PATH = path
        break

for path in _FFPROBE_FULL_BUILD_PATHS:
    if os.path.exists(path):
        _FFPROBE_PATH = path
        break

FFMPEG_PATH = _FFMPEG_PATH
FFPROBE_PATH = _FFPROBE_PATH


class VideoComposer:
    """视频合成器"""

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.json')

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)

        self.video_config = self.config['video_config']
        self.output_dirs = self.config['output_dirs']
        self.constraints = self.config['constraints']

        # 确保输出目录存在
        for dir_path in self.output_dirs.values():
            Path(dir_path).mkdir(parents=True, exist_ok=True)

    def check_ffmpeg_installed(self) -> bool:
        """检查ffmpeg是否已安装"""
        try:
            result = subprocess.run([FFMPEG_PATH, '-version'], capture_output=True, text=True)
            return result.returncode == 0
        except FileNotFoundError:
            return False

    def get_audio_duration(self, audio_path: str) -> float:
        """
        获取音频时长（秒）
        支持 mp3 和 m4a 格式
        """
        try:
            # 先尝试直接获取时长
            cmd = [
                FFPROBE_PATH,
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                audio_path
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip())
            
            # 如果失败，尝试使用 -ignore_unknown 选项
            cmd2 = [
                FFPROBE_PATH,
                '-v', 'error',
                '-ignore_unknown',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                audio_path
            ]
            
            result2 = subprocess.run(cmd2, capture_output=True, text=True)
            
            if result2.returncode == 0 and result2.stdout.strip():
                return float(result2.stdout.strip())
            
            # 如果还是失败，尝试获取流时长
            cmd3 = [
                FFPROBE_PATH,
                '-v', 'error',
                '-show_entries', 'stream=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                audio_path
            ]
            
            result3 = subprocess.run(cmd3, capture_output=True, text=True)
            
            if result3.returncode == 0 and result3.stdout.strip():
                return float(result3.stdout.strip())
            
            print(f"获取音频时长失败: {result.stderr}")
            return 0.0

        except Exception as e:
            print(f"获取音频时长出错: {str(e)}")
            return 0.0

    def get_image_size(self, image_path: str) -> tuple:
        """
        获取图片尺寸
        """
        try:
            cmd = [
                FFPROBE_PATH,
                '-v', 'error',
                '-select_streams', 'v:0',
                '-show_entries', 'stream=width,height',
                '-of', 'csv=s=x:p=0',
                image_path
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                size_str = result.stdout.strip()
                width, height = size_str.split('x')
                return int(width), int(height)
            else:
                return 512, 896  # 默认尺寸

        except Exception as e:
            print(f"获取图片尺寸出错: {str(e)}")
            return 512, 896

    def compose_video(self, image_path: str, audio_path: str, output_path: str,
                      add_subtitles: bool = False, subtitle_text: str = "") -> bool:
        """
        合成视频
        image_path: 图片路径
        audio_path: 音频路径
        output_path: 输出视频路径
        add_subtitles: 是否添加字幕
        subtitle_text: 字幕文本
        """
        if not os.path.exists(image_path):
            print(f"图片文件不存在: {image_path}")
            return False

        if not os.path.exists(audio_path):
            print(f"音频文件不存在: {audio_path}")
            return False

        # 获取音频时长
        duration = self.get_audio_duration(audio_path)
        if duration <= 0:
            print("无法获取音频时长")
            return False

        print(f"音频时长: {duration:.2f}秒")

        try:
            # 基础ffmpeg命令
            # 使用loop 1让图片循环，-t指定时长
            cmd = [
                FFMPEG_PATH,
                '-y',  # 覆盖输出文件
                '-loop', '1',  # 循环图片
                '-i', image_path,  # 输入图片
                '-i', audio_path,  # 输入音频
                '-c:v', self.video_config.get('codec', 'libx264'),  # 视频编码器
                '-c:a', self.video_config.get('audio_codec', 'aac'),  # 音频编码器
                '-b:a', '192k',  # 音频比特率
                '-pix_fmt', self.video_config.get('pix_fmt', 'yuv420p'),  # 像素格式
                '-t', str(duration),  # 视频时长
                '-r', str(self.video_config.get('fps', 24)),  # 帧率
                '-shortest',  # 以最短的输入为准
                '-vf', 'scale=512:896:force_original_aspect_ratio=decrease,pad=512:896:(ow-iw)/2:(oh-ih)/2',  # 缩放和填充
                output_path
            ]

            print(f"正在合成视频: {output_path}")
            print(f"命令: {' '.join(cmd)}")

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            if result.returncode == 0:
                print(f"视频合成成功: {output_path}")
                return True
            else:
                print(f"视频合成失败: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            print("视频合成超时")
            return False
        except Exception as e:
            print(f"合成视频时出错: {str(e)}")
            return False

    def compose_video_with_subtitles(self, image_path: str, audio_path: str,
                                     output_path: str, subtitle_text: str,
                                     font_size: int = 24, font_color: str = "white") -> bool:
        """
        合成带字幕的视频
        """
        if not os.path.exists(image_path):
            print(f"图片文件不存在: {image_path}")
            return False

        if not os.path.exists(audio_path):
            print(f"音频文件不存在: {audio_path}")
            return False

        # 获取音频时长
        duration = self.get_audio_duration(audio_path)
        if duration <= 0:
            print("无法获取音频时长")
            return False

        # 创建临时字幕文件
        temp_srt = os.path.join(os.path.dirname(output_path), "temp_subtitle.srt")

        try:
            # 生成SRT字幕文件
            with open(temp_srt, 'w', encoding='utf-8') as f:
                f.write("1\n")
                f.write(f"00:00:00,000 --> 00:{int(duration//60):02d}:{int(duration%60):02d},000\n")
                f.write(f"{subtitle_text}\n")

            # ffmpeg命令，添加字幕滤镜
            subtitle_filter = f"subtitles={temp_srt}:force_style='Fontsize={font_size},PrimaryColour=&H{font_color}&'"

            cmd = [
                FFMPEG_PATH,
                '-y',
                '-loop', '1',
                '-i', image_path,
                '-i', audio_path,
                '-c:v', self.video_config.get('codec', 'libx264'),
                '-c:a', self.video_config.get('audio_codec', 'aac'),
                '-b:a', '192k',
                '-pix_fmt', self.video_config.get('pix_fmt', 'yuv420p'),
                '-t', str(duration),
                '-r', str(self.video_config.get('fps', 24)),
                '-shortest',
                '-vf', f"scale=512:896:force_original_aspect_ratio=decrease,pad=512:896:(ow-iw)/2:(oh-ih)/2,{subtitle_filter}",
                output_path
            ]

            print(f"正在合成带字幕视频: {output_path}")

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            # 删除临时字幕文件
            if os.path.exists(temp_srt):
                os.remove(temp_srt)

            if result.returncode == 0:
                print(f"视频合成成功: {output_path}")
                return True
            else:
                print(f"视频合成失败: {result.stderr}")
                return False

        except Exception as e:
            print(f"合成带字幕视频时出错: {str(e)}")
            # 清理临时文件
            if os.path.exists(temp_srt):
                os.remove(temp_srt)
            return False

    def get_output_dir(self, content_type: str) -> str:
        """根据内容类型获取输出目录"""
        type_mapping = {
            'douyin': 'douyin_video',
            'short_video': 'short_video',
            'comic': 'comic_video'
        }

        dir_name = type_mapping.get(content_type, 'short_video')
        return self.output_dirs.get(dir_name, self.output_dirs['short_video'])

    def compose_videos_for_content(self, content_list: list, image_paths: dict,
                                   audio_paths: dict, novel_name: str) -> Dict[str, str]:
        """
        批量合成视频
        content_list: 文案列表
        image_paths: 图片路径字典
        audio_paths: 音频路径字典
        novel_name: 小说名称
        返回: {文案索引: 视频路径}
        """
        video_paths = {}

        for item in content_list:
            index = item.get('index', 0)
            content_type = item.get('type', 'unknown')
            content = item.get('content', '')

            key = f"{content_type}_{index}"

            # 获取对应的图片和音频
            image_path = image_paths.get(key)
            audio_path = audio_paths.get(key)

            if not image_path or not audio_path:
                print(f"警告: 缺少素材 - {key}")
                continue

            # 获取输出目录
            output_dir = self.get_output_dir(content_type)
            Path(output_dir).mkdir(parents=True, exist_ok=True)

            # 生成视频文件名
            video_name = f"{novel_name}_{content_type}_{index:02d}.mp4"
            output_path = os.path.join(output_dir, video_name)

            # 合成视频
            success = self.compose_video(image_path, audio_path, output_path)

            if success:
                video_paths[key] = output_path
            else:
                print(f"警告: 视频合成失败 - {key}")

        return video_paths


if __name__ == '__main__':
    # 测试代码
    composer = VideoComposer()
    print("视频合成模块初始化成功")

    # 检查ffmpeg是否安装
    if composer.check_ffmpeg_installed():
        print("ffmpeg已安装")
    else:
        print("ffmpeg未安装，请先安装ffmpeg")