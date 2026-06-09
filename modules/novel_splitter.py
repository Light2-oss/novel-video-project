"""
小说文本读取和文案拆分模块
"""
import os
import re
import json
from typing import List, Dict, Tuple
from pathlib import Path


class NovelSplitter:
    """小说文本拆分器"""

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.json')

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)

        self.split_config = self.config['split_config']
        self.ending_text = self.config['ending_text']
        self.keyword_replace = self.config['keyword_replace']

    def read_novel(self, file_path: str) -> str:
        """读取小说文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return content.strip()

    def clean_text(self, text: str) -> str:
        """清理文本，移除多余空白和特殊字符"""
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s，。！？、；：""''（）《》【】…—\-\.\,\!\?\;\:\"\'\(\)\[\]]', '', text)
        return text.strip()

    def split_sentences(self, text: str) -> List[str]:
        """将文本拆分为句子"""
        # 按句号、感叹号、问号分割
        sentences = re.split(r'[。！？\.\!\?]+', text)
        return [s.strip() for s in sentences if s.strip()]

    def split_into_douyin(self, text: str, novel_name: str = "") -> List[Dict]:
        """
        拆分为抖音短文案
        返回5条短文案，每条最多50字
        """
        count = self.split_config['douyin_count']
        max_length = self.split_config['douyin_max_length']

        sentences = self.split_sentences(text)
        results = []

        for i in range(count):
            current_text = ""
            for sentence in sentences:
                if len(current_text) + len(sentence) <= max_length:
                    current_text += sentence + "。"
                else:
                    break

            if current_text:
                # 添加片尾
                ending = self.ending_text['douyin']
                for key, value in self.keyword_replace.items():
                    ending = ending.replace(key, value)

                results.append({
                    'type': 'douyin',
                    'index': i + 1,
                    'novel_name': novel_name,
                    'content': current_text.strip(),
                    'ending': ending,
                    'full_text': current_text.strip() + "\n" + ending
                })

                # 移除已使用的句子
                used_count = len(current_text.split('。')) - 1
                sentences = sentences[used_count:] if used_count < len(sentences) else []

            if not sentences:
                break

        return results

    def split_into_short_video(self, text: str, novel_name: str = "") -> List[Dict]:
        """
        拆分为普通短视频文案
        返回3条文案，每条最多100字
        """
        count = self.split_config['short_video_count']
        max_length = self.split_config['short_video_max_length']

        sentences = self.split_sentences(text)
        results = []

        for i in range(count):
            current_text = ""
            for sentence in sentences:
                if len(current_text) + len(sentence) <= max_length:
                    current_text += sentence + "。"
                else:
                    break

            if current_text:
                # 添加片尾
                ending = self.ending_text['short_video']
                for key, value in self.keyword_replace.items():
                    ending = ending.replace(key, value)

                results.append({
                    'type': 'short_video',
                    'index': i + 1,
                    'novel_name': novel_name,
                    'content': current_text.strip(),
                    'ending': ending,
                    'full_text': current_text.strip() + "\n" + ending
                })

                # 移除已使用的句子
                used_count = len(current_text.split('。')) - 1
                sentences = sentences[used_count:] if used_count < len(sentences) else []

            if not sentences:
                break

        return results

    def split_into_comic(self, text: str, novel_name: str = "") -> List[Dict]:
        """
        拆分为动态漫剧本
        返回3段剧本，每段最多150字
        """
        count = self.split_config['comic_count']
        max_length = self.split_config['comic_max_length']

        sentences = self.split_sentences(text)
        results = []

        for i in range(count):
            current_text = ""
            for sentence in sentences:
                if len(current_text) + len(sentence) <= max_length:
                    current_text += sentence + "。"
                else:
                    break

            if current_text:
                # 添加片尾
                ending = self.ending_text['comic']
                for key, value in self.keyword_replace.items():
                    ending = ending.replace(key, value)

                results.append({
                    'type': 'comic',
                    'index': i + 1,
                    'novel_name': novel_name,
                    'content': current_text.strip(),
                    'ending': ending,
                    'full_text': current_text.strip() + "\n" + ending
                })

                # 移除已使用的句子
                used_count = len(current_text.split('。')) - 1
                sentences = sentences[used_count:] if used_count < len(sentences) else []

            if not sentences:
                break

        return results

    def process_novel(self, file_path: str) -> Dict:
        """
        处理单个小说文件，生成所有类型的文案
        """
        novel_name = Path(file_path).stem
        content = self.read_novel(file_path)
        content = self.clean_text(content)

        return {
            'novel_name': novel_name,
            'source_file': file_path,
            'douyin': self.split_into_douyin(content, novel_name),
            'short_video': self.split_into_short_video(content, novel_name),
            'comic': self.split_into_comic(content, novel_name)
        }

    def process_all_novels(self, directory: str = None) -> List[Dict]:
        """
        处理目录下所有小说文件
        """
        if directory is None:
            directory = self.config['source_novel_dir']

        results = []
        novel_dir = Path(directory)

        if not novel_dir.exists():
            print(f"小说目录不存在: {directory}")
            return results

        for txt_file in novel_dir.glob('*.txt'):
            print(f"处理小说: {txt_file.name}")
            result = self.process_novel(str(txt_file))
            results.append(result)

        return results


if __name__ == '__main__':
    # 测试代码
    splitter = NovelSplitter()
    print("文案拆分模块初始化成功")