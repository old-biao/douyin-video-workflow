"""
图片生成节点 - 使用AI生成商品展示图片
"""
import asyncio
import logging
from typing import List, Dict, Any

from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import ImageGenerationClient

from graphs.state import ImageGenInput, ImageGenOutput


logger = logging.getLogger(__name__)


def image_gen_node(
    state: ImageGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ImageGenOutput:
    """
    title: 图片生成节点
    desc: 根据脚本场景的AI生图提示词，批量生成商品展示图片
    integrations: 图像生成
    """
    ctx = runtime.context
    
    client = ImageGenerationClient(ctx=ctx)
    
    image_urls: List[str] = []
    style = state.style_preference or "时尚简约"
    
    # 构建图片生成提示词列表
    prompts = []
    for scene in state.script_scenes:
        if isinstance(scene, dict):
            image_prompt = scene.get("image_prompt", "")
            scene_text = scene.get("scene_text", "")
            if image_prompt:
                # 添加风格前缀，增强画面一致性
                enhanced_prompt = f"{style}风格，{image_prompt}"
                prompts.append(enhanced_prompt)
    
    if not prompts:
        logger.warning("没有找到有效的图片提示词")
        return ImageGenOutput(image_urls=[])
    
    logger.info(f"准备生成 {len(prompts)} 张图片")
    
    # 使用异步方式并行生成图片
    async def generate_images_parallel() -> List[str]:
        semaphore = asyncio.Semaphore(3)  # 限制并发数
        results = []
        
        async def generate_single(prompt: str) -> str:
            async with semaphore:
                try:
                    response = await client.generate_async(
                        prompt=prompt,
                        size="2K",
                        watermark=False
                    )
                    if response.success and response.image_urls:
                        return response.image_urls[0]
                    else:
                        logger.error(f"图片生成失败: {response.error_messages}")
                        return ""
                except Exception as e:
                    logger.error(f"图片生成异常: {e}")
                    return ""
        
        tasks = [generate_single(p) for p in prompts]
        urls = await asyncio.gather(*tasks)
        return [url for url in urls if url]
    
    # 执行异步生成
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    if loop.is_running():
        # 如果事件循环已在运行，使用 run_coroutine_threadsafe
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(asyncio.run, generate_images_parallel())
            image_urls = future.result()
    else:
        image_urls = loop.run_until_complete(generate_images_parallel())
    
    logger.info(f"成功生成 {len(image_urls)} 张图片")
    
    return ImageGenOutput(image_urls=image_urls)
