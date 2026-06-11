"""
小说文本读取和文案拆分模块 - 增强版
支持智能场景提炼、多段落生成、关键描述提取
"""
import os
import re
import json
from typing import List, Dict, Tuple
from pathlib import Path


class NovelSplitter:
    """小说文本拆分器 - 增强版"""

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
        """清理文本，移除多余空白和特殊字符，保留章节结构"""
        # 保留章节标题（如"第一章"、"第1章"等）
        text = re.sub(r'\s+', ' ', text)
        # 保留中文标点、英文标点和常见符号
        text = re.sub(r'[^\w\s，。！？、；：""''（）《》【】…—\-\.\,\!\?\;\:\"\'\(\)\[\]\n]', '', text)
        return text.strip()

    def split_paragraphs(self, text: str) -> List[str]:
        """将文本按段落/章节拆分"""
        # 先按换行拆分
        paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
        
        # 如果没有换行，按句子聚合为段落
        if len(paragraphs) <= 1:
            sentences = self.split_sentences(text)
            paragraphs = []
            current_para = ""
            for sent in sentences:
                if len(current_para) + len(sent) < 200:
                    current_para += sent + "。"
                else:
                    if current_para:
                        paragraphs.append(current_para)
                    current_para = sent + "。"
            if current_para:
                paragraphs.append(current_para)
        
        return paragraphs

    def split_sentences(self, text: str) -> List[str]:
        """将文本拆分为句子"""
        # 按句号、感叹号、问号分割，保留这些标点
        sentences = re.split(r'([。！？\.\!\?]+)', text)
        result = []
        current = ""
        for s in sentences:
            current += s
            if re.match(r'[。！？\.\!\?]+', s):
                stripped = current.strip()
                if stripped and len(stripped) > 3:
                    result.append(stripped)
                current = ""
        if current.strip() and len(current.strip()) > 3:
            result.append(current.strip())
        return result

    def extract_key_scenes(self, text: str, num_scenes: int = 5) -> List[Dict]:
        """
        从文本中提取关键场景描述
        返回场景列表，每个场景包含：描述文本、关键动作、情感标签
        """
        paragraphs = self.split_paragraphs(text)
        scenes = []
        
        # 情感/动作关键词库
        action_keywords = [
            '打', '战', '斗', '杀', '跑', '追', '逃', '跳', '飞', '落',
            '拔', '挥', '斩', '刺', '挡', '躲', '闪', '冲', '撞', '摔',
            '哭', '笑', '怒', '吼', '叫', '喊', '叹', '惊', '怕', '喜',
            '抱', '拉', '推', '拽', '扯', '撕', '抓', '握', '摸', '拍',
            '看', '望', '盯', '瞪', '瞥', '视', '瞧', '观', '察', '寻'
        ]
        
        env_keywords = [
            '山', '水', '林', '海', '天', '地', '城', '宫', '殿', '阁',
            '雨', '雪', '风', '雷', '电', '雾', '云', '霞', '光', '影',
            '花', '草', '树', '木', '石', '沙', '土', '金', '银', '玉'
        ]
        
        for para in paragraphs:
            if len(para) < 20:
                continue
                
            # 计算场景得分
            score = 0
            actions = []
            environments = []
            
            for kw in action_keywords:
                if kw in para:
                    score += 2
                    actions.append(kw)
            
            for kw in env_keywords:
                if kw in para:
                    score += 1
                    environments.append(kw)
            
            # 对话加分
            if '"' in para or '"' in para or '"' in para or '"' in para or '「' in para or '」' in para:
                score += 3
            
            # 长度适中加分（50-300字最佳）
            length = len(para)
            if 50 <= length <= 300:
                score += 2
            elif 300 < length <= 500:
                score += 1
            
            # 提炼核心描述（去除冗余修饰）
            core_desc = self._refine_description(para)
            
            scenes.append({
                'original': para,
                'core_desc': core_desc,
                'score': score,
                'actions': list(set(actions))[:5],
                'environments': list(set(environments))[:5],
                'length': length,
                'has_dialogue': '"' in para or '"' in para or '「' in para
            })
        
        # 按得分排序，取前num_scenes个
        scenes.sort(key=lambda x: x['score'], reverse=True)
        selected = scenes[:num_scenes]
        
        # 按原文顺序排序
        selected.sort(key=lambda x: paragraphs.index(x['original']) if x['original'] in paragraphs else 999)
        
        return selected

    def _refine_description(self, text: str) -> str:
        """
        提炼描述，去除冗余修饰，保留核心场景和动作
        """
        # 去除过多的形容词堆砌
        text = re.sub(r'([非常极其十分特别相当格外越发过于越发越加]){2,}', r'\1', text)
        
        # 去除重复的词
        text = re.sub(r'(\w{2,4})\1{2,}', r'\1', text)
        
        # 保留关键内容：如果文本太长，提取包含动作和对话的核心部分
        if len(text) > 200:
            sentences = self.split_sentences(text)
            # 优先保留包含动作和对话的句子
            priority_sents = []
            other_sents = []
            
            for sent in sentences:
                has_action = any(kw in sent for kw in ['打', '战', '跑', '追', '哭', '笑', '怒', '吼', '拔', '挥', '看', '望'])
                has_dialogue = '"' in sent or '"' in sent or '「' in sent
                if has_action or has_dialogue:
                    priority_sents.append(sent)
                else:
                    other_sents.append(sent)
            
            # 组合句子，控制在200字以内
            result = ""
            for sent in priority_sents + other_sents:
                if len(result) + len(sent) < 200:
                    result += sent
                else:
                    break
            
            if result:
                return result
        
        return text

    def split_into_douyin(self, text: str, novel_name: str = "") -> List[Dict]:
        """
        拆分为抖音短视频文案
        返回多条文案，每条包含多个场景描述，用于生成多图视频
        """
        count = self.split_config.get('douyin_count', 5)
        max_length = self.split_config.get('douyin_max_length', 300)  # 增加到300字
        scenes_per_video = self.split_config.get('scenes_per_video', 3)  # 每个视频3个场景

        # 提取关键场景
        all_scenes = self.extract_key_scenes(text, num_scenes=count * scenes_per_video)
        
        results = []
        for i in range(count):
            start_idx = i * scenes_per_video
            end_idx = start_idx + scenes_per_video
            scene_group = all_scenes[start_idx:end_idx]
            
            if not scene_group:
                break
            
            # 组合场景描述
            scene_texts = [s['core_desc'] for s in scene_group]
            combined_text = " ".join(scene_texts)
            
            # 如果太长，截断
            if len(combined_text) > max_length:
                combined_text = combined_text[:max_length] + "..."
            
            # 添加片尾
            ending = self.ending_text['douyin']
            for key, value in self.keyword_replace.items():
                ending = ending.replace(key, value)
            
            # 生成每个场景的图片提示词
            image_prompts = []
            for s in scene_group:
                prompt = self._generate_image_prompt(s)
                image_prompts.append(prompt)
            
            results.append({
                'type': 'douyin',
                'index': i + 1,
                'novel_name': novel_name,
                'content': combined_text,
                'scenes': [
                    {
                        'text': s['core_desc'],
                        'actions': s['actions'],
                        'environments': s['environments'],
                        'image_prompt': self._generate_image_prompt(s)
                    }
                    for s in scene_group
                ],
                'ending': ending,
                'full_text': combined_text + "\n" + ending
            })
        
        return results

    def split_into_fanqie_ai(self, text: str, novel_name: str = "") -> List[Dict]:
        """
        拆分为番茄AI仿真人视频文案
        """
        count = self.split_config.get('fanqie_ai_count', 3)
        max_length = self.split_config.get('fanqie_ai_max_length', 500)  # 增加到500字
        scenes_per_video = self.split_config.get('scenes_per_video', 4)

        all_scenes = self.extract_key_scenes(text, num_scenes=count * scenes_per_video)
        
        results = []
        for i in range(count):
            start_idx = i * scenes_per_video
            end_idx = start_idx + scenes_per_video
            scene_group = all_scenes[start_idx:end_idx]
            
            if not scene_group:
                break
            
            scene_texts = [s['core_desc'] for s in scene_group]
            combined_text = " ".join(scene_texts)
            
            if len(combined_text) > max_length:
                combined_text = combined_text[:max_length] + "..."
            
            ending = self.ending_text['fanqie_ai']
            for key, value in self.keyword_replace.items():
                ending = ending.replace(key, value)
            
            results.append({
                'type': 'fanqie_ai',
                'index': i + 1,
                'novel_name': novel_name,
                'content': combined_text,
                'scenes': [
                    {
                        'text': s['core_desc'],
                        'actions': s['actions'],
                        'environments': s['environments'],
                        'image_prompt': self._generate_image_prompt(s)
                    }
                    for s in scene_group
                ],
                'ending': ending,
                'full_text': combined_text + "\n" + ending
            })
        
        return results

    def split_into_anime(self, text: str, novel_name: str = "") -> List[Dict]:
        """
        拆分为动漫剧本
        """
        count = self.split_config.get('anime_count', 3)
        max_length = self.split_config.get('anime_max_length', 600)  # 增加到600字
        scenes_per_video = self.split_config.get('scenes_per_video', 4)

        all_scenes = self.extract_key_scenes(text, num_scenes=count * scenes_per_video)
        
        results = []
        for i in range(count):
            start_idx = i * scenes_per_video
            end_idx = start_idx + scenes_per_video
            scene_group = all_scenes[start_idx:end_idx]
            
            if not scene_group:
                break
            
            scene_texts = [s['core_desc'] for s in scene_group]
            combined_text = " ".join(scene_texts)
            
            if len(combined_text) > max_length:
                combined_text = combined_text[:max_length] + "..."
            
            ending = self.ending_text['anime']
            for key, value in self.keyword_replace.items():
                ending = ending.replace(key, value)
            
            results.append({
                'type': 'anime',
                'index': i + 1,
                'novel_name': novel_name,
                'content': combined_text,
                'scenes': [
                    {
                        'text': s['core_desc'],
                        'actions': s['actions'],
                        'environments': s['environments'],
                        'image_prompt': self._generate_image_prompt(s, style="anime")
                    }
                    for s in scene_group
                ],
                'ending': ending,
                'full_text': combined_text + "\n" + ending
            })
        
        return results

    def _generate_image_prompt(self, scene: Dict, style: str = "cinematic") -> str:
        """
        根据场景信息生成图片提示词
        """
        # 基础风格
        style_keywords = {
            'cinematic': 'cinematic, dramatic lighting, high quality, detailed, 4k, masterpiece',
            'anime': 'anime style, manga, vibrant colors, high quality, detailed, masterpiece',
            'realistic': 'photorealistic, realistic, high quality, detailed, 4k, masterpiece',
            'fantasy': 'fantasy art, magical, ethereal, high quality, detailed, 4k, masterpiece'
        }
        
        base_style = style_keywords.get(style, style_keywords['cinematic'])
        
        # 构建提示词
        actions = scene.get('actions', [])
        environments = scene.get('environments', [])
        
        prompt_parts = []
        
        # 添加场景描述（截断到100字以内）
        desc = scene.get('core_desc', '')[:100]
        if desc:
            prompt_parts.append(desc)
        
        # 添加动作关键词
        if actions:
            prompt_parts.append(f"action: {', '.join(actions[:3])}")
        
        # 添加环境关键词
        if environments:
            prompt_parts.append(f"setting: {', '.join(environments[:3])}")
        
        # 组合提示词
        prompt = f"{', '.join(prompt_parts)}, {base_style}"
        
        return prompt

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
            'fanqie_ai': self.split_into_fanqie_ai(content, novel_name),
            'anime': self.split_into_anime(content, novel_name)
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
