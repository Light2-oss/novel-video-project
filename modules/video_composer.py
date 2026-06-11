"""
FFmpeg视频合成模块 - 增强版
支持多图片轮播切换、动态效果、字幕叠加、场景文字贴合
"""
import os
import json
import subprocess
import math
import textwrap
from typing import Dict, List, Optional, Tuple
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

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
    """视频合成器 - 增强版，支持多图片动态切换、字幕、场景文字"""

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
        """获取音频时长（秒）"""
        try:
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
            return 0.0
        except Exception as e:
            print(f"获取音频时长出错: {str(e)}")
            return 0.0

    def get_image_size(self, image_path: str) -> tuple:
        """获取图片尺寸"""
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
            return 512, 896
        except Exception:
            return 512, 896

    def _normalize_images(self, image_paths: List[str], output_dir: str, target_size: Tuple[int, int] = (512, 896)) -> List[str]:
        """统一所有图片尺寸，确保一致"""
        normalized = []
        target_w, target_h = target_size
        
        for i, img_path in enumerate(image_paths):
            if not os.path.exists(img_path):
                continue
            
            out_path = os.path.join(output_dir, f"normalized_{i:03d}.png")
            
            cmd = [
                FFMPEG_PATH,
                '-y',
                '-i', img_path,
                '-vf', f'scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:black',
                '-frames:v', '1',
                out_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and os.path.exists(out_path):
                normalized.append(out_path)
            else:
                normalized.append(img_path)
        
        return normalized

    def _add_text_to_image(self, image_path: str, text: str, output_path: str,
                            font_size: int = 26, 
                            font_color: Tuple[int, int, int, int] = (255, 255, 255, 230),
                            outline_color: Tuple[int, int, int, int] = (0, 0, 0, 200),
                            outline_width: int = 2,
                            y_position_ratio: float = 0.78) -> bool:
        """
        使用PIL在图片上添加文字字幕
        避免FFmpeg drawtext在Windows下的崩溃问题
        """
        if not PIL_AVAILABLE:
            return False
        
        try:
            # 打开图片
            img = Image.open(image_path).convert('RGBA')
            width, height = img.size
            
            # 创建文字图层
            txt_layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(txt_layer)
            
            # 尝试加载字体
            font = None
            font_paths = [
                'C:/Windows/Fonts/simhei.ttf',
                'C:/Windows/Fonts/msyh.ttc',
                'C:/Windows/Fonts/simsun.ttc',
                'C:/Windows/Fonts/arial.ttf',
            ]
            for fp in font_paths:
                if os.path.exists(fp):
                    try:
                        font = ImageFont.truetype(fp, font_size)
                        break
                    except Exception:
                        continue
            
            if font is None:
                font = ImageFont.load_default()
            
            # 自动换行
            max_chars_per_line = max(16, width // (font_size // 2))
            lines = textwrap.wrap(text, width=max_chars_per_line)
            
            # 计算文字位置
            line_height = font_size + 8
            total_text_height = len(lines) * line_height
            y_start = int(height * y_position_ratio)
            
            # 绘制每行文字（带描边）
            for i, line in enumerate(lines):
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                x = (width - text_width) // 2
                y = y_start + i * line_height
                
                # 描边
                for dx in range(-outline_width, outline_width + 1):
                    for dy in range(-outline_width, outline_width + 1):
                        if dx != 0 or dy != 0:
                            draw.text((x + dx, y + dy), line, font=font, fill=outline_color)
                
                # 主文字
                draw.text((x, y), line, font=font, fill=font_color)
            
            # 合并图层
            result = Image.alpha_composite(img, txt_layer)
            result = result.convert('RGB')
            result.save(output_path, 'PNG')
            
            return True
            
        except Exception as e:
            print(f"  PIL添加字幕失败: {e}")
            return False

    def _write_vf_script(self, vf_content: str, script_path: str):
        """将滤镜内容写入脚本文件"""
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(vf_content)

    def _create_scene_segment(self, img_path: str, scene_text: str, 
                               segment_duration: float, temp_dir: str, 
                               index: int, zoom_effect: bool = True) -> Optional[str]:
        """
        创建单个场景片段 - 使用PIL预添加字幕，再用zoompan生成动态视频
        """
        segment_path = os.path.join(temp_dir, f"segment_{index:03d}.mp4")
        vf_script_path = os.path.join(temp_dir, f"vf_{index:03d}.txt")
        
        # 如果有场景文字，先用PIL添加到图片上
        image_to_use = img_path
        if scene_text and len(scene_text) > 0:
            display_text = scene_text[:80] if len(scene_text) > 80 else scene_text
            subtitled_img = os.path.join(temp_dir, f"subtitled_{index:03d}.png")
            if self._add_text_to_image(img_path, display_text, subtitled_img):
                image_to_use = subtitled_img
        
        total_frames = int(segment_duration * 25)
        
        # 生成带缩放效果的视频片段
        if zoom_effect:
            if index % 2 == 0:
                vf_zoom = (
                    f"zoompan=z='min(zoom+0.0015,1.12)':"
                    f"x='iw/2-(iw/zoom/2)':"
                    f"y='ih/2-(ih/zoom/2)':"
                    f"d={total_frames}:s=512x896:fps=25"
                )
            else:
                vf_zoom = (
                    f"zoompan=z='if(lte(zoom,1.0),1.12,max(1.0,zoom-0.0015))':"
                    f"x='iw/2-(iw/zoom/2)':"
                    f"y='ih/2-(ih/zoom/2)':"
                    f"d={total_frames}:s=512x896:fps=25"
                )
        else:
            vf_zoom = "scale=512:896:force_original_aspect_ratio=decrease,pad=512:896:(ow-iw)/2:(oh-ih)/2:black,format=yuv420p"
        
        # 写入滤镜脚本文件
        self._write_vf_script(vf_zoom, vf_script_path)
        
        cmd_zoom = [
            FFMPEG_PATH,
            '-y',
            '-loop', '1',
            '-i', image_to_use,
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-t', str(segment_duration),
            '-r', '25',
            '-filter_complex_script', vf_script_path,
            '-an',
            segment_path
        ]
        
        print(f"  生成场景片段 {index+1} (时长{segment_duration:.1f}s)...")
        result = subprocess.run(cmd_zoom, capture_output=True, text=True, timeout=120)
        
        # 清理滤镜脚本
        try:
            os.remove(vf_script_path)
        except Exception:
            pass
        
        if result.returncode == 0 and os.path.exists(segment_path):
            return segment_path
        else:
            print(f"  场景片段生成失败: {result.stderr[:500]}")
            # 尝试最简化版本
            return self._create_fallback_segment(img_path, segment_duration, temp_dir, index)

    def _create_simple_segment(self, img_path: str, segment_duration: float, 
                                temp_dir: str, index: int, zoom_effect: bool = True) -> Optional[str]:
        """创建简化版场景片段（无字幕，仅图片+缩放）"""
        segment_path = os.path.join(temp_dir, f"segment_{index:03d}.mp4")
        vf_script_path = os.path.join(temp_dir, f"vf_simple_{index:03d}.txt")
        
        total_frames = int(segment_duration * 25)
        
        if zoom_effect:
            if index % 2 == 0:
                vf = (
                    f"zoompan=z='min(zoom+0.0015,1.12)':"
                    f"x='iw/2-(iw/zoom/2)':"
                    f"y='ih/2-(ih/zoom/2)':"
                    f"d={total_frames}:s=512x896:fps=25"
                )
            else:
                vf = (
                    f"zoompan=z='if(lte(zoom,1.0),1.12,max(1.0,zoom-0.0015))':"
                    f"x='iw/2-(iw/zoom/2)':"
                    f"y='ih/2-(ih/zoom/2)':"
                    f"d={total_frames}:s=512x896:fps=25"
                )
        else:
            vf = "scale=512:896:force_original_aspect_ratio=decrease,pad=512:896:(ow-iw)/2:(oh-ih)/2:black,format=yuv420p"
        
        self._write_vf_script(vf, vf_script_path)
        
        cmd = [
            FFMPEG_PATH,
            '-y',
            '-loop', '1',
            '-i', img_path,
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-t', str(segment_duration),
            '-r', '25',
            '-filter_complex_script', vf_script_path,
            '-an',
            segment_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        try:
            os.remove(vf_script_path)
        except Exception:
            pass
        
        if result.returncode == 0 and os.path.exists(segment_path):
            return segment_path
        return None

    def _create_fallback_segment(self, img_path: str, segment_duration: float, 
                                  temp_dir: str, index: int) -> Optional[str]:
        """创建最简化的回退片段（无缩放，仅静态图片）"""
        segment_path = os.path.join(temp_dir, f"segment_{index:03d}.mp4")
        
        vf = "scale=512:896:force_original_aspect_ratio=decrease,pad=512:896:(ow-iw)/2:(oh-ih)/2:black,format=yuv420p"
        
        cmd = [
            FFMPEG_PATH,
            '-y',
            '-loop', '1',
            '-i', img_path,
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-t', str(segment_duration),
            '-r', '25',
            '-vf', vf,
            '-an',
            segment_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode == 0 and os.path.exists(segment_path):
            return segment_path
        return None

    def compose_video_scenes(
        self,
        scene_images: List[str],
        scene_texts: List[str],
        audio_path: str,
        output_path: str,
        full_subtitle_text: str = "",
        transition_type: str = "fade",
        transition_duration: float = 1.0,
        zoom_effect: bool = True
    ) -> bool:
        """
        合成多场景视频 - 每个场景显示对应图片+场景文字
        """
        if not scene_images:
            print("错误: 没有提供场景图片")
            return False

        if not os.path.exists(audio_path):
            print(f"音频文件不存在: {audio_path}")
            return False

        # 过滤不存在的图片
        valid_images = [p for p in scene_images if os.path.exists(p)]
        if not valid_images:
            print("错误: 所有场景图片都不存在")
            return False

        # 确保场景文字列表长度与图片一致
        valid_texts = scene_texts[:len(valid_images)] if scene_texts else []
        while len(valid_texts) < len(valid_images):
            valid_texts.append("")

        # 获取音频时长
        duration = self.get_audio_duration(audio_path)
        if duration <= 0:
            print("无法获取音频时长")
            return False

        print(f"音频时长: {duration:.2f}秒, 场景数量: {len(valid_images)}")

        # 创建临时目录
        temp_dir = os.path.join(os.path.dirname(output_path), "temp_video")
        Path(temp_dir).mkdir(parents=True, exist_ok=True)

        try:
            # 统一图片尺寸
            print("标准化图片尺寸...")
            normalized_images = self._normalize_images(valid_images, temp_dir)
            
            if not normalized_images:
                print("图片标准化失败")
                return False

            num_scenes = len(normalized_images)
            
            # 计算每个场景的显示时长
            total_transition_time = (num_scenes - 1) * transition_duration if num_scenes > 1 else 0
            display_time = (duration - total_transition_time) / num_scenes
            
            if display_time < 1.5:
                display_time = 1.5
                transition_duration = max(0.3, (duration - num_scenes * 1.5) / max(num_scenes - 1, 1))
            
            print(f"每个场景显示: {display_time:.2f}秒, 切换动画: {transition_duration:.2f}秒")

            # 为每个场景创建视频片段
            segment_files = []
            
            for i, (img_path, scene_text) in enumerate(zip(normalized_images, valid_texts)):
                # 计算该片段时长
                if i < num_scenes - 1:
                    segment_duration = display_time + transition_duration
                else:
                    segment_duration = display_time
                
                segment_path = self._create_scene_segment(
                    img_path, scene_text, segment_duration, temp_dir, i, zoom_effect
                )
                
                if segment_path:
                    segment_files.append(segment_path)
                else:
                    print(f"  警告: 场景 {i} 片段生成失败，跳过")

            if not segment_files:
                print("所有场景片段生成失败")
                return False

            # 创建concat列表文件
            concat_file = os.path.join(temp_dir, "concat_list.txt")
            with open(concat_file, 'w', encoding='utf-8') as f:
                for seg in segment_files:
                    seg_path = seg.replace('\\', '/')
                    f.write(f"file '{seg_path}'\n")

            # 合并视频片段
            temp_video = os.path.join(temp_dir, "temp_merged.mp4")
            
            cmd_merge = [
                FFMPEG_PATH,
                '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_file,
                '-c', 'copy',
                temp_video
            ]
            
            print("合并场景片段...")
            result = subprocess.run(cmd_merge, capture_output=True, text=True, timeout=120)
            
            if result.returncode != 0:
                print(f"合并失败: {result.stderr[:300]}")
                return False

            # 添加全局淡入淡出效果
            temp_fade = os.path.join(temp_dir, "temp_fade.mp4")
            
            if len(segment_files) > 1:
                cmd_fade = [
                    FFMPEG_PATH,
                    '-y',
                    '-i', temp_video,
                    '-vf', f'fade=t=in:st=0:d=0.5,fade=t=out:st={max(0, duration-0.8)}:d=0.8',
                    '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p',
                    '-an',
                    temp_fade
                ]
                
                result = subprocess.run(cmd_fade, capture_output=True, text=True, timeout=120)
                if result.returncode == 0 and os.path.exists(temp_fade):
                    video_to_use = temp_fade
                else:
                    video_to_use = temp_video
            else:
                video_to_use = temp_video

            # 合成音频（不使用drawtext，字幕已通过PIL添加到图片上）
            print("添加音频...")
            
            cmd_final = [
                FFMPEG_PATH,
                '-y',
                '-i', video_to_use,
                '-i', audio_path,
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-shortest',
                output_path
            ]
            
            result = subprocess.run(cmd_final, capture_output=True, text=True, timeout=180)
            
            if result.returncode == 0 and os.path.exists(output_path):
                print(f"视频合成成功: {output_path}")
                self._cleanup_temp(temp_dir)
                return True
            else:
                print(f"最终合成失败: {result.stderr[:300]}")
                return False

        except subprocess.TimeoutExpired:
            print("视频合成超时")
            return False
        except Exception as e:
            print(f"合成视频时出错: {str(e)}")
            return False

    def _cleanup_temp(self, temp_dir: str):
        """清理临时文件"""
        try:
            import shutil
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                print("临时文件已清理")
        except Exception as e:
            print(f"清理临时文件失败: {e}")

    def compose_video_multi_images(
        self,
        image_paths: List[str],
        audio_path: str,
        output_path: str,
        transition_type: str = "fade",
        transition_duration: float = 1.0,
        zoom_effect: bool = True,
        subtitle_text: str = ""
    ) -> bool:
        """兼容旧版接口"""
        return self.compose_video_scenes(
            scene_images=image_paths,
            scene_texts=[],
            audio_path=audio_path,
            output_path=output_path,
            full_subtitle_text=subtitle_text,
            transition_type=transition_type,
            transition_duration=transition_duration,
            zoom_effect=zoom_effect
        )

    def compose_video(self, image_path: str, audio_path: str, output_path: str,
                      add_subtitles: bool = False, subtitle_text: str = "") -> bool:
        """兼容旧版接口"""
        return self.compose_video_scenes(
            scene_images=[image_path],
            scene_texts=[],
            audio_path=audio_path,
            output_path=output_path,
            full_subtitle_text=subtitle_text if add_subtitles else "",
            transition_type="none",
            zoom_effect=True
        )

    def compose_video_with_subtitles(self, image_path: str, audio_path: str,
                                     output_path: str, subtitle_text: str,
                                     font_size: int = 24, font_color: str = "white") -> bool:
        """合成带字幕的视频"""
        return self.compose_video(
            image_path=image_path,
            audio_path=audio_path,
            output_path=output_path,
            add_subtitles=True,
            subtitle_text=subtitle_text
        )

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
        """批量合成视频 - 兼容旧版"""
        video_paths = {}

        for item in content_list:
            index = item.get('index', 0)
            content_type = item.get('type', 'unknown')
            content = item.get('content', '')

            key = f"{content_type}_{index}"

            image_path = image_paths.get(key)
            audio_path = audio_paths.get(key)

            if not image_path or not audio_path:
                print(f"警告: 缺少素材 - {key}")
                continue

            output_dir = self.get_output_dir(content_type)
            Path(output_dir).mkdir(parents=True, exist_ok=True)

            video_name = f"{novel_name}_{content_type}_{index:02d}.mp4"
            output_path = os.path.join(output_dir, video_name)

            success = self.compose_video(image_path, audio_path, output_path)

            if success:
                video_paths[key] = output_path
            else:
                print(f"警告: 视频合成失败 - {key}")

        return video_paths


if __name__ == '__main__':
    composer = VideoComposer()
    print("视频合成模块初始化成功")
    if composer.check_ffmpeg_installed():
        print("ffmpeg已安装")
    else:
        print("ffmpeg未安装，请先安装ffmpeg")
