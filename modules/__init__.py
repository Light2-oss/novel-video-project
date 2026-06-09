"""
小说短视频自动化项目 - 模块包
"""
from .novel_splitter import NovelSplitter
from .image_generator import ImageGenerator
from .tts_generator import TTSGenerator
from .video_composer import VideoComposer

__all__ = [
    'NovelSplitter',
    'ImageGenerator',
    'TTSGenerator',
    'VideoComposer'
]