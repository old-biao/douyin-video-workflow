"""
抖音带货短视频生成工作流 - 状态定义
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# ============ 图的输入输出定义 ============

class ProductInfo(BaseModel):
    """单个商品信息"""
    title: str = Field(..., description="商品标题")
    selling_points: str = Field(..., description="核心卖点")
    price: str = Field(..., description="价格")
    style_preference: str = Field(default="时尚简约", description="画面风格偏好，如：时尚简约、甜美可爱、复古优雅等")


class GraphInput(BaseModel):
    """工作流输入"""
    product: ProductInfo = Field(..., description="商品信息")
    batch_mode: bool = Field(default=False, description="是否批量模式")


class GraphOutput(BaseModel):
    """工作流输出"""
    video_url: str = Field(default="", description="生成的视频URL")
    script: str = Field(default="", description="生成的脚本文案")
    image_urls: List[str] = Field(default=[], description="生成的图片URL列表")
    audio_url: str = Field(default="", description="生成的配音音频URL")


class BatchGraphInput(BaseModel):
    """批量模式工作流输入"""
    products: List[ProductInfo] = Field(..., description="商品信息列表")


class BatchGraphOutput(BaseModel):
    """批量模式工作流输出"""
    results: List[GraphOutput] = Field(default=[], description="批量生成结果列表")


# ============ 全局状态定义 ============

class GlobalState(BaseModel):
    """全局状态"""
    product: Optional[ProductInfo] = Field(default=None, description="商品信息")
    script: str = Field(default="", description="带货脚本文案")
    script_scenes: List[Dict[str, Any]] = Field(default=[], description="脚本场景列表")
    image_urls: List[str] = Field(default=[], description="生成的图片URL列表")
    audio_url: str = Field(default="", description="配音音频URL")
    video_url: str = Field(default="", description="最终视频URL")
    batch_mode: bool = Field(default=False, description="是否批量模式")


# ============ 节点输入输出定义 ============

# 脚本生成节点
class ScriptGenInput(BaseModel):
    """脚本生成节点输入"""
    product: ProductInfo = Field(..., description="商品信息")


class ScriptGenOutput(BaseModel):
    """脚本生成节点输出"""
    script: str = Field(..., description="完整的带货脚本文案")
    script_scenes: List[Dict[str, Any]] = Field(..., description="脚本场景列表，每个场景包含scene_text和image_prompt")


# 图片生成节点
class ImageGenInput(BaseModel):
    """图片生成节点输入"""
    script_scenes: List[Dict[str, Any]] = Field(..., description="脚本场景列表")
    style_preference: str = Field(default="时尚简约", description="画面风格偏好")


class ImageGenOutput(BaseModel):
    """图片生成节点输出"""
    image_urls: List[str] = Field(..., description="生成的图片URL列表")


# 配音生成节点
class AudioGenInput(BaseModel):
    """配音生成节点输入"""
    script: str = Field(..., description="带货脚本文案")


class AudioGenOutput(BaseModel):
    """配音生成节点输出"""
    audio_url: str = Field(..., description="配音音频URL")


# 视频合成节点
class VideoComposeInput(BaseModel):
    """视频合成节点输入"""
    image_urls: List[str] = Field(..., description="图片URL列表")
    audio_url: str = Field(..., description="音频URL")
    script: str = Field(default="", description="脚本文案，用于生成字幕")


class VideoComposeOutput(BaseModel):
    """视频合成节点输出"""
    video_url: str = Field(..., description="最终视频URL")


# 批量处理节点（条件判断）
class BatchCheckInput(BaseModel):
    """批量检查节点输入"""
    batch_mode: bool = Field(..., description="是否批量模式")


# 批量处理子图输入输出
class SingleProductInput(BaseModel):
    """单个商品处理输入"""
    product: ProductInfo = Field(..., description="商品信息")


class SingleProductOutput(BaseModel):
    """单个商品处理输出"""
    video_url: str = Field(default="", description="生成的视频URL")
    script: str = Field(default="", description="生成的脚本文案")
    image_urls: List[str] = Field(default=[], description="生成的图片URL列表")
    audio_url: str = Field(default="", description="生成的配音音频URL")
