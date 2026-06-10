"""
小说短视频自动化项目 - 主程序
"""
import os
import sys
import json
import time
import argparse
from datetime import datetime
from pathlib import Path

# 添加模块路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.novel_splitter import NovelSplitter
from modules.image_generator import ImageGenerator
from modules.tts_generator import TTSGenerator
from modules.video_composer import VideoComposer


class NovelVideoAutomation:
    """小说短视频自动化主类"""

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), 'config', 'config.json')

        # 加载配置
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)

        # 初始化各模块
        self.splitter = NovelSplitter(config_path)
        self.image_gen = ImageGenerator(config_path)
        self.tts_gen = TTSGenerator(config_path)
        self.video_composer = VideoComposer(config_path)

        # 创建必要的目录
        self._create_directories()

        # 日志文件
        self.log_file = os.path.join(
            self.config.get('temp_dir', 'temp'),
            'logs',
            f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        )
        Path(os.path.dirname(self.log_file)).mkdir(parents=True, exist_ok=True)

    def _create_directories(self):
        """创建必要的目录"""
        directories = [
            self.config.get('source_novel_dir', 'source_novel'),
            self.config.get('temp_dir', 'temp')
        ]

        for dir_path in self.config.get('output_dirs', {}).values():
            directories.append(dir_path)

        for dir_path in directories:
            Path(dir_path).mkdir(parents=True, exist_ok=True)

    def log(self, message: str):
        """记录日志"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {message}"
        print(log_message)

        # 写入日志文件
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_message + '\n')

    def process_single_novel(self, novel_path: str) -> dict:
        """
        处理单个小说文件
        返回处理结果
        """
        self.log(f"开始处理小说: {novel_path}")

        results = {
            'novel_path': novel_path,
            'novel_name': Path(novel_path).stem,
            'douyin': [],
            'fanqie_ai': [],
            'anime': [],
            'errors': []
        }

        try:
            # 1. 文案拆分
            self.log("步骤1: 文案拆分...")
            novel_data = self.splitter.process_novel(novel_path)

            novel_name = novel_data['novel_name']
            temp_dir = os.path.join(self.config['temp_dir'], novel_name)
            Path(temp_dir).mkdir(parents=True, exist_ok=True)

            # 2. 处理抖音短视频文案
            self.log(f"步骤2: 处理抖音短视频文案 ({len(novel_data['douyin'])}条)...")
            for item in novel_data['douyin']:
                try:
                    index = item['index']
                    content = item['content']

                    # 生成图片
                    self.log(f"  生成图片 [{index}]...")
                    image_path = os.path.join(temp_dir, f"douyin_{index:02d}.png")
                    if not self.image_gen.generate_image(content, image_path):
                        results['errors'].append(f"抖音短视频文案{index}图片生成失败")
                        continue

                    # 生成音频
                    self.log(f"  生成音频 [{index}]...")
                    audio_path = os.path.join(temp_dir, f"douyin_{index:02d}.mp3")
                    if not self.tts_gen.generate_audio(item['full_text'], audio_path):
                        results['errors'].append(f"抖音短视频文案{index}音频生成失败")
                        continue

                    # 合成视频
                    self.log(f"  合成视频 [{index}]...")
                    output_dir = os.path.join(self.config['output_dirs']['douyin'], novel_name)
                    Path(output_dir).mkdir(parents=True, exist_ok=True)
                    video_path = os.path.join(output_dir, f"{novel_name}_douyin_{index:02d}.mp4")
                    if self.video_composer.compose_video(image_path, audio_path, video_path):
                        results['douyin'].append(video_path)
                        self.log(f"  抖音短视频生成成功: {video_path}")
                    else:
                        results['errors'].append(f"抖音短视频文案{index}视频合成失败")

                    # 延迟，避免请求过快
                    delay = self.config['constraints'].get('delay_between_tasks', 2)
                    time.sleep(delay)

                except Exception as e:
                    error_msg = f"处理抖音短视频文案{index}时出错: {str(e)}"
                    self.log(f"  错误: {error_msg}")
                    results['errors'].append(error_msg)

            # 3. 处理番茄AI仿真人视频文案
            self.log(f"步骤3: 处理番茄AI仿真人视频文案 ({len(novel_data['fanqie_ai'])}条)...")
            for item in novel_data['fanqie_ai']:
                try:
                    index = item['index']
                    content = item['content']

                    # 生成图片
                    self.log(f"  生成图片 [{index}]...")
                    image_path = os.path.join(temp_dir, f"fanqie_ai_{index:02d}.png")
                    if not self.image_gen.generate_image(content, image_path):
                        results['errors'].append(f"番茄AI仿真人视频文案{index}图片生成失败")
                        continue

                    # 生成音频
                    self.log(f"  生成音频 [{index}]...")
                    audio_path = os.path.join(temp_dir, f"fanqie_ai_{index:02d}.mp3")
                    if not self.tts_gen.generate_audio(item['full_text'], audio_path):
                        results['errors'].append(f"番茄AI仿真人视频文案{index}音频生成失败")
                        continue

                    # 合成视频
                    self.log(f"  合成视频 [{index}]...")
                    output_dir = os.path.join(self.config['output_dirs']['fanqie_ai'], novel_name)
                    Path(output_dir).mkdir(parents=True, exist_ok=True)
                    video_path = os.path.join(output_dir, f"{novel_name}_fanqie_ai_{index:02d}.mp4")
                    if self.video_composer.compose_video(image_path, audio_path, video_path):
                        results['fanqie_ai'].append(video_path)
                        self.log(f"  番茄AI仿真人视频生成成功: {video_path}")
                    else:
                        results['errors'].append(f"番茄AI仿真人视频文案{index}视频合成失败")

                    # 延迟
                    delay = self.config['constraints'].get('delay_between_tasks', 2)
                    time.sleep(delay)

                except Exception as e:
                    error_msg = f"处理番茄AI仿真人视频文案{index}时出错: {str(e)}"
                    self.log(f"  错误: {error_msg}")
                    results['errors'].append(error_msg)

            # 4. 处理动漫剧本
            self.log(f"步骤4: 处理动漫剧本 ({len(novel_data['anime'])}段)...")
            for item in novel_data['anime']:
                try:
                    index = item['index']
                    content = item['content']

                    # 生成图片
                    self.log(f"  生成图片 [{index}]...")
                    image_path = os.path.join(temp_dir, f"anime_{index:02d}.png")
                    if not self.image_gen.generate_image(content, image_path):
                        results['errors'].append(f"动漫{index}图片生成失败")
                        continue

                    # 生成音频
                    self.log(f"  生成音频 [{index}]...")
                    audio_path = os.path.join(temp_dir, f"anime_{index:02d}.mp3")
                    if not self.tts_gen.generate_audio(item['full_text'], audio_path):
                        results['errors'].append(f"动漫{index}音频生成失败")
                        continue

                    # 合成视频
                    self.log(f"  合成视频 [{index}]...")
                    output_dir = os.path.join(self.config['output_dirs']['anime'], novel_name)
                    Path(output_dir).mkdir(parents=True, exist_ok=True)
                    video_path = os.path.join(output_dir, f"{novel_name}_anime_{index:02d}.mp4")
                    if self.video_composer.compose_video(image_path, audio_path, video_path):
                        results['anime'].append(video_path)
                        self.log(f"  动漫视频生成成功: {video_path}")
                    else:
                        results['errors'].append(f"动漫{index}视频合成失败")

                    # 延迟
                    delay = self.config['constraints'].get('delay_between_tasks', 2)
                    time.sleep(delay)

                except Exception as e:
                    error_msg = f"处理动漫{index}时出错: {str(e)}"
                    self.log(f"  错误: {error_msg}")
                    results['errors'].append(error_msg)

            self.log(f"小说处理完成: {novel_path}")
            self.log(f"生成视频统计: 抖音短视频{len(results['douyin'])}个, 番茄AI仿真人视频{len(results['fanqie_ai'])}个, 动漫{len(results['anime'])}个")

            if results['errors']:
                self.log(f"处理过程中出现{len(results['errors'])}个错误")

        except Exception as e:
            error_msg = f"处理小说时发生错误: {str(e)}"
            self.log(error_msg)
            results['errors'].append(error_msg)

        return results

    def process_all_novels(self) -> list:
        """
        处理所有小说文件
        返回所有处理结果
        """
        self.log("=" * 60)
        self.log("开始批量处理小说")
        self.log("=" * 60)

        novel_dir = self.config.get('source_novel_dir', 'source_novel')
        novel_path = Path(novel_dir)

        if not novel_path.exists():
            self.log(f"错误: 小说目录不存在 - {novel_dir}")
            return []

        # 获取所有txt文件
        txt_files = list(novel_path.glob('*.txt'))

        if not txt_files:
            self.log(f"警告: 小说目录中没有找到txt文件 - {novel_dir}")
            return []

        self.log(f"找到{len(txt_files)}个小说文件")

        all_results = []

        # 串行处理每个小说
        for i, txt_file in enumerate(txt_files, 1):
            self.log(f"\n{'='*60}")
            self.log(f"处理进度: {i}/{len(txt_files)}")
            self.log(f"{'='*60}")

            result = self.process_single_novel(str(txt_file))
            all_results.append(result)

            # 小说之间的延迟
            if i < len(txt_files):
                delay = self.config['constraints'].get('delay_between_tasks', 2)
                self.log(f"等待{delay}秒后处理下一个小说...")
                time.sleep(delay)

        # 汇总统计
        self.log("\n" + "=" * 60)
        self.log("批量处理完成")
        self.log("=" * 60)

        total_douyin = sum(len(r['douyin']) for r in all_results)
        total_fanqie_ai = sum(len(r['fanqie_ai']) for r in all_results)
        total_anime = sum(len(r['anime']) for r in all_results)
        total_errors = sum(len(r['errors']) for r in all_results)

        self.log(f"总计生成视频: 抖音短视频{total_douyin}个, 番茄AI仿真人视频{total_fanqie_ai}个, 动漫{total_anime}个")
        self.log(f"总计错误: {total_errors}个")

        return all_results

    def check_dependencies(self) -> bool:
        """检查依赖是否安装"""
        self.log("检查依赖...")

        # 检查edge-tts
        if not self.tts_gen.check_edge_tts_installed():
            self.log("edge-tts未安装，正在安装...")
            if not self.tts_gen.install_edge_tts():
                self.log("错误: 无法安装edge-tts")
                return False

        # 检查ffmpeg
        if not self.video_composer.check_ffmpeg_installed():
            self.log("错误: ffmpeg未安装，请先安装ffmpeg")
            return False

        self.log("依赖检查通过")
        return True


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='小说短视频自动化项目')
    parser.add_argument('-c', '--config', help='配置文件路径', default=None)
    parser.add_argument('-f', '--file', help='处理单个小说文件', default=None)
    parser.add_argument('-a', '--all', help='处理所有小说文件', action='store_true')
    parser.add_argument('--check', help='检查依赖', action='store_true')
    
    # 新增的Web接口参数
    parser.add_argument('--novel', help='小说文件路径', default=None)
    parser.add_argument('--output', help='输出视频文件路径', default=None)
    parser.add_argument('--video-type', help='视频类型: douyin/fanqie_ai/anime', default='douyin')
    parser.add_argument('--segment-length', help='每段字数', type=int, default=150)
    parser.add_argument('--image-style', help='图片风格', default='唯美插画')
    parser.add_argument('--voice-type', help='语音类型', default='女声温柔')
    parser.add_argument('--speed', help='语速', type=float, default=1.0)
    parser.add_argument('--bg-music', help='背景音乐', default='轻音乐')
    parser.add_argument('--volume', help='音量', type=int, default=80)
    parser.add_argument('--resolution', help='分辨率', default='1080p')

    args = parser.parse_args()

    # 初始化
    automation = NovelVideoAutomation(args.config)

    # 检查依赖
    if args.check:
        if automation.check_dependencies():
            print("所有依赖已安装")
        else:
            print("部分依赖缺失")
        return

    # 检查依赖
    if not automation.check_dependencies():
        print("依赖检查失败，请先安装必要的依赖")
        return

    # Web接口模式处理
    if args.novel:
        print("progress: 20")
        result = automation.process_single_novel(args.novel)
        print("progress: 100")
        
        # 处理完成后，根据video-type选择第一个视频复制到输出路径
        if args.output and len(result[args.video_type]) > 0:
            import shutil
            shutil.copy2(result[args.video_type][0], args.output)
            print(f"视频已生成: {args.output}")
        return

    # 传统模式处理小说
    if args.file:
        # 处理单个文件
        result = automation.process_single_novel(args.file)
        print(f"\n处理完成: {result['novel_name']}")
        print(f"生成视频: 抖音短视频{len(result['douyin'])}个, 番茄AI仿真人视频{len(result['fanqie_ai'])}个, 动漫{len(result['anime'])}个")
        if result['errors']:
            print(f"错误: {len(result['errors'])}个")
    elif args.all:
        # 处理所有文件
        results = automation.process_all_novels()
        print(f"\n批量处理完成，共处理{len(results)}个小说")
    else:
        # 默认处理所有
        results = automation.process_all_novels()
        print(f"\n处理完成，共处理{len(results)}个小说")


if __name__ == '__main__':
    main()
