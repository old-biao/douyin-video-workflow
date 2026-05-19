"""
视频合成节点 - 将图片和音频合成为视频
使用VideoGenerationClient将图片转换为视频，使用VideoEditClient合并视频和音频
"""
import asyncio
import logging
from typing import List, Optional

from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk.video import (
    VideoGenerationClient,
    TextContent,
    ImageURLContent,
    ImageURL
)
from coze_coding_dev_sdk.video_edit import VideoEditClient

from graphs.state import VideoComposeInput, VideoComposeOutput


logger = logging.getLogger(__name__)


def video_compose_node(
    state: VideoComposeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> VideoComposeOutput:
    """
    title: 视频合成节点
    desc: 将生成的商品图片转换为视频片段，拼接后添加配音音频，输出最终带货视频
    integrations: 视频生成, 视频编辑
    """
    ctx = runtime.context
    
    if not state.image_urls:
        raise ValueError("没有可用的图片资源")
    
    if not state.audio_url:
        raise ValueError("没有可用的音频资源")
    
    logger.info(f"开始视频合成，图片数量: {len(state.image_urls)}")
    
    video_gen_client = VideoGenerationClient(ctx=ctx)
    video_edit_client = VideoEditClient(ctx=ctx)
    
    # Step 1: 为每张图片生成短视频片段（使用图片作为首帧）
    video_urls: List[str] = []
    last_frame_url: Optional[str] = None
    
    for i, image_url in enumerate(state.image_urls):
        logger.info(f"生成第 {i+1}/{len(state.image_urls)} 个视频片段")
        
        try:
            # 构建视频生成请求
            content_items = []
            
            # 如果有上一帧，使用它作为首帧保持连贯性
            if last_frame_url:
                content_items.append(
                    ImageURLContent(
                        image_url=ImageURL(url=last_frame_url),
                        role="first_frame"
                    )
                )
            else:
                # 使用当前图片作为首帧
                content_items.append(
                    ImageURLContent(
                        image_url=ImageURL(url=image_url),
                        role="first_frame"
                    )
                )
            
            # 添加文本描述
            content_items.append(
                TextContent(text="商品展示，镜头缓慢推进，展示服装细节，专业模特穿着，时尚氛围")
            )
            
            # 生成视频
            video_url, response, last_frame = video_gen_client.video_generation(
                content_items=content_items,
                model="doubao-seedance-1-5-pro-251215",
                resolution="720p",
                ratio="9:16",  # 抖音竖屏格式
                duration=5,  # 每段5秒
                watermark=False,
                return_last_frame=True
            )
            
            if video_url:
                video_urls.append(video_url)
                last_frame_url = last_frame
                logger.info(f"视频片段 {i+1} 生成成功")
            else:
                logger.warning(f"视频片段 {i+1} 生成失败")
                
        except Exception as e:
            logger.error(f"视频片段 {i+1} 生成异常: {e}")
            continue
    
    if not video_urls:
        raise RuntimeError("所有视频片段生成失败")
    
    logger.info(f"成功生成 {len(video_urls)} 个视频片段")
    
    # Step 2: 拼接所有视频片段
    try:
        if len(video_urls) > 1:
            logger.info("开始拼接视频片段...")
            concat_response = video_edit_client.concat_videos(
                videos=video_urls,
                url_expire=86400 * 7  # 7天有效期
            )
            final_video_url = concat_response.url
            logger.info("视频拼接完成")
        else:
            final_video_url = video_urls[0]
            
    except Exception as e:
        logger.warning(f"视频拼接失败，使用第一个视频: {e}")
        final_video_url = video_urls[0]
    
    # Step 3: 添加配音音频
    try:
        logger.info("开始添加配音音频...")
        audio_response = video_edit_client.compile_video_audio(
            video=final_video_url,
            audio=state.audio_url,
            is_audio_reserve=False,  # 不保留原视频音轨
            url_expire=86400 * 7
        )
        final_video_url = audio_response.url
        logger.info("配音添加完成")
        
    except Exception as e:
        logger.warning(f"添加配音失败: {e}")
        # 如果添加配音失败，返回无配音视频
    
    logger.info(f"视频合成完成，最终视频URL: {final_video_url}")
    
    return VideoComposeOutput(video_url=final_video_url)
