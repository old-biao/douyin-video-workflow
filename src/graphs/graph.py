"""
抖音带货短视频生成工作流 - 主图编排
支持单个商品和批量商品处理
"""
import logging
from typing import List, Dict, Any

from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    BatchCheckInput,
    ProductInfo,
    ScriptGenInput,
    ScriptGenOutput,
    ImageGenInput,
    ImageGenOutput,
    AudioGenInput,
    AudioGenOutput,
    VideoComposeInput,
    VideoComposeOutput
)
from graphs.nodes.script_gen_node import script_gen_node
from graphs.nodes.image_gen_node import image_gen_node
from graphs.nodes.audio_gen_node import audio_gen_node
from graphs.nodes.video_compose_node import video_compose_node


logger = logging.getLogger(__name__)


# ============ 条件判断函数 ============

def batch_check_route(state: GlobalState) -> str:
    """
    title: 批量检查
    desc: 判断是否为批量模式，决定后续流程
    """
    if state.batch_mode:
        return "批量处理"
    else:
        return "单个处理"


# ============ 主图节点函数 ============

def prepare_script_input(state: GlobalState, config: RunnableConfig, runtime: Runtime[Context]) -> ScriptGenInput:
    """
    title: 准备脚本输入
    desc: 从全局状态提取商品信息，准备脚本生成节点的输入
    """
    if not state.product:
        raise ValueError("商品信息不能为空")
    return ScriptGenInput(product=state.product)


def prepare_image_input(state: GlobalState, config: RunnableConfig, runtime: Runtime[Context]) -> ImageGenInput:
    """
    title: 准备图片输入
    desc: 准备图片生成节点的输入
    """
    if not state.product:
        raise ValueError("商品信息不能为空")
    return ImageGenInput(
        script_scenes=state.script_scenes,
        style_preference=state.product.style_preference
    )


def prepare_audio_input(state: GlobalState, config: RunnableConfig, runtime: Runtime[Context]) -> AudioGenInput:
    """
    title: 准备配音输入
    desc: 准备配音生成节点的输入
    """
    if not state.script:
        raise ValueError("脚本文案不能为空")
    return AudioGenInput(script=state.script)


def prepare_video_input(state: GlobalState, config: RunnableConfig, runtime: Runtime[Context]) -> VideoComposeInput:
    """
    title: 准备视频输入
    desc: 准备视频合成节点的输入
    """
    if not state.image_urls:
        raise ValueError("图片资源不能为空")
    if not state.audio_url:
        raise ValueError("音频资源不能为空")
    return VideoComposeInput(
        image_urls=state.image_urls,
        audio_url=state.audio_url,
        script=state.script
    )


# ============ 构建主图 ============

def build_main_graph():
    """构建主工作流图"""
    builder = StateGraph(
        GlobalState,
        input_schema=GraphInput,
        output_schema=GraphOutput
    )
    
    # 添加核心处理节点
    builder.add_node(
        "script_gen",
        script_gen_node,
        metadata={"type": "agent", "llm_cfg": "config/script_gen_llm_cfg.json"}
    )
    builder.add_node("image_gen", image_gen_node)
    builder.add_node("audio_gen", audio_gen_node)
    builder.add_node("video_compose", video_compose_node)
    
    # 设置入口点
    builder.set_entry_point("script_gen")
    
    # 脚本生成后，并行生成图片和配音
    builder.add_edge("script_gen", "image_gen")
    builder.add_edge("script_gen", "audio_gen")
    
    # 图片和配音完成后，汇聚到视频合成
    builder.add_edge(["image_gen", "audio_gen"], "video_compose")
    
    # 视频合成完成
    builder.add_edge("video_compose", END)
    
    return builder.compile()


# 编译主图
main_graph = build_main_graph()
