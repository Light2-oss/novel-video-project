"""
图片生成模块
支持本地 Stable Diffusion API 和回退到纯色图片生成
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
    """图片生成器 - 支持本地 SD API 和回退到纯色图片"""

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

        # 检测本地 SD 是否可用
        self.sd_available = self._check_sd_available()
        if self.sd_available:
            print(f"本地 SD API 已连接: {self.sd_config['api_url']}")
        else:
            print(f"本地 SD API 未启动，将使用纯色图片回退: {self.sd_config['api_url']}")

    def _check_sd_available(self) -> bool:
        """检测本地 SD 是否可用"""
        try:
            api_url = self.sd_config.get('api_url', 'http://127.0.0.1:7860/sdapi/v1/txt2img')
            base_url = api_url.replace('/sdapi/v1/txt2img', '')
            response = requests.get(f"{base_url}/sdapi/v1/sd-models", timeout=5)
            return response.status_code == 200
        except Exception:
            return False

    def generate_prompt(self, text: str, style: str = "cinematic") -> str:
        """
        根据文案生成图片提示词
        """
        keywords = []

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

        if not keywords:
            keywords.append("cinematic")

        prompt = f"{style}, {' '.join(keywords)}, high quality, detailed, 4k, masterpiece"
        return prompt

    def generate_image_local_sd(self, prompt: str, output_path: str) -> bool:
        """
        使用本地 Stable Diffusion API 生成图片
        """
        try:
            api_url = self.sd_config.get('api_url', 'http://127.0.0.1:7860/sdapi/v1/txt2img')
            
            payload = {
                "prompt": prompt,
                "negative_prompt": self.sd_config.get('negative_prompt', 'low quality, blurry, text, watermark, ugly, deformed'),
                "width": self.sd_config['image_size']['width'],
                "height": self.sd_config['image_size']['height'],
                "steps": self.sd_config.get('steps', 20),
                "cfg_scale": self.sd_config.get('cfg_scale', 7),
                "sampler_name": self.sd_config.get('sampler', 'DPM++ 2M Karras'),
                "batch_size": 1,
                "n_iter": 1,
            }

            print(f"正在使用本地 SD 生成图片: {prompt[:50]}...")

            response = requests.post(api_url, json=payload, timeout=300)

            if response.status_code == 200:
                result = response.json()
                if 'images' in result and len(result['images']) > 0:
                    image_data = base64.b64decode(result['images'][0])
                    with open(output_path, 'wb') as f:
                        f.write(image_data)
                    print(f"SD 图片生成成功: {output_path}")
                    return True
                else:
                    print("SD API 返回数据格式错误")
                    return False
            else:
                print(f"SD API 请求失败: {response.status_code} - {response.text[:200]}")
                return False

        except Exception as e:
            print(f"SD 图片生成失败: {str(e)}")
            return False

    def generate_local_image(self, text: str, output_path: str) -> bool:
        """
        生成本地纯色图片（回退方案）
        """
        width = self.sd_config['image_size']['width']
        height = self.sd_config['image_size']['height']

        try:
            if Image is not None:
                img = Image.new('RGB', (width, height), color=self.COLOR_SCHEMES[self.color_index])
                draw = ImageDraw.Draw(img)
                for y in range(height):
                    r, g, b = self.COLOR_SCHEMES[self.color_index]
                    alpha = 1 - (y / height) * 0.3
                    draw.line([(0, y), (width, y)], fill=(int(r * alpha), int(g * alpha), int(b * alpha)))
                img.save(output_path, 'PNG')
            else:
                self._create_simple_png(output_path, width, height)

            self.color_index = (self.color_index + 1) % len(self.COLOR_SCHEMES)
            print(f"本地纯色图片生成成功: {output_path}")
            return True

        except Exception as e:
            print(f"生成本地图片失败: {str(e)}")
            return False

    def _create_simple_png(self, output_path: str, width: int, height: int):
        """创建简单的PNG图片（不依赖PIL）"""
        png_header = b'\x89PNG\r\n\x1a\n'
        width_bytes = width.to_bytes(4, 'big')
        height_bytes = height.to_bytes(4, 'big')
        ihdr_data = width_bytes + height_bytes + b'\x08\x06\x00\x00\x00'
        ihdr_chunk = self._create_png_chunk(b'IHDR', ihdr_data)

        r, g, b = self.COLOR_SCHEMES[self.color_index]
        raw_data = bytearray()
        for y in range(height):
            raw_data.append(0)
            for x in range(width):
                raw_data.extend([r, g, b])

        import zlib
        compressed_data = zlib.compress(raw_data)
        idat_chunk = self._create_png_chunk(b'IDAT', compressed_data)
        iend_chunk = self._create_png_chunk(b'IEND', b'')

        with open(output_path, 'wb') as f:
            f.write(png_header)
            f.write(ihdr_chunk)
            f.write(idat_chunk)
            f.write(iend_chunk)

    def _create_png_chunk(self, type_bytes: bytes, data: bytes) -> bytes:
        """创建PNG chunk"""
        length = len(data).to_bytes(4, 'big')
        crc_data = type_bytes + data
        import zlib
        crc = zlib.crc32(crc_data) & 0xffffffff
        crc_bytes = crc.to_bytes(4, 'big')
        return length + type_bytes + data + crc_bytes

    def generate_image(self, text: str, output_path: str, style: str = "cinematic") -> bool:
        """
        生成图片主入口
        优先使用本地 SD，不可用时回退到纯色图片
        """
        # 如果本地 SD 可用，尝试使用
        if self.sd_available:
            prompt = self.generate_prompt(text, style)
            success = self.generate_image_local_sd(prompt, output_path)
            if success:
                delay = self.constraints.get('delay_between_tasks', 2)
                time.sleep(delay)
                return True
            else:
                print("SD 生成失败，回退到纯色图片")
        
        # 回退到纯色图片
        success = self.generate_local_image(text, output_path)
        if success:
            delay = self.constraints.get('delay_between_tasks', 2)
            time.sleep(delay)
        return success

    def generate_images_for_content(self, content_list: list, output_dir: str) -> Dict[str, str]:
        """
        为文案列表批量生成图片
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        image_paths = {}

        for item in content_list:
            index = item.get('index', 0)
            content = item.get('content', '')
            content_type = item.get('type', 'unknown')

            image_name = f"{content_type}_{index:02d}.png"
            image_path = os.path.join(output_dir, image_name)

            success = self.generate_image(content, image_path)

            if success:
                image_paths[f"{content_type}_{index}"] = image_path
            else:
                print(f"警告: 图片生成失败 - {content_type}_{index}")

        return image_paths


if __name__ == '__main__':
    generator = ImageGenerator()
    print("图片生成模块初始化成功")
    print(f"SD 可用状态: {generator.sd_available}")
