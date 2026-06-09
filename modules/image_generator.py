"""
图片生成模块
支持本地纯色图片生成和远程SD API
"""
import os
import json
import time
import base64
import requests
import random
from typing import Dict, Optional
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("警告: PIL未安装，将使用简单方式生成图片")
    Image = None


class ImageGenerator:
    """图片生成器 - 支持本地纯色图片和远程SD API"""

    # 预设配色方案
    COLOR_SCHEMES = [
        (138, 43, 226),    # 紫色
        (0, 128, 128),     # 青色
        (128, 0, 128),     # 品红
        (255, 140, 0),     # 深橙色
        (0, 0, 139),       # 深蓝色
        (139, 0, 0),       # 深红色
        (184, 134, 11),    # 金色
        (46, 139, 87),     # 海绿色
        (128, 128, 0),     # 橄榄色
        (75, 0, 130),      # 靛蓝色
    ]

    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.json')

        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)

        self.sd_config = self.config['sd_api']
        self.temp_dir = self.config['temp_dir']
        self.constraints = self.config['constraints']

        # 确保临时目录存在
        Path(self.temp_dir).mkdir(parents=True, exist_ok=True)

        # 初始化颜色索引
        self.color_index = 0

    def generate_prompt(self, text: str, style: str = "cinematic") -> str:
        """
        根据文案生成图片提示词
        """
        # 提取关键词
        keywords = []

        # 简单的关键词提取逻辑
        if "爱情" in text or "恋爱" in text or "喜欢" in text:
            keywords.append("romantic")
        if "战斗" in text or "打斗" in text or "战争" in text:
            keywords.append("action")
        if "恐怖" in text or "惊悚" in text:
            keywords.append("dark horror")
        if "搞笑" in text or "喜剧" in text:
            keywords.append("comedy")
        if "古代" in text or "穿越" in text:
            keywords.append("ancient chinese style")
        if "现代" in text or "都市" in text:
            keywords.append("modern city")

        # 默认风格
        if not keywords:
            keywords.append("cinematic")

        # 构建提示词
        prompt = f"{style}, {' '.join(keywords)}, high quality, detailed, 4k, masterpiece"

        return prompt

    def generate_image_huggingface(self, prompt: str, output_path: str) -> bool:
        """
        使用Hugging Face免费API生成图片
        """
        try:
            # Hugging Face免费API
            api_url = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"

            # 如果配置了API key则使用，否则使用免费额度
            headers = {}
            if self.sd_config.get('api_key') and self.sd_config['api_key'] != 'YOUR_API_KEY_HERE':
                headers["Authorization"] = f"Bearer {self.sd_config['api_key']}"

            payload = {
                "inputs": prompt,
                "parameters": {
                    "width": self.sd_config['image_size']['width'],
                    "height": self.sd_config['image_size']['height']
                }
            }

            print(f"正在生成图片: {prompt[:50]}...")

            response = requests.post(api_url, headers=headers, json=payload, timeout=120)

            if response.status_code == 200:
                # 保存图片
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                print(f"图片保存成功: {output_path}")
                return True
            elif response.status_code == 503:
                # 模型正在加载，等待后重试
                print("模型正在加载，等待30秒后重试...")
                time.sleep(30)
                return self.generate_image_huggingface(prompt, output_path)
            else:
                print(f"API请求失败: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            print(f"生成图片失败: {str(e)}")
            return False

    def generate_image_stability(self, prompt: str, output_path: str) -> bool:
        """
        使用Stability AI API生成图片
        """
        try:
            api_key = self.sd_config.get('api_key')
            if not api_key or api_key == 'YOUR_API_KEY_HERE':
                print("未配置Stability API Key，切换到HuggingFace")
                return self.generate_image_huggingface(prompt, output_path)

            api_url = self.sd_config['api_url']

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "text_prompts": [{"text": prompt}],
                "cfg_scale": self.sd_config['cfg_scale'],
                "height": self.sd_config['image_size']['height'],
                "width": self.sd_config['image_size']['width'],
                "samples": 1,
                "steps": self.sd_config['steps']
            }

            print(f"正在生成图片: {prompt[:50]}...")

            response = requests.post(api_url, headers=headers, json=payload, timeout=120)

            if response.status_code == 200:
                result = response.json()
                if 'artifacts' in result and len(result['artifacts']) > 0:
                    image_data = base64.b64decode(result['artifacts'][0]['base64'])
                    with open(output_path, 'wb') as f:
                        f.write(image_data)
                    print(f"图片保存成功: {output_path}")
                    return True
            else:
                print(f"API请求失败: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            print(f"生成图片失败: {str(e)}")
            return False

    def generate_local_image(self, text: str, output_path: str) -> bool:
        """
        生成本地纯色图片
        """
        width = self.sd_config['image_size']['width']
        height = self.sd_config['image_size']['height']

        try:
            if Image is not None:
                # 使用PIL生成渐变背景图片
                img = Image.new('RGB', (width, height), color=self.COLOR_SCHEMES[self.color_index])

                # 生成渐变效果
                draw = ImageDraw.Draw(img)
                for y in range(height):
                    r, g, b = self.COLOR_SCHEMES[self.color_index]
                    alpha = 1 - (y / height) * 0.3
                    draw.line([(0, y), (width, y)], fill=(int(r * alpha), int(g * alpha), int(b * alpha)))

                img.save(output_path, 'PNG')
            else:
                # 不使用PIL，生成简单的PNG文件
                self._create_simple_png(output_path, width, height)

            # 更新颜色索引
            self.color_index = (self.color_index + 1) % len(self.COLOR_SCHEMES)

            print(f"本地纯色图片生成成功: {output_path}")
            return True

        except Exception as e:
            print(f"生成本地图片失败: {str(e)}")
            return False

    def _create_simple_png(self, output_path: str, width: int, height: int):
        """
        创建简单的PNG图片（不依赖PIL）
        """
        # PNG文件头
        png_header = b'\x89PNG\r\n\x1a\n'

        # IHDR chunk
        width_bytes = width.to_bytes(4, 'big')
        height_bytes = height.to_bytes(4, 'big')
        ihdr_data = width_bytes + height_bytes + b'\x08\x06\x00\x00\x00'
        ihdr_chunk = self._create_png_chunk(b'IHDR', ihdr_data)

        # IDAT chunk - 简单的纯色数据
        r, g, b = self.COLOR_SCHEMES[self.color_index]
        raw_data = bytearray()
        for y in range(height):
            raw_data.append(0)  # filter byte
            for x in range(width):
                raw_data.extend([r, g, b])

        import zlib
        compressed_data = zlib.compress(raw_data)
        idat_chunk = self._create_png_chunk(b'IDAT', compressed_data)

        # IEND chunk
        iend_chunk = self._create_png_chunk(b'IEND', b'')

        # 写入文件
        with open(output_path, 'wb') as f:
            f.write(png_header)
            f.write(ihdr_chunk)
            f.write(idat_chunk)
            f.write(iend_chunk)

    def _create_png_chunk(self, type_bytes: bytes, data: bytes) -> bytes:
        """
        创建PNG chunk
        """
        length = len(data).to_bytes(4, 'big')
        crc_data = type_bytes + data
        import zlib
        crc = zlib.crc32(crc_data) & 0xffffffff
        crc_bytes = crc.to_bytes(4, 'big')
        return length + type_bytes + data + crc_bytes

    def generate_image(self, text: str, output_path: str, style: str = "cinematic") -> bool:
        """
        生成图片主入口
        """
        # 根据配置选择生成方式
        provider = self.sd_config.get('provider', 'local')

        if provider == 'local':
            success = self.generate_local_image(text, output_path)
        elif provider == 'stability':
            prompt = self.generate_prompt(text, style)
            success = self.generate_image_stability(prompt, output_path)
        else:
            prompt = self.generate_prompt(text, style)
            success = self.generate_image_huggingface(prompt, output_path)

        # 添加延迟，避免请求过快
        if success:
            delay = self.constraints.get('delay_between_tasks', 2)
            time.sleep(delay)

        return success

    def generate_images_for_content(self, content_list: list, output_dir: str) -> Dict[str, str]:
        """
        为文案列表批量生成图片
        返回: {文案索引: 图片路径}
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        image_paths = {}

        for item in content_list:
            index = item.get('index', 0)
            content = item.get('content', '')
            content_type = item.get('type', 'unknown')

            # 生成图片文件名
            image_name = f"{content_type}_{index:02d}.png"
            image_path = os.path.join(output_dir, image_name)

            # 生成图片
            success = self.generate_image(content, image_path)

            if success:
                image_paths[f"{content_type}_{index}"] = image_path
            else:
                print(f"警告: 图片生成失败 - {content_type}_{index}")

        return image_paths


if __name__ == '__main__':
    # 测试代码
    generator = ImageGenerator()
    print("图片生成模块初始化成功")